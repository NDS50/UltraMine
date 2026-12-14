# Architecture

```
browser (one page, three views: #/  #/check  #/prices)
   │  fetch JSON, same origin only
   ▼
server.py  (FastAPI on 127.0.0.1:8000, one process)
   ├─ GET  /                  web/index.html with {{key}} filled from ui/text.py
   ├─ GET  /design-system     web/design-system.html, the component playground
   ├─ GET  /assets/…          web/assets: css/ and js/ (no build step)
   ├─ GET  /static/fonts/…    bundled woff2 fonts and their licences
   ├─ GET  /static/vendor/…   GSAP, ScrollTrigger and Lenis for the motion layer, with their licences
   ├─ GET  /api/bootstrap     text, choices, saved phones, recyclers, brand and model list
   ├─ POST /api/recommend     the answer for one phone, plus the same phone at all three channels
   ├─ POST /api/slip          the customer slip (?format=html or txt) as a download
   └─ GET  /api/prices        every price in use, with source, date and status
   │
   ▼  in-process call, no network
urbanmine.recommend()  ← data/*.csv, config/params*.json (read at start, re-read when a file changes)
```

There is no database, no sign-in and no outside service. The page and the model always agree because the page
shows only what the server returns, and the server shapes it with the same helpers as the slip (`ui/render.py`).

## Files

| Path | What it does |
|---|---|
| `server.py` | The app: loads prices and settings, validates the phone, calls `recommend()`, shapes the answer, serves the page |
| `web/index.html` | The page: home, check a phone and the price register, with the hand-drawn SVGs |
| `web/design-system.html` | Tokens and every component, drawn with live model answers |
| `web/assets/css/` | `tokens.css` (colour, type, space, fonts), `base.css`, `components.css`, `views.css`, `motion.css` (the motion layer, all under `html.fx`) |
| `web/assets/js/main.js` | Switches views by the address after `#`, starts each view |
| `web/assets/js/check.js` | The tool: inputs, the condition drawing, requests, the answer, the pinned readout |
| `web/assets/js/render.js` | Components shared with the design-system page: placard, range chart, plates, notes |
| `web/assets/js/home.js`, `prices.js` | Home (live main finding, saved phones) and the price register (search and filters) |
| `web/assets/js/motion.js` | The motion layer: hero entrance and depth, scroll arrivals, the exploded phone, card tilt, button pull, smooth scrolling. Off with reduced motion |
| `static/vendor/` | GSAP 3.13 and ScrollTrigger (GSAP standard licence, in each file's header) and Lenis 1.1 (MIT, `LICENSE-lenis.txt`), served locally |
| `web/assets/js/api.js`, `dom.js`, `format.js` | Fetch helpers, DOM helpers (text only, never HTML), text placeholders |
| `ui/text.py` | Every piece of screen text, for both screens. Marathi and Hindi go here later |
| `ui/render.py` | `inr()`, `runs()`, `split_notes()`, the slip text and the printable slip (shared with Streamlit) |
| `app.py`, `ui/style.css` | The Streamlit screen, kept as a fallback until the team signs off |

## API

All responses are JSON unless noted. Money arrives already formatted (`₹14,289`, `−₹4,004`); the browser never
formats a model value. Raw numbers come alongside only where the range chart needs positions.

**`POST /api/recommend`.** Body: the phone as on screen.

| Field | Type | Range |
|---|---|---|
| `brand`, `model` | text | up to 60 and 80 characters |
| `age` | whole months | 0 to 120 |
| `launch`, `working` | rupees | 1,000 to 3,00,000 and 0 to 3,00,000 |
| `weight` | grams | 80 to 400 |
| `screen` | `ok`, `cracked_glass`, `display_dead` | |
| `faults` | any of `no_power`, `port`, `camera`, `speaker`, `back`, `water` | |
| `board` | `no`, `yes`, `unknown` | |
| `battery` | percent | 0 to 100 (ignored when the phone won't power on) |
| `channel` | `local`, `service_centre`, `third_party` | |
| `discounts` | `{fault: percent}` for as-is discounts not yet measured | 0 to 90; missing keys keep the placeholder |

Answer: `answer` (best route, `uncertain`, `wins` out of 100, likely, low and high, all four `routes` with
`reason` when not possible, `why` lines and price `notes` kept apart), `assumptions` (the sliders to show and which
values differ from the placeholders), `channels` (the same phone at each channel, with the repair route's value) and
`channels_same`. A phone the price list can't cover returns 422 with `error.heading` and `error.message`; input
out of range returns 422 with the `fields` named.

**`POST /api/slip?format=html|txt`.** Same body. Returns `urbanmine_slip.html` (fonts embedded, prints offline) or
`urbanmine_slip.txt`. Both say when placeholder prices or the user's own discounts were used.

**`GET /api/prices`.** Rows with part, channel, model or tier, new, used and labour prices, source, date and status
(`ok`, `old` after `stale_after_days`, `undated`), plus the freshness line and the files in use.

## Offline

- Fonts, scripts and styles are local files. The interactive API docs FastAPI offers are switched off because
  they load from a CDN.
- Every response carries a `Content-Security-Policy` that only allows this server, so an outside link added by
  mistake fails in the browser at once instead of on stage.
- `tests/test_web.py` fails if a page, style or script names another host.

## Why this shape

- **No build step, no npm.** Plain ES modules and CSS run as they are. Nothing to install beyond Python packages,
  nothing to rebuild before the demo, and any teammate can edit a file and reload.
- **FastAPI.** A small, standard way to put the existing Python model behind three endpoints without touching it.
- **No GSAP or Three.js.** The three animated moments are SVG and CSS. A 3D scene would add weight and a second
  rendering system for a two-minute demo whose point is the numbers.
- **One page, three views.** The address after `#` picks the view, so `http://localhost:8000/#/check` opens
  straight onto the tool for the demo and the back button works.

## Data reloads

`server.world()` keys its cache on the modification times of the price and settings files. Dropping in
`data/price_list.csv` or `config/params_calibrated.json` takes effect on the next request; the banner goes away on the
next page load. Text in `ui/text.py` is read at start, so text edits need a restart.

## The Streamlit fallback

`app.py` still runs (`make demo-streamlit`) and its tests still pass. Until it is removed, two pieces of logic exist
in both screens: turning screen inputs into a `Device` and building the price register. Remove `app.py`,
`ui/style.css` and the Streamlit-only functions in `ui/render.py` together once the team signs off.
