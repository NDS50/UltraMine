# Testing

## Automated

```powershell
.venv\Scripts\python.exe -m pytest -q
```

64 tests, all passing on 13 Dec 2026 (Python 3.14 locally; CI runs Python 3.11 on every push).

| File | Tests | What it covers |
|---|---|---|
| `tests/test_model.py` | 42 | The model (unchanged by this work) |
| `tests/test_app.py` | 5 | The Streamlit fallback still runs |
| `tests/test_web.py` | 17 | The web app, below |

`tests/test_web.py` checks the brief's rules on the web app:

- Every `{{key}}` on both pages is filled from `ui/text.py`.
- The placeholder banner shows, and disappears once a real `data/price_list.csv` exists.
- No page, style or script names another host, and the page is served with a self-only security policy.
- No "AI", "smart" or "intelligent", and no name other than UrbanMine, anywhere on screen or in the screen text.
- Every rupee value equals `recommend()` for the same phone, formatted the same way as the slip.
- Money is Indian rupees with no decimals.
- The Redmi flips between channels at a 50% discount, and shows too close to call at 45%.
- A confirmed board fault makes repair "Not possible for this phone". A phone with no faults says "Nothing to repair".
- The channel changes the repair value.
- Price notes stay out of the why list.
- Out-of-range input is refused with the fields named.
- Both slip formats download with the placeholder warning and the user's own discounts.
- The register has a row for every price, each with a status.
- Fonts and scripts are served locally.

## Manual checks run on 13 Dec 2026

In the in-app browser at 1366×768, 768×1024 and 375×812:

| Check (guide §7 and master prompt Part 12) | Result |
|---|---|
| Rupee values match `recommend()` | Checked for the four saved phones and the Redmi at 25, 45 and 50% |
| A low-confidence case shows "too close to call" | Redmi at 45%: stamp, "Leaning to Repair and resell", "Wins in 50 of 100 runs" |
| A dead board shows repair as not possible | Galaxy A06 with board set to Faulty |
| Changing the channel changes the repair value | iPhone 13: local ₹14,289, brand service centre −₹4,004, repair chain ₹14,900 |
| Placeholder banner | On every view; its removal is covered by a test |
| No names or "AI" wording, including the tab title | Tab titles: "UrbanMine", "Check a phone · UrbanMine", "Where the prices come from · UrbanMine" |
| Works offline | Every request on every view went to localhost:8000. **Not yet run with Wi-Fi physically off** |
| Answer above the fold at 1366×768 | Channel choice at y 464–564, placard at y 353–720 (761 when too close) |
| No horizontal page scroll | None at 375, 768 or 1366 px |
| Keyboard | Tab order: skip link, navigation, saved phones, channel. Arrow keys switch channel; focus ring visible |
| Console and network | No console errors, no failed requests |
| ₹ in every font | Present in Bebas Neue, Inter and IBM Plex Mono |
| Slips | Both downloads produced: text, and HTML with the font embedded |
| Readable from five metres on a projector | **Not yet tested** |
| Reduced motion | Checked with reduced motion switched on: the motion layer stays off, nothing is hidden or moved, every section renders |
| Motion layer (14 Dec) | Checked with motion allowed at 375, 768, 1024 and 1366 px: hero entrance and tilt, condensing masthead, arrivals, exploded phone, card tilt, button pull, glide to "How the numbers are made". Saved phones, channel buttons, prices search and filters still work. No console errors; crossing a breakpoint rebuilds the layer once |
| Smoothness on a real phone | **Not yet measured.** The test browser was a hidden pane, so frame timing there meant nothing |
| Screen recording on a USB stick | **Not yet made** |

## Before the demo

1. On the demo laptop:

   ```powershell
   .venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

2. Turn Wi-Fi off, run `.venv\Scripts\python.exe server.py`, open http://localhost:8000/#/check, and go through
   journey 1 in [USER_JOURNEYS.md](USER_JOURNEYS.md).
3. Check it on the projector from the back of the room.
4. Record the run and save it to a USB stick.
5. Check that `.venv\Scripts\streamlit.exe run app.py` still starts, as the fallback.
