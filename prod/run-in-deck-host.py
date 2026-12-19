#!/usr/bin/env python3
"""webxoi (emme.wxo) - a tiny browser in a Deck Host window. No local web server;
Deck Host itself listens on 127.0.0.1:<port> for /api/open (GrokXOI link-out).

  python run-in-deck-host.py              open at the last URL (or home)
  python run-in-deck-host.py --url URL    open URL; if webxoi is already open, load it there
  python run-in-deck-host.py --home       open the home page (GrokXOI's web button uses this)
  already open and no --url: bring the open webxoi window to the front
"""

from __future__ import annotations

import json
import subprocess
import sys
import urllib.request
from pathlib import Path
from urllib.parse import urlencode, urlparse

PROD = Path(__file__).resolve().parent
ROM = PROD.parent
STORE = ROM / "store"
CONFIG = ROM / "config.yaml"
LAST = STORE / "last-url.yaml"
DECK_HOST_PY = PROD.parents[2] / "Maker_CC" / "ROM_DECK" / "shell" / "deck_host.py"


def read_yaml_flat(path: Path) -> dict:
    """Flat `key: value` YAML (our own small files). Quoted values use JSON string rules."""
    out: dict = {}
    try:
        text = path.read_text(encoding="utf-8-sig")
    except OSError:
        return out
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        key, val = line.split(":", 1)
        val = val.strip()
        if val.startswith('"'):
            try:
                val = json.loads(val)
            except ValueError:
                val = val.strip('"')
        out[key.strip()] = val
    return out


def is_web(url: str) -> bool:
    p = urlparse(url or "")
    return p.scheme in ("http", "https") and bool(p.netloc)


def try_open_running(port: int, url: str) -> bool:
    req = urllib.request.Request(
        f"http://127.0.0.1:{port}/api/open?" + urlencode({"url": url}),
        data=b"", method="POST", headers={"X-WXO": "1"},
    )
    try:
        with urllib.request.urlopen(req, timeout=1.5) as r:
            return r.status == 200
    except Exception:
        return False


def is_running(port: int) -> bool:
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/ping", timeout=1.0) as r:
            return r.status == 200
    except Exception:
        return False


def try_focus_running(port: int) -> bool:
    req = urllib.request.Request(
        f"http://127.0.0.1:{port}/api/focus", data=b"", method="POST", headers={"X-WXO": "1"}
    )
    try:
        with urllib.request.urlopen(req, timeout=1.5) as r:
            return r.status == 200
    except Exception:
        return False


def main(argv: list[str]) -> int:
    cfg = read_yaml_flat(CONFIG)
    home = str(cfg.get("home") or "https://www.google.com/")
    search = str(cfg.get("search") or "https://www.google.com/search?q={q}")
    port = int(cfg.get("port") or 43363)
    want = ""
    if "--url" in argv:
        i = argv.index("--url")
        want = argv[i + 1] if i + 1 < len(argv) else ""
        if not is_web(want):
            print(f"webxoi: only http/https urls ({want!r})", file=sys.stderr)
            want = ""
    if "--home" in argv and not want:
        want = home
    if is_running(port):
        if not want and try_focus_running(port):
            print("webxoi already open - brought to front")
        elif want and try_open_running(port, want):
            print("webxoi already open - loaded there")
        else:
            print("webxoi already open")
        return 0
    if not DECK_HOST_PY.is_file():
        print(f"Deck Host missing: {DECK_HOST_PY}", file=sys.stderr)
        return 1
    last = str(read_yaml_flat(LAST).get("last_url") or "")
    start = want or (last if is_web(last) else home)
    STORE.mkdir(parents=True, exist_ok=True)
    cmd = [
        sys.executable, str(DECK_HOST_PY),
        "--title", "webxoi",
        "--profile", "desk",
        "--width", "1100",
        "--height", "820",
        "--url", start,
        "--storage-dir", str(STORE / "webprofile"),
        "--keep-login",
        "--pin-button",
        "--native-zoom",
        "--zoom-file", str(STORE / "zoom.json"),
        "--no-status-bar",
        "--caption-css", str(PROD / "wxo-chrome.css"),
        "--caption-js", str(PROD / "nav.js"),
        "--pin-file", str(STORE / "pin.json"),
        "--nav-home", home,
        "--nav-search", search,
        "--nav-last-file", str(LAST),
        "--open-port", str(port),
    ]
    print(f"webxoi - emme.wxo - Deck Host - {start}")
    return subprocess.call(cmd)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
