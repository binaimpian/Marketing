#!/usr/bin/env python3
"""Terbitkan CW Threads @contractorguyy yang dah sampai masa.

Guna:  python3 publish.py jadual.json [--dry-run]

- Token Threads disuntik oleh proxy (host graph.threads.net).
- CW diterbit kalau masanya (MYT) dah lepas, tapi tak lebih 3 jam lepas.
- Rekod CW yang dah keluar disimpan dalam posted-<nama>.json.
- parts: senarai teks; parts[0] = main, selebihnya reply bersambung.
- media (untuk main sahaja): [{"type": "image"|"video", "url": ...}]
  0 = teks, 1 = gambar/video, 2+ = carousel.
- community: nama community/topic (cth "Malaysia Threads"), dihantar
  sebagai topic_tag pada main sahaja. Kosong = tiada.
"""
import json, sys, time, urllib.request, urllib.parse, urllib.error
from datetime import datetime, timedelta, timezone
from pathlib import Path

API = "https://graph.threads.net/v1.0"
MYT = timezone(timedelta(hours=8))
WINDOW = timedelta(hours=3)


def call(method, path, params=None):
    url = f"{API}/{path}"
    data = None
    if params:
        enc = urllib.parse.urlencode(params)
        if method == "GET":
            url += "?" + enc
        else:
            data = enc.encode()
    # Cipta container (POST me/threads) tak terbit apa-apa, jadi selamat diulang
    # bila Threads pulangkan ralat sementara (is_transient). threads_publish tak diulang di sini.
    tries = 4 if (method == "POST" and path == "me/threads") else 1
    for attempt in range(tries):
        req = urllib.request.Request(url, data=data, method=method)
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            body = e.read().decode()
            if attempt < tries - 1 and '"is_transient":true' in body.replace(" ", ""):
                print(f"ralat sementara pada {path}, cuba lagi dalam {20 * (attempt + 1)}s")
                time.sleep(20 * (attempt + 1))
                continue
            raise RuntimeError(f"{method} {path}: {e.code} {body[:400]}")


def wait_ready(cid, tries=60):
    for _ in range(tries):
        s = call("GET", cid, {"fields": "status,error_message"})
        if s.get("status") == "FINISHED":
            return
        if s.get("status") in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"container {cid}: {s}")
        time.sleep(5)
    raise RuntimeError(f"container {cid} belum siap")


def media_params(m):
    if m["type"] == "video":
        return {"media_type": "VIDEO", "video_url": m["url"]}
    return {"media_type": "IMAGE", "image_url": m["url"]}


def create_container(text, media, reply_to=None, tag=None):
    extra = {}
    if reply_to:
        extra["reply_to_id"] = reply_to
    if tag:
        extra["topic_tag"] = tag
    if not media:
        p = {"media_type": "TEXT", "text": text}
    elif len(media) == 1:
        p = {**media_params(media[0]), "text": text}
    else:
        kids = []
        for m in media[:20]:
            k = call("POST", "me/threads", {**media_params(m), "is_carousel_item": "true"})["id"]
            wait_ready(k)
            kids.append(k)
        p = {"media_type": "CAROUSEL", "children": ",".join(kids), "text": text}
    cid = call("POST", "me/threads", {**p, **extra})["id"]
    wait_ready(cid)
    return cid


def publish(cid):
    time.sleep(10)
    try:
        return call("POST", "me/threads_publish", {"creation_id": cid})["id"]
    except RuntimeError as e:
        if "4279009" not in str(e):
            raise
        print(f"media {cid} belum dijumpai, cuba sekali lagi dalam 30s")
        time.sleep(30)
        return call("POST", "me/threads_publish", {"creation_id": cid})["id"]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    dry = "--dry-run" in sys.argv
    src = Path(args[0]) if args else Path(__file__).with_name("jadual.json")
    if not src.is_absolute():
        src = Path(__file__).parent / src
    state_f = src.with_name("posted-" + src.stem + ".json")
    posts = json.loads(src.read_text())
    state = json.loads(state_f.read_text()) if state_f.exists() else {}

    me = call("GET", "me", {"fields": "id,username"})
    now = datetime.now(MYT)
    print(f"Akaun: @{me['username']} | sekarang {now:%Y-%m-%d %H:%M} MYT")

    due = []
    for p in posts:
        if p["cwm"] in state:
            continue
        at = datetime.fromisoformat(f"{p['date']}T{p['time']}").replace(tzinfo=MYT)
        if at <= now <= at + WINDOW:
            due.append(p)
        elif now > at + WINDOW:
            print(f"TERLEPAS {p['cwm']} ({p['date']} {p['time']}), tak diterbit")
    if not due:
        print("Tiada CW yang sampai masa.")
        return
    for p in due:
        parts = p["parts"]
        if p.get("perlu_gambar") and not p.get("media"):
            print(f"TUNGGU GAMBAR {p['cwm']} ({p['date']} {p['time']}): perlu gambar, media kosong. Tak diterbit.")
            continue
        if dry:
            print(f"[dry-run] {p['cwm']} {p['time']} | {len(parts)} bahagian | "
                  f"media {len(p.get('media') or [])} | community {p.get('community') or '-'} | {parts[0][:50]!r}")
            continue
        ids, prev = [], None
        for i, text in enumerate(parts):
            cid = create_container(text, (p.get("media") or []) if i == 0 else [], prev,
                                   p.get("community") if i == 0 else None)
            prev = publish(cid)
            ids.append(prev)
            time.sleep(5)
        info = call("GET", ids[0], {"fields": "permalink,topic_tag"})
        state[p["cwm"]] = {"media_ids": ids, "permalink": info.get("permalink"),
                           "topic_tag": info.get("topic_tag"),
                           "posted_at": datetime.now(MYT).isoformat(timespec="minutes")}
        state_f.write_text(json.dumps(state, indent=2, ensure_ascii=False))
        print(f"DITERBIT {p['cwm']} -> {info.get('permalink')} (tag: {info.get('topic_tag')})")


if __name__ == "__main__":
    main()
