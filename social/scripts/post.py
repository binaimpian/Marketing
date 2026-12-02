import os
import re
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

import requests
import yaml

from graph import IG, PAGE, TOKEN, GraphError, graph, object_id, run, scrub

QUEUE = Path("social/queue")
POSTED = Path("social/posted")
MAX_ATTEMPTS = 3


def git(*args):
    subprocess.run(["git", *args], check=True)


def checkpoint(path, post, message):
    path.write_text(yaml.safe_dump(post, allow_unicode=True, sort_keys=False), encoding="utf-8")
    git("add", "--", str(path))
    git("commit", "-m", message)
    git("push", "origin", "HEAD:refs/heads/main")


def container(image_url, caption):
    if requests.get(image_url, timeout=15).status_code != 200:
        raise GraphError("JPEG tidak tersedia pada URL GitHub awam.")
    creation_id = object_id(graph("POST", f"{IG}/media", data={
        "image_url": image_url, "caption": caption,
    }))
    deadline = time.monotonic() + 115
    while time.monotonic() < deadline:
        status = graph("GET", creation_id, params={"fields": "status_code"},
                       timeout=(3, 5)).get("status_code")
        if status == "FINISHED":
            return creation_id
        if status != "IN_PROGRESS":
            raise GraphError("Container Instagram gagal atau tamat tempoh.")
        time.sleep(5)
    raise GraphError("Container Instagram belum siap dalam had masa.")


def publish(path, post, platform, image, image_url):
    state = post.setdefault("delivery", {}).setdefault(platform, {})
    if state.get("id"):
        return
    if state.get("pending"):
        raise GraphError("Hasil terbitan belum disahkan. Semak akaun Meta dahulu.")
    attempts = state.get("attempts", 0)
    if attempts >= MAX_ATTEMPTS:
        raise GraphError("Had percubaan dicapai. Semak dan pulihkan secara manual.")

    state["attempts"] = attempts + 1
    checkpoint(path, post, f"social: record {platform} attempt")
    creation_id = container(image_url, post["caption"]) if platform == "instagram" else None
    state["pending"] = True
    checkpoint(path, post, f"social: checkpoint {platform} publication")
    try:
        if creation_id:
            result = graph("POST", f"{IG}/media_publish", data={"creation_id": creation_id})
        else:
            with image.open("rb") as source:
                result = graph("POST", f"{PAGE}/photos",
                               files={"source": (image.name, source, "image/jpeg")},
                               data={"message": post["caption"]})
        state["id"] = object_id(result, "post_id" if "post_id" in result else "id")
    except GraphError as error:
        if error.rejected:
            state.pop("pending")
            checkpoint(path, post, f"social: record {platform} rejection")
        raise
    state.pop("pending")
    checkpoint(path, post, f"social: record {platform} post ID")


def process(path, revision):
    if path.is_symlink() or (POSTED / path.name).exists():
        raise ValueError("Fail queue tidak sah atau sudah diarkibkan.")
    post = yaml.safe_load(path.read_text(encoding="utf-8"))
    when = datetime.fromisoformat(str(post["publish_at"]))
    if when.tzinfo is None:
        raise ValueError("publish_at mesti mempunyai zon waktu.")
    if when > datetime.now(timezone.utc):
        return
    image = Path(post["image"])
    if (not image.resolve().is_relative_to(Path("social/images").resolve())
            or image.suffix.lower() not in {".jpg", ".jpeg"} or image.is_symlink()):
        raise ValueError("Gambar mesti JPEG dalam social/images/.")
    with image.open("rb") as source:
        if source.read(3) != b"\xff\xd8\xff":
            raise ValueError("Tandatangan fail JPEG tidak sah.")
    git("ls-files", "--error-unmatch", "--", str(image))
    platforms = post["platforms"]
    if (not isinstance(post["caption"], str) or not isinstance(platforms, list)
            or not platforms or any(p not in ("facebook", "instagram") for p in platforms)
            or len(set(platforms)) != len(platforms)):
        raise ValueError("Caption atau platforms tidak sah.")
    image_url = f"https://raw.githubusercontent.com/binaimpian/Marketing/{revision}/{quote(str(image))}"
    errors = []
    for platform in platforms:
        try:
            publish(path, post, platform, image, image_url)
            state = post["delivery"][platform]
            if not state.get("permalink"):
                post_id = object_id(state)
                field = "permalink" if platform == "instagram" else "permalink_url"
                lookups = state.get("permalink_attempts", 0)
                if lookups >= MAX_ATTEMPTS:
                    raise GraphError("Had semakan permalink dicapai.")
                state["permalink_attempts"] = lookups + 1
                checkpoint(path, post, f"social: record {platform} permalink attempt")
                try:
                    url = graph("GET", post_id, params={"fields": field}).get(field)
                except GraphError:
                    if platform == "instagram":
                        raise
                    url = None
                if not url and platform == "facebook":
                    url = f"https://www.facebook.com/{post_id}"
                if not isinstance(url, str) or not url.startswith("https://"):
                    raise GraphError("Permalink belum tersedia.")
                state["permalink"] = scrub(url)
                checkpoint(path, post, f"social: record {platform} permalink")
        except (GraphError, requests.RequestException) as error:
            label = str(error) if isinstance(error, GraphError) else "Semakan URL JPEG gagal."
            errors.append(f"{platform}: {label}")
    if errors:
        raise GraphError("; ".join(errors))
    git("mv", "--", str(path), str(POSTED / path.name))
    git("commit", "-m", "social: archive published queue entry")
    git("push", "origin", "HEAD:refs/heads/main")


def main():
    if os.environ.get("SOCIAL_POSTING_ENABLED") != "true" or os.environ.get("GITHUB_REF") != "refs/heads/main":
        return
    if not TOKEN:
        raise GraphError("Secret META_PAGE_TOKEN belum tersedia.")
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    if not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise GraphError("SHA GitHub tidak sah.")
    failed = False
    for path in sorted(QUEUE.glob("*.y*ml")):
        if path.suffix not in {".yaml", ".yml"}:
            continue
        try:
            process(path, revision)
        except (GraphError, ValueError, OSError, KeyError, TypeError, yaml.YAMLError) as error:
            label = str(error) if isinstance(error, GraphError) else type(error).__name__
            print(scrub(f"{path.name}: {label}"))
            failed = True
    return int(failed)


if __name__ == "__main__":
    run(main)
