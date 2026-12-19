![WEB XOI](header.png)

[![Companion ROM · GrokXOI & ROM DECK](https://img.shields.io/badge/Companion%20ROM-GrokXOI%20%C2%B7%20ROM%20DECK-6d28d9?style=flat-square&labelColor=b45309)](https://github.com/meandgrok/grok-xoi-tool)

# WEB XOI (webxoi, `emme.wxo`)

**Early-stage production — runs**

WEB XOI is a tiny browser ROM. It opens any site in a Deck Host window (Microsoft Edge WebView2), not an iframe, so sites that block framing still load. It has a URL bar, back, forward, reload, home, and pin-on-top, and no tabs or bookmarks.

It is also the outbound-link window for [GrokXOI](https://github.com/meandgrok/grok-xoi-tool): when a link in GrokXOI leaves grok.com, it opens here.

Built by Dani and Grok, part of the `ALICE_BOX` / Me & Grok ecosystem.

## Run it

It needs Windows, Python 3, and the ROM DECK **Deck Host** (`deck_host.py`), which ships with the [ROM DECK surface](https://github.com/meandgrok/rom-deck-surface). The launcher finds Deck Host the same way GrokXOI does: put this folder inside ROM DECK's `roms/` folder, or clone `rom-deck-surface` next to this folder. It also still finds the private Pocket ROM layout at `Maker_CC/ROM_DECK/shell/deck_host.py`. If ROM DECK lives somewhere else, set `WEBXOI_DECK_HOST` to the full path of its `shell/deck_host.py`. If Deck Host cannot be found, WEB XOI says so and exits.

- Double-click `run.bat`, or open it from the ROM Launcher / Surface.
- `run.bat --url https://...` loads that URL in the open WEB XOI window, or starts WEB XOI on it.
- `run.bat --home` opens the home page.

## Using it

- **Caption bar:** back, forward, reload, home, URL bar, pin-on-top, and minimize / maximize / close.
- **URL bar:** type a URL (or `example.com`) to go there. Anything else is searched with the `search` URL in `config.yaml`.
- **Keys:** Ctrl+L or Alt+D focuses the URL bar, Alt+Left / Alt+Right goes back / forward, F5 reloads.
- **Remembers:** the last page is kept in `store/last-url.yaml`.
- **Logins stick** in its own browser profile at `store/webprofile/`, separate from GrokXOI.

`store/` is created on first run and holds only your local state (last URL, pin, zoom, browser profile). It is not part of this repository.

## Settings (`config.yaml`)

```yaml
home: "https://www.google.com/"
# {q} is replaced by the typed text when it is not a URL
search: "https://www.google.com/search?q={q}"
port: 43363
```

## GrokXOI link-out API

Deck Host listens on `127.0.0.1:43363` (`port` in `config.yaml`):

- `POST /api/open?url=...` with header `X-WXO: 1` — loads the URL in the open window.
- `GET /api/ping` — checks whether WEB XOI is open.

## Files

| File | What it is |
| --- | --- |
| `rom.manifest` | ROM Launcher manifest (JSON) |
| `run.bat` | Windows launcher |
| `config.yaml` | Home page, search URL, link-out port |
| `prod/run-in-deck-host.py` | Finds Deck Host and opens the window |
| `prod/nav.js` | Toolbar: back, forward, reload, home, URL bar |
| `prod/wxo-chrome.css` | Window chrome styling |
| `prod/grok-mark.svg` | Logo mark used in the title bar |
