#!/usr/bin/env python3
"""webxoi (emme.wxo) - a tiny browser in a Deck Host window. No local web server;
Deck Host itself listens on 127.0.0.1:<port> for /api/open (GrokXOI link-out).

  python run-in-deck-host.py              open at the last URL (or home)
  python run-in-deck-host.py --url URL    open URL; if webxoi is already open, load it there
  python run-in-deck-host.py --home       open the home page (GrokXOI's web button uses this)
  already open and no --url: bring the open webxoi window to the front

Finding the Deck Host (first match wins), the same way GrokXOI finds it:
  1. the WEBXOI_DECK_HOST (or GROKXOI_DECK_HOST) environment variable (full path to deck_host.py)
  2. this ROM dropped into ROM DECK's roms/ folder:  <ROM DECK>/shell/deck_host.py
  3. this ROM cloned next to ROM DECK:  ../rom-deck-surface/shell/deck_host.py
  4. the private Pocket ROM layout:  .../Maker_CC/ROM_DECK/shell/deck_host.py
"""

from __future__ import annotations

import json
import os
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
sys.dont_write_bytecode = True


def _ancestors(path: Path, depth: int = 4) -> list[Path]:
    out = [path]
    for _ in range(depth):
        if out[-1].parent == out[-1]:
            break
        out.append(out[-1].parent)
    return out


def find_deck_host() -> Path | None:
    for var in ("WEBXOI_DECK_HOST", "GROKXOI_DECK_HOST"):
        env = os.environ.get(var, "").strip()
        if env:
            p = Path(env).expanduser()
            return p if p.is_file() else None
    candidates: list[Path] = []
    for base in _ancestors(ROM):
        candidates.append(base / "shell" / "deck_host.py")
        for name in ("rom-deck-surface", "ROM_DECK"):
            candidates.append(base / name / "shell" / "deck_host.py")
        candidates.append(base / "Maker_CC" / "ROM_DECK" / "shell" / "deck_host.py")
    for c in candidates:
        if c.is_file():
            return c
    return None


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
    deck_host = find_deck_host()
    if deck_host is None:
        for var in ("WEBXOI_DECK_HOST", "GROKXOI_DECK_HOST"):
            env = os.environ.get(var, "").strip()
            if env:
                print(f"webxoi: {var} is set but deck_host.py was not found at: {env}", file=sys.stderr)
                return 1
        print(
            "webxoi needs the Deck Host window runtime from ROM DECK (rom-deck-surface),\n"
            "and could not find shell/deck_host.py.\n"
            "Put this folder inside ROM DECK's roms/ folder, or clone ROM DECK next to it,\n"
            "or set WEBXOI_DECK_HOST to the full path of ROM DECK's shell/deck_host.py.\n"
            "ROM DECK: https://github.com/meandgrok/rom-deck-surface",
            file=sys.stderr,
        )
        return 1
    last = str(read_yaml_flat(LAST).get("last_url") or "")
    start = want or (last if is_web(last) else home)
    STORE.mkdir(parents=True, exist_ok=True)
    cmd = [
        sys.executable, str(deck_host),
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
