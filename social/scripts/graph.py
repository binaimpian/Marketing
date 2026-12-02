import os
import re
import sys

import requests

BASE = "https://graph.facebook.com/v21.0"
PAGE = "1787912827893321"
IG = "17841428698963927"
TOKEN = os.environ.get("META_PAGE_TOKEN", "")


class GraphError(Exception):
    def __init__(self, label, *, rejected=False):
        super().__init__(label)
        self.rejected = rejected


def graph(method, path, *, timeout=(10, 30), **kwargs):
    if not TOKEN:
        raise GraphError("Secret META_PAGE_TOKEN belum tersedia.")
    try:
        response = requests.request(
            method, f"{BASE}/{path}",
            headers={"Authorization": f"Bearer {TOKEN}"},
            allow_redirects=False, timeout=timeout, **kwargs,
        )
        body = response.json()
    except (requests.RequestException, ValueError):
        raise GraphError("Sambungan atau respons Meta gagal.") from None
    if not isinstance(body, dict):
        raise GraphError("Format respons Meta tidak dijangka.")
    error = body.get("error")
    if not response.ok or error:
        code = error.get("code") if isinstance(error, dict) else None
        code = code if type(code) is int else "-"
        rejected = (400 <= response.status_code < 500 and
                    isinstance(error, dict) and not error.get("is_transient"))
        raise GraphError(f"Meta HTTP {response.status_code}, kod {code}", rejected=rejected)
    if response.is_redirect:
        raise GraphError("Meta mengembalikan pengalihan yang tidak dijangka.")
    return body


def pages(path, **params):
    seen = set()
    for _ in range(500):
        body = graph("GET", path, params=params)
        yield from body["data"]
        paging = body.get("paging", {})
        if not paging.get("next"):
            return
        after = paging.get("cursors", {}).get("after")
        if not after or after in seen:
            raise GraphError("Kursor Meta hilang atau berulang.")
        seen.add(after)
        params["after"] = after
    raise GraphError("Had 500 halaman API dicapai.")


def object_id(body, key="id"):
    value = body.get(key)
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]+(?:_[0-9]+)?", value):
        raise GraphError("ID Meta tiada atau tidak sah.")
    return value


def scrub(value):
    return value.replace(TOKEN, "[dirahsiakan]") if TOKEN else value


def run(main):
    try:
        sys.exit(main())
    except GraphError as error:
        sys.exit(scrub(str(error)))
    except Exception as error:
        # Elakkan traceback yang mungkin memaparkan URL atau kandungan respons.
        sys.exit(f"Ralat program: {type(error).__name__}")
