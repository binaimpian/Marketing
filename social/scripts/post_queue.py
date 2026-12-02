"""Terbitkan post dari social/queue/*.yml ke Facebook Page dan Instagram.

Setiap fail YAML:
    image: social/images/poster.jpg     # JPEG (IG tak terima webp/png)
    caption: |
      teks caption
    platforms: [facebook, instagram]
    publish_at: "2026-12-10T10:00:00+08:00"

Post yang dah sampai masanya diterbitkan. Keputusan setiap platform direkod
dalam fail tu sendiri (bahagian `result`), supaya platform yang dah berjaya
tak dipost semula. Bila semua platform berjaya, fail dipindah ke social/posted/.

Guna:  python social/scripts/post_queue.py [--dry-run]
"""
import argparse
import datetime as dt
import os
import pathlib
import shutil
import sys

import yaml

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import meta  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
QUEUE = ROOT / "social" / "queue"
POSTED = ROOT / "social" / "posted"
MYT = dt.timezone(dt.timedelta(hours=8))


def raw_url(rel_path):
    repo = os.environ.get("GITHUB_REPOSITORY", "binaimpian/Marketing")
    branch = os.environ.get("SOCIAL_IMAGE_BRANCH") or os.environ.get("GITHUB_REF_NAME", "main")
    return f"https://raw.githubusercontent.com/{repo}/{branch}/{rel_path}"


def post_facebook(item):
    img = ROOT / item["image"]
    with open(img, "rb") as fh:
        res = meta.post(f"{meta.PAGE_ID}/photos",
                        data={"message": item.get("caption", "")},
                        files={"source": (img.name, fh, "image/jpeg")})
    post_id = res.get("post_id") or res.get("id")
    link = meta.get(post_id, fields="permalink_url").get("permalink_url") if res.get("post_id") else None
    return {"id": post_id, "permalink": link}


def post_instagram(item):
    container = meta.post(f"{meta.IG_ID}/media",
                          data={"image_url": raw_url(item["image"]),
                                "caption": item.get("caption", "")})
    meta.wait_ig_container(container["id"])
    res = meta.post(f"{meta.IG_ID}/media_publish", data={"creation_id": container["id"]})
    link = meta.get(res["id"], fields="permalink").get("permalink")
    return {"id": res["id"], "permalink": link}


HANDLERS = {"facebook": post_facebook, "instagram": post_instagram}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="tunjuk apa akan dipost, tanpa post")
    args = ap.parse_args()

    now = dt.datetime.now(MYT)
    files = sorted(list(QUEUE.glob("*.yml")) + list(QUEUE.glob("*.yaml")))
    failures = 0
    for path in files:
        item = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        try:
            when = dt.datetime.fromisoformat(str(item["publish_at"]))
            if when.tzinfo is None:
                when = when.replace(tzinfo=MYT)
            platforms = item.get("platforms") or ["facebook", "instagram"]
            image = ROOT / item["image"]
        except (KeyError, ValueError) as exc:
            print(f"[LANGKAU] {path.name}: format salah ({exc})")
            failures += 1
            continue
        if when > now:
            print(f"[TUNGGU] {path.name}: dijadualkan {when.isoformat()}")
            continue
        if not image.exists():
            print(f"[RALAT] {path.name}: gambar tiada ({item['image']})")
            failures += 1
            continue

        result = item.get("result") or {}
        for platform in platforms:
            if (result.get(platform) or {}).get("id"):
                continue  # dah berjaya sebelum ni
            if platform not in HANDLERS:
                print(f"[LANGKAU] {path.name}: platform tak dikenali '{platform}'")
                continue
            if args.dry_run:
                print(f"[DRY-RUN] {path.name}: akan post ke {platform}")
                continue
            try:
                result[platform] = HANDLERS[platform](item)
                result[platform]["posted_at"] = dt.datetime.now(MYT).isoformat(timespec="seconds")
                print(f"[OK] {path.name} -> {platform}: {result[platform].get('permalink')}")
            except meta.GraphError as exc:
                result[platform] = {"error": str(exc)}
                print(f"[RALAT] {path.name} -> {platform}: {exc}")
                failures += 1

        if args.dry_run:
            continue
        item["result"] = result
        path.write_text(yaml.safe_dump(item, allow_unicode=True, sort_keys=False), encoding="utf-8")
        if all((result.get(p) or {}).get("id") for p in platforms if p in HANDLERS):
            shutil.move(str(path), POSTED / path.name)
            print(f"[SIAP] {path.name} dipindah ke social/posted/")

    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
