"""Pembantu kecil untuk Meta Graph API (Facebook Page & Instagram).

Token dibaca dari pemboleh ubah persekitaran META_PAGE_TOKEN dan dihantar
dalam header Authorization. Token TIDAK pernah dicetak.
"""
import os
import time

import requests

GRAPH = "https://graph.facebook.com/v21.0"
PAGE_ID = os.environ.get("META_PAGE_ID", "1787912827893321")
IG_ID = os.environ.get("META_IG_ID", "17841428698963927")


class GraphError(Exception):
    pass


def _headers():
    token = os.environ.get("META_PAGE_TOKEN")
    if not token:
        raise SystemExit("META_PAGE_TOKEN tidak ditetapkan (GitHub secret).")
    return {"Authorization": f"Bearer {token}"}


def _check(resp):
    try:
        data = resp.json()
    except ValueError:
        raise GraphError(f"HTTP {resp.status_code}: respons bukan JSON")
    if "error" in data:
        err = data["error"]
        raise GraphError(f"({err.get('code')}) {err.get('message')}")
    return data


def get(path, **params):
    resp = requests.get(f"{GRAPH}/{path}", params=params, headers=_headers(), timeout=60)
    return _check(resp)


def post(path, data=None, files=None):
    resp = requests.post(f"{GRAPH}/{path}", data=data, files=files, headers=_headers(), timeout=120)
    return _check(resp)


def get_all(path, max_pages=20, stop=None, **params):
    """Ambil semua halaman (paging) untuk edge senarai."""
    out = []
    data = get(path, **params)
    for _ in range(max_pages):
        rows = data.get("data", [])
        out.extend(rows)
        if stop and rows and stop(rows[-1]):
            break
        nxt = data.get("paging", {}).get("next")
        if not nxt:
            break
        data = _check(requests.get(nxt, headers=_headers(), timeout=60))
    return out


def wait_ig_container(container_id, tries=24, delay=5):
    for _ in range(tries):
        status = get(container_id, fields="status_code,status")
        code = status.get("status_code")
        if code == "FINISHED":
            return
        if code in ("ERROR", "EXPIRED"):
            raise GraphError(f"Container IG gagal: {status.get('status')}")
        time.sleep(delay)
    raise GraphError("Container IG tidak siap dalam masa yang ditetapkan")
