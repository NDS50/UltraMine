# Implementation status

As of 13 Dec 2026, branch `web-app`. "Verified" means it was run in the browser or by a test (see [TESTING.md](TESTING.md)).

## Against the team brief (docs/FRONTEND_GUIDE.md §4)

| Item | Status | Notes |
|---|---|---|
| A. Phone details input | Done, verified | Brand and model separate, with suggestions from the price list; quick taps for faults |
| A. Repair channel choice, prominent | Done, verified | First step of the tool, above the fold at 1366×768 |
| A. The answer, with too close to call | Done, verified | Placard; the too-close stamp is first on it, full width |
| A. All four routes on one scale | Done, verified | Range instrument with ticks and a ₹0 line; not-possible routes say why |
| A. Why, with price notes apart | Done, verified | |
| A. Placeholder banner | Done, verified | Disappears when `data/price_list.csv` exists (tested) |
| B. Channel comparison | Done, verified | Always shown, one tap to switch channel |
| B. Demo cases | Done, verified | Four saved phones from `data/demo_cases.csv` |
| B. Price list view | Done, verified | Search, status and channel filters |
| B. Authorised recyclers | Partial | The panel works; `data/recyclers.csv` doesn't exist yet, so it shows how to add one |
| B. Printable result | Done, verified | HTML slip with the font embedded, plain text, and the browser's print view |
| C. Marathi and Hindi | Prepared, not started | All text is in `ui/text.py`; a Devanagari font is wired in. No translation and no switch yet |
| C. Results page | Not started | Needs real results in `results/`; must never show synthetic ones |
| C. Batch mode | Not started | Logic exists in `scripts/batch.py` |
| C. Price freshness at a glance | Done, verified | The line at the top of the register |
| C. "Add a quote" form | Not started | |

## Against the master prompt

| Item | Status | Notes |
|---|---|---|
| Repository audit (Phase 1) | Done | [../REDESIGN_AUDIT.md](../REDESIGN_AUDIT.md) |
| Visual identity, tokens, type | Done | [DESIGN_SYSTEM.md](DESIGN_SYSTEM.md) |
| Landing page | Done | Home view: hero, four routes, how it works, main finding, honesty, saved phones |
| Device analysis experience | Done | The tool, with a condition drawing of the phone as entered |
| Reports and insights | Done, within what exists | Answer, instrument, comparison, why, sources, slip |
| Mobile experience | Done, verified at 375 px | Single column, pinned readout, 44 px targets |
| Three signature moments | Done | Specimen drawing, exploded phone, the answer settling (see DESIGN_SYSTEM.md, Motion) |
| Component playground | Done | `/design-system`, drawn with live model answers |
| The seven project documents | Done | This folder |
| Dashboard, impact analytics, sign-in | Not built, on purpose | No user data, impact data or accounts exist; building them would invent data |
| Device photography | Not built, on purpose | No image assets; hand-drawn SVG instead, as agreed |
| GSAP, Three.js | Not used | CSS and SVG carry the three moments (see ARCHITECTURE.md) |

## Known issues and limits

1. **The demo story needs the assumption slider.** At the placeholder 25% cracked-glass discount, all four saved
   phones recommend "Sell as-is" at every channel. The flip and "too close" appear at 45 to 50%. The Redmi card
   says so.
2. **Galaxy A06 (won't power on) recommends Sell as-is**, not parts or recycling as the guide expected. That is the
   model's result on placeholder prices; the model belongs to Member A.
3. **Not tested on a real projector, with Wi-Fi switched off, or with reduced motion switched on.** Every request was
   checked to stay on localhost, and the policy header blocks other hosts. Reduced motion is in the CSS but wasn't
   emulated.
4. **No screen recording of the demo yet** (guide §7).
5. **The slides and poster use navy, amber and red**; the new screen is forest and ivory. Align them, or accept the
   difference, before the round.
6. **Two copies of some logic** while the Streamlit fallback exists (see ARCHITECTURE.md).
7. **Teammates' laptops need `pip install -r requirements.txt` once more**, with internet, for FastAPI and uvicorn.
