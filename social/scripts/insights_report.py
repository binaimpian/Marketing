"""Laporan analitik Facebook Page & Instagram untuk julat tarikh.

Guna:  python social/scripts/insights_report.py --since 2026-11-01 --until 2026-12-02
       (tanpa argumen: 7 hari lepas)

Output: reports/<since>_<until>-insights.md dan .csv
Metrik yang ditolak oleh Meta (kebenaran tiada / nama metrik berubah) dicatat
dalam laporan, dan laporan diteruskan dengan data yang ada.
"""
import argparse
import csv
import datetime as dt
import pathlib
import sys
from collections import defaultdict

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import meta  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
MYT = dt.timezone(dt.timedelta(hours=8))
FB_PAGE_METRICS = ["page_impressions_unique", "page_post_engagements", "page_follows", "page_daily_follows_unique"]
IG_ACCOUNT_METRICS = ["reach", "profile_views", "accounts_engaged", "total_interactions", "views"]
IG_MEDIA_METRICS = ["reach", "views", "saved", "shares", "total_interactions"]

notes = []


def parse_ts(s):
    return dt.datetime.strptime(s[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=dt.timezone.utc).astimezone(MYT)


def chunks(since, until, days=30):
    cur = since
    while cur < until:
        end = min(cur + dt.timedelta(days=days), until)
        yield cur, end
        cur = end


def try_get(label, path, **params):
    try:
        return meta.get(path, **params)
    except meta.GraphError as exc:
        notes.append(f"{label}: {exc}")
        return None


def fb_section(since, until):
    page = try_get("FB page", meta.PAGE_ID, fields="name,followers_count,fan_count") or {}
    totals = {}
    for metric in FB_PAGE_METRICS:
        total, ok = 0, False
        for a, b in chunks(since, until, 90):
            res = try_get(f"FB insight {metric}", f"{meta.PAGE_ID}/insights", metric=metric, period="day",
                          since=int(a.timestamp()), until=int(b.timestamp()))
            if not res:
                break
            for row in res.get("data", []):
                for v in row.get("values", []):
                    if isinstance(v.get("value"), (int, float)):
                        total += v["value"]
                        ok = True
        if ok:
            totals[metric] = total
    posts = []
    try:
        rows = meta.get_all(f"{meta.PAGE_ID}/published_posts",
                            fields="created_time,message,permalink_url,shares,"
                                   "reactions.summary(total_count).limit(0),comments.summary(total_count).limit(0)",
                            since=int(since.timestamp()), until=int(until.timestamp()), limit=50)
        for p in rows:
            r = p.get("reactions", {}).get("summary", {}).get("total_count", 0)
            c = p.get("comments", {}).get("summary", {}).get("total_count", 0)
            s = p.get("shares", {}).get("count", 0)
            link = p.get("permalink_url") or ""
            kind = "REEL" if "/reel/" in link else ("VIDEO" if "/videos/" in link else "POST")
            posts.append({"platform": "Facebook", "time": parse_ts(p["created_time"]), "type": kind,
                          "text": (p.get("message") or "").replace("\n", " ")[:70], "link": p.get("permalink_url"),
                          "likes": r, "comments": c, "shares": s, "saved": None, "reach": None, "views": None,
                          "engagement": r + c + s})
    except meta.GraphError as exc:
        notes.append(f"FB posts: {exc}")
    return page, totals, posts


def ig_section(since, until):
    acc = try_get("IG akaun", meta.IG_ID, fields="username,followers_count,media_count") or {}
    totals = {}
    for metric in IG_ACCOUNT_METRICS:
        total, ok = 0, False
        for a, b in chunks(since, until, 30):
            res = try_get(f"IG insight {metric}", f"{meta.IG_ID}/insights", metric=metric, period="day",
                          metric_type="total_value", since=int(a.timestamp()), until=int(b.timestamp()))
            if not res:
                break
            for row in res.get("data", []):
                val = row.get("total_value", {}).get("value")
                if isinstance(val, (int, float)):
                    total += val
                    ok = True
        if ok:
            totals[metric] = total
    posts = []
    try:
        rows = meta.get_all(f"{meta.IG_ID}/media",
                            fields="id,timestamp,caption,media_type,media_product_type,permalink,like_count,comments_count",
                            limit=50, stop=lambda last: parse_ts(last["timestamp"]) < since)
    except meta.GraphError as exc:
        notes.append(f"IG media: {exc}")
        rows = []
    media_denied = False
    for m in rows:
        t = parse_ts(m["timestamp"])
        if not (since <= t <= until):
            continue
        ins = {}
        if not media_denied:
            for metric in IG_MEDIA_METRICS:
                try:
                    res = meta.get(f"{m['id']}/insights", metric=metric)
                    ins[metric] = res["data"][0]["values"][0]["value"]
                except meta.GraphError as exc:
                    if "(10)" in str(exc) or "permission" in str(exc).lower():
                        notes.append(f"IG media insights: {exc}")
                        media_denied = True
                        break
                except (KeyError, IndexError):
                    pass
        likes, comments = m.get("like_count") or 0, m.get("comments_count") or 0
        kind = "REEL" if m.get("media_product_type") == "REELS" else m.get("media_type", "")
        posts.append({"platform": "Instagram", "time": t, "type": kind,
                      "text": (m.get("caption") or "").replace("\n", " ")[:70], "link": m.get("permalink"),
                      "likes": likes, "comments": comments, "shares": ins.get("shares"), "saved": ins.get("saved"),
                      "reach": ins.get("reach"), "views": ins.get("views"),
                      "engagement": ins.get("total_interactions", likes + comments)})
    return acc, totals, posts


def fmt(v):
    return "–" if v is None else f"{v:,}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--since")
    ap.add_argument("--until")
    args = ap.parse_args()
    today = dt.datetime.now(MYT).replace(hour=0, minute=0, second=0, microsecond=0)
    since = dt.datetime.fromisoformat(args.since).replace(tzinfo=MYT) if args.since else today - dt.timedelta(days=7)
    until = (dt.datetime.fromisoformat(args.until).replace(tzinfo=MYT) + dt.timedelta(days=1)) if args.until \
        else today + dt.timedelta(days=1)
    until = min(until, dt.datetime.now(MYT))

    page, fb_totals, fb_posts = fb_section(since, until)
    acc, ig_totals, ig_posts = ig_section(since, until)
    posts = sorted(fb_posts + ig_posts, key=lambda p: p["time"])

    label = f"{since:%Y-%m-%d}_{(until - dt.timedelta(seconds=1)):%Y-%m-%d}"
    out_dir = ROOT / "reports"
    out_dir.mkdir(exist_ok=True)

    with open(out_dir / f"{label}-insights.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["platform", "masa", "jenis", "likes", "komen", "shares", "saves", "reach", "views", "penglibatan", "pautan", "caption"])
        for p in posts:
            w.writerow([p["platform"], p["time"].strftime("%Y-%m-%d %H:%M"), p["type"], p["likes"], p["comments"],
                        p["shares"], p["saved"], p["reach"], p["views"], p["engagement"], p["link"], p["text"]])

    L = [f"# Laporan Analitik Media Sosial – Bina Impian Empire",
         f"Tempoh: **{since:%d %b %Y} – {(until - dt.timedelta(seconds=1)):%d %b %Y}** (waktu Malaysia)  ",
         f"Dijana: {dt.datetime.now(MYT):%d %b %Y %H:%M}", "",
         "## Ringkasan akaun", "",
         "| | Facebook | Instagram |", "|---|---|---|",
         f"| Akaun | {page.get('name', '–')} | @{acc.get('username', '–')} |",
         f"| Followers (sekarang) | {fmt(page.get('followers_count'))} | {fmt(acc.get('followers_count'))} |",
         f"| Bilangan post dalam tempoh | {len(fb_posts)} | {len(ig_posts)} |",
         f"| Jumlah penglibatan post | {fmt(sum(p['engagement'] or 0 for p in fb_posts))} | {fmt(sum(p['engagement'] or 0 for p in ig_posts))} |",
         ""]
    if fb_totals or ig_totals:
        L += ["## Metrik akaun (jumlah harian dalam tempoh)", "", "| Metrik | Nilai |", "|---|---|"]
        L += [f"| FB {k} | {fmt(v)} |" for k, v in fb_totals.items()]
        L += [f"| IG {k} | {fmt(v)} |" for k, v in ig_totals.items()]
        L.append("")

    top = sorted(posts, key=lambda p: (p["reach"] or 0, p["engagement"] or 0), reverse=True)[:10]
    L += ["## 10 post terbaik", "", "| # | Platform | Tarikh | Jenis | Reach | Views | Likes | Komen | Shares | Saves | Post |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for i, p in enumerate(top, 1):
        L.append(f"| {i} | {p['platform']} | {p['time']:%d/%m %H:%M} | {p['type']} | {fmt(p['reach'])} | {fmt(p['views'])} | "
                 f"{fmt(p['likes'])} | {fmt(p['comments'])} | {fmt(p['shares'])} | {fmt(p['saved'])} | [{p['text'][:40] or 'pautan'}]({p['link']}) |")
    L.append("")

    by_type = defaultdict(list)
    for p in posts:
        by_type[(p["platform"], p["type"])].append(p)
    L += ["## Prestasi ikut jenis post", "", "| Platform | Jenis | Bil. post | Purata penglibatan | Purata reach |", "|---|---|---|---|---|"]
    for (plat, kind), ps in sorted(by_type.items()):
        reach = [p["reach"] for p in ps if p["reach"] is not None]
        L.append(f"| {plat} | {kind} | {len(ps)} | {sum(p['engagement'] or 0 for p in ps) / len(ps):.1f} | "
                 f"{(sum(reach) / len(reach)) if reach else 0:,.0f} |" if reach else
                 f"| {plat} | {kind} | {len(ps)} | {sum(p['engagement'] or 0 for p in ps) / len(ps):.1f} | – |")
    L.append("")

    by_hour = defaultdict(list)
    for p in posts:
        by_hour[p["time"].hour].append(p["engagement"] or 0)
    if by_hour:
        L += ["## Waktu post", "", "| Jam (MYT) | Bil. post | Purata penglibatan |", "|---|---|---|"]
        for h in sorted(by_hour):
            L.append(f"| {h:02d}:00 | {len(by_hour[h])} | {sum(by_hour[h]) / len(by_hour[h]):.1f} |")
        L.append("")

    if notes:
        L += ["## Nota: data yang tak dapat ditarik", ""]
        L += [f"- {n}" for n in dict.fromkeys(notes)]
        L += ["", "Biasanya sebab token belum ada kebenaran `read_insights`, `pages_read_user_content` atau "
                  "`instagram_manage_insights`. Lihat social/README.md.", ""]

    (out_dir / f"{label}-insights.md").write_text("\n".join(L), encoding="utf-8")
    print(f"Laporan: reports/{label}-insights.md ({len(posts)} post, {len(set(notes))} nota)")


if __name__ == "__main__":
    main()
