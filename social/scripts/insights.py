import csv
import os
from collections import defaultdict
from datetime import date, datetime, time, timedelta
from pathlib import Path
from statistics import mean
from zoneinfo import ZoneInfo

from graph import IG, PAGE, GraphError, graph, object_id, pages, run, scrub

MY = ZoneInfo("Asia/Kuala_Lumpur")
DAY = timedelta(days=1)
FIELDS = ["platform", "jenis", "masa_malaysia", "permalink", "interaksi",
          "reaksi_suka", "komen", "kongsi", "simpan", "jangkauan", "tontonan"]


def timestamp(day):
    return int(datetime.combine(day, time.min, MY).timestamp())


def number(value):
    return value if type(value) is int and value >= 0 else None


def count(body, key):
    return number((body.get(key) or {}).get("summary", {}).get("total_count"))


def md(value):
    if value is None:
        return "—"
    return scrub(str(value)).replace("|", "&#124;").replace("<", "&lt;").replace("\n", " ")


def table(headers, rows):
    return "\n".join([
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
        *("| " + " | ".join(map(md, row)) + " |" for row in rows),
    ])


def scope(start, end):
    while start < end:
        stop = min(start + timedelta(days=30), end)
        yield start, stop
        start = stop


class Report:
    def __init__(self):
        self.issues = defaultdict(int)
        self.rows = []
        self.summary = []

    def get(self, label, path, **params):
        try:
            return graph("GET", path, params=params)
        except GraphError as error:
            self.issues[f"{label} ({error})"] += 1
            return {}

    def listing(self, label, path, **params):
        try:
            yield from pages(path, **params)
        except (GraphError, KeyError, TypeError):
            self.issues[f"{label}: senarai tidak lengkap"] += 1

    def metric(self, label, path, metric, **params):
        body = self.get(f"{label}/{metric}", path, metric=metric, **params)
        for item in body.get("data", []):
            if item.get("name") != metric:
                continue
            if "total_value" in item:
                return number(item["total_value"].get("value"))
            values = [number(value.get("value")) for value in item.get("values", [])]
            if values and None not in values:
                return sum(values)
        if body:
            self.issues[f"{label}/{metric}: nilai tiada"] += 1
        return None

    def accounts(self, start, end):
        for label, path, fields in (
            ("Facebook", PAGE, ("followers_count", "fan_count")),
            ("Instagram", IG, ("followers_count", "media_count")),
        ):
            account = self.get(label, path, fields=",".join(fields))
            self.summary.extend((label, field, "Semasa", number(account.get(field))) for field in fields)

        # Query separately so a retired or account-specific metric cannot hide valid ones.
        for first, stop in scope(start, end):
            period = f"{first} hingga {stop - DAY}"
            date_params = {"since": timestamp(first), "until": timestamp(stop), "period": "day"}
            for metric in ("page_impressions_unique", "page_post_engagements", "page_follows"):
                value = self.metric("Halaman FB", f"{PAGE}/insights", metric, **date_params)
                name = f"{metric} (jumlah harian)"
                self.summary.append(("Facebook", name, period, value))
            for metric in ("reach", "profile_views", "accounts_engaged", "total_interactions"):
                value = self.metric("Akaun IG", f"{IG}/insights", metric,
                                    metric_type="total_value", **date_params)
                self.summary.append(("Instagram", metric, period, value))

    def posts(self, first, stop):
        fb_fields = ("created_time,message,permalink_url,shares,status_type,"
                     "attachments{media_type},reactions.summary(total_count).limit(0),"
                     "comments.summary(total_count).limit(0)")
        ig_fields = "id,timestamp,caption,media_type,media_product_type,permalink,like_count,comments_count"
        for platform, path, fields, time_field in (
            ("Facebook", f"{PAGE}/published_posts", fb_fields, "created_time"),
            ("Instagram", f"{IG}/media", ig_fields, "timestamp"),
        ):
            bounds = {"since": timestamp(first), "until": timestamp(stop)} if platform == "Facebook" else {}
            for item in self.listing(platform, path, fields=fields, limit=100, **bounds):
                try:
                    when = datetime.fromisoformat(item[time_field]).astimezone(MY)
                except (KeyError, ValueError, TypeError):
                    self.issues[f"{platform}: tarikh post tidak sah"] += 1
                    continue
                if first <= when.date() < stop:
                    self.rows.append(self.post(platform, when, item))

    def post(self, platform, when, item):
        metrics = {}
        if platform == "Facebook":
            reactions = count(item, "reactions")
            comments = count(item, "comments")
            shares = number((item.get("shares") or {}).get("count"))
            attachments = (item.get("attachments") or {}).get("data", [])
            kind = (attachments[0].get("media_type") if attachments else None) or item.get("status_type")
            permalink = item.get("permalink_url")
        else:
            reactions = number(item.get("like_count"))
            comments = number(item.get("comments_count"))
            kind = "REELS" if item.get("media_product_type") == "REELS" else item.get("media_type")
            permalink = item.get("permalink")
            if kind in {"IMAGE", "VIDEO", "CAROUSEL_ALBUM", "REELS"}:
                path = f"{object_id(item)}/insights"
                for field, metric in (("jangkauan", "reach"), ("tontonan", "views"),
                                      ("simpan", "saved"), ("kongsi", "shares"),
                                      ("interaksi_meta", "total_interactions")):
                    metrics[field] = self.metric(f"Media IG {kind}", path, metric)
            shares = metrics.get("kongsi")

        # Common ranking across platforms. Platform-specific metrics stay separate.
        interactions = reactions + comments if reactions is not None and comments is not None else None
        return dict(platform=platform, jenis=kind or "Tidak diketahui",
                    masa_malaysia=when.isoformat(timespec="minutes"), permalink=permalink,
                    interaksi=interactions, reaksi_suka=reactions, komen=comments,
                    kongsi=shares, simpan=metrics.get("simpan"), jangkauan=metrics.get("jangkauan"),
                    tontonan=metrics.get("tontonan"), interaksi_meta=metrics.get("interaksi_meta"))

    def save(self, today, first, last):
        stem = Path("reports") / f"{today}-insights"
        stem.parent.mkdir(exist_ok=True)
        ranked = sorted((row for row in self.rows if row["interaksi"] is not None),
                        key=lambda row: (row["interaksi"], row["masa_malaysia"]), reverse=True)
        types, hours = defaultdict(list), defaultdict(list)
        for row in ranked:
            types[row["platform"], row["jenis"]].append(row["interaksi"])
            hours[row["platform"], row["masa_malaysia"][11:13] + ":00"].append(row["interaksi"])

        def averages(groups):
            return [(*group, len(values), f"{mean(values):.1f}") for group, values in
                    sorted(groups.items(), key=lambda item: (item[0][0], -mean(item[1]), item[0][1]))]

        sections = [
            f"# Laporan media sosial · {today}\n\nTempoh {first} hingga {last} (waktu Malaysia).",
            "## Ringkasan akaun\n\n" + table(["Platform", "Metrik", "Tempoh", "Nilai"], self.summary),
            "## 10 post terbaik\n\n" + table(["Platform", "Jenis", "Masa MY", "Interaksi", "Pautan"],
                ([row[key] for key in ("platform", "jenis", "masa_malaysia", "interaksi", "permalink")]
                 for row in ranked[:10])),
            "## Perbandingan jenis post\n\n" + table(["Platform", "Jenis", "Post", "Purata interaksi"], averages(types)),
            "## Waktu post terbaik\n\n" + table(["Platform", "Jam MY", "Post", "Purata interaksi"], averages(hours)),
            "Kedudukan menggunakan jumlah reaksi atau suka dan komen. "
            "Jam disusun mengikut purata dalam setiap platform. Bilangan post menunjukkan saiz sampel. "
            "Jumlah harian jangkauan Facebook boleh mengira orang yang sama pada hari berlainan. "
            "— menandakan nilai tiada.",
            "## Semakan API\n\n" + (table(["Semakan", "Kejadian"], sorted(self.issues.items()))
                                     if self.issues else "Semua semakan API selesai."),
        ]
        stem.with_suffix(".md").write_text(scrub("\n\n".join(sections) + "\n"), encoding="utf-8")
        with stem.with_suffix(".csv").open("w", newline="", encoding="utf-8") as output:
            writer = csv.DictWriter(output, fieldnames=[*FIELDS, "interaksi_meta"])
            writer.writeheader()
            for row in sorted(self.rows, key=lambda item: item["masa_malaysia"], reverse=True):
                clean = {key: scrub(value) if isinstance(value, str) else value for key, value in row.items()}
                for key, value in clean.items():
                    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
                        clean[key] = "'" + value
                writer.writerow(clean)


def main():
    today = datetime.now(MY).date()
    first = date.fromisoformat(os.environ.get("REPORT_SINCE") or str(today - 7 * DAY))
    last = date.fromisoformat(os.environ.get("REPORT_UNTIL") or str(today - DAY))
    if first > last or last > today:
        raise GraphError("Pilih julat tarikh sah hingga hari ini.")
    report = Report()
    report.accounts(first, last + DAY)
    report.posts(first, last + DAY)
    if all(row[-1] is None for row in report.summary) and not report.rows:
        raise GraphError("Tiada data boleh dibaca daripada Meta. " + "; ".join(sorted(report.issues)))
    report.save(today, first, last)
    print(f"Laporan siap: {len(report.rows)} post, {sum(report.issues.values())} semakan API perlu perhatian.")


if __name__ == "__main__":
    run(main)
