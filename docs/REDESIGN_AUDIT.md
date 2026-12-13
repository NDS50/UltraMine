# UrbanMine redesign: Phase 1 audit

13 Dec 2026. A report only: no code, config, data or dependency was changed to write it.

Inspected: branch `design-skills-polish` (`dcb2200`), compared with `origin/main` (`0ffccfd`). Sources: every file under `app.py`, `ui/`, `.streamlit/`, `static/`, `tests/`, `data/demo_cases.csv`, `config/params.json`, the model contract in `urbanmine/model.py` and `urbanmine/schema.py`, `docs/FRONTEND_GUIDE.md`, `README.md`, `PROJECT-EXPLAINED.md`, and one slide image from `PPT_Presentation/` (read only).

How to read the labels:

- **Verified** means I read it in the repo or ran it during this audit.
- **Assumed** means it's an inference I didn't check.
- **Recommended** means it's my proposal and needs your approval.

---

## 0. Summary

1. **What it is (verified).** UrbanMine is a one-screen Streamlit decision tool for one used or damaged phone. It's offline and runs in a single process. There's no backend, API, login or database.
2. **What's built (verified).** Everything in sections A and B of the frontend guide is built and works. All 47 tests pass. The live app makes no network requests outside `localhost`.
3. **What the master prompt asks for.** It asks for a landing page, a dashboard, sign-in, impact analytics and device photography. None of these has any data or capability behind it, so building them would break the "never invent data" rule. The new identity can still be applied to the screens that do exist.
4. **The real risks are in the identity, not the code:**
   - The slides already use navy, amber and red. The guide asks the app to match them.
   - Bebas Neue, Inter and IBM Plex Mono have no Devanagari script, but Marathi and Hindi are planned.
   - Three of the seven proposed colours fail contrast when used as text.
5. **Demo-story finding (verified).** With the default settings, all four saved phones say **Sell as-is** at all three repair channels. The channel flip and "Too close to call" only appear after someone changes the cracked-glass discount under *Assumption*.

---

## 1. Conflicts between the master prompt and the team guide

Per your instructions, I haven't resolved these myself. Each row gives my recommendation.

| Topic | Master prompt | Guide or verified fact | Recommendation |
|---|---|---|---|
| Product name | "UltraMine" | Guide §2: *"UrbanMine" is the only name.* The screen, browser tab title, Python package, slip and slides all say UrbanMine. "UltraMine" appears only in the repo URL and in `HOW-TO-RUN-PC.md` clone paths. | Keep **UrbanMine** on screen. UltraMine stays as the repo name only. |
| Landing page, dashboard, sign-in, impact analytics | Build them | No backend, user data, history or impact data exists. Guide §2: no login. Hard rule 10: never invent data. | Don't build any of them for 15 Dec. A landing page is a candidate for the January round, but only with real content (what the tool does, the worked example, how the prices are sourced). |
| GSAP / Three.js | Use where justified | Streamlit drops `<script>` from `st.markdown`. JavaScript runs only inside `components.html` iframes (see §5.4). The app must work offline. | Use CSS and inline SVG only. |
| Device photography | Use carefully composed photos | There are no image assets in the repo, and you asked to be consulted before any image is used. | Use hand-drawn inline SVG only (see §5). |
| Palette | Forest green, ivory, pink, amber, lavender | Guide §5: *"Colour has meaning or isn't used."* The slides use navy, amber and red (verified on `Project_Workflow.png`). | Give each colour one job (§5.2), and align the slides if the identity changes. |
| Fonts | Bebas Neue, Inter, IBM Plex Mono | Guide §4C: Marathi and Hindi are planned. The current fonts ship Devanagari subsets. | Add a Devanagari partner font through `unicode-range` (§4, item 3). |
| Wording | "Intelligent digital platform" | Guide §2: no "smart", "AI-powered" or "intelligent" wording. | Never use these words on screen. |
| "Measurable impact", "sustainability" | Communicate impact | There's no impact data. The real sustainability content is the authorised-recycling route, the E-Waste (Management) Rules 2022, and the recycler directory. | Use only those. No counters and no "kg saved" figures. |
| Docs (7 new files, Part 14) | Create all seven | `PROJECT-EXPLAINED.md`, `HOW-TO-RUN-PC.md`, `README.md` and `docs/FRONTEND_GUIDE.md` already cover the context, architecture and how to run it. | Once the design is approved, create only `DESIGN_SYSTEM.md` and `DECISIONS.md`. Add testing notes to `HOW-TO-RUN-PC.md` rather than writing a new file. |

---

## 2. What UrbanMine does today (verified)

A shop owner or phone owner describes **one** used or damaged phone and picks **who would do the repair**: a local shop, the brand service centre or a third-party chain. The screen then shows the following.

- **The best route** out of four: repair and resell, sell as-is, parts recovery or authorised recycling.
- **The money it would leave in hand**, given as a *likely* value plus a low-to-high range. These are P50, P10 and P90 over 2,000 simulated price scenarios with seed 7.
- **How sure the tool is**, written as "wins in N of 100 runs". Below 60 it shows **"Too close to call. Ask a technician."**, along with the route it leans towards.
- **Why**, in plain sentences, with price notes shown separately and in lighter type.

Every number comes from `recommend(device, prices, params, channel=...)` in `urbanmine/model.py`. The front end computes nothing. It returns:

- `best`, `confidence`, `uncertain` and `channel`;
- `estimates[route]`, with `feasible`, `point`, `p10`, `p50`, `p90` and `p_best`;
- `explanation` and `warnings`.

**Main finding the screen has to carry (guide §1):** who does the repair changes the answer.

---

## 3. Technical inventory

### 3.1 Architecture (verified)

```
browser ⇄ Streamlit server (localhost:8501, one process)
            app.py reruns top to bottom on every widget change
              ├─ inputs → Device.from_row()
              ├─ recommend()                       (urbanmine/, in-process, no API)
              ├─ ui/render.py → HTML strings → st.markdown(unsafe_allow_html=True)
              └─ ui/style.css → one <style> block; fonts from static/ via enableStaticServing
data: CSV + JSON read at start-up (no database)
```

- **Prices.** If `data/price_list.csv` exists (it's gitignored and holds the field data), only that file is used. Otherwise the app uses `price_list_placeholder.csv` plus `price_list_reference.csv`, and the `placeholder` flag turns on the banner.
- **Settings.** If `config/params_calibrated.json` exists (gitignored), it's used. Otherwise `config/params.json` is used.
- **No API, environment variables, routing, sign-in or database.** No HTTP endpoints exist.
- **Environment.** Locally: Python 3.14.4 and Streamlit **1.68.0**. `requirements.txt` says only `streamlit>=1.42`. CI runs Python 3.11 with whatever Streamlit is newest.
- **Tests.**
  - There are 42 model tests (`tests/test_model.py`) and 5 screen tests using Streamlit AppTest (`tests/test_app.py`).
  - I ran them: **47 passed in 6.2 s**.
  - CI also runs `make synthetic-check`.
- **Live check at 1366×768.**
  - The verdict, likely value, range, confidence and channel are all visible without scrolling.
  - Every resource loads from `localhost:8501`.
  - There are no console errors, and the tab title is "UrbanMine".
- **Live check at 375 px.** There's no horizontal page scroll.

### 3.2 Feature status against the guide

| Guide item | Status | Where |
|---|---|---|
| A: Phone details input | Done | `app.py` 125–147 |
| A: Repair channel choice, made prominent | Done (three equal blocks) | `app.py` 120–123, `style.css` 101–104 |
| A: The answer, with an "ok" state and a "too close" state | Done | `render.verdict()` |
| A: All four routes on one shared scale | Done (range bars with the likely value marked and a ₹0 line) | `render.ranges()` |
| A: Why, with price notes kept separate | Done | `render.split_notes()`, `render.why()` |
| A: Placeholder banner | Done | `app.py` 97–99 |
| B: Channel comparison | Done, behind a toggle | `app.py` 217–224, `render.copies()` |
| B: Demo cases | Done (4 phones) | `data/demo_cases.csv` |
| B: Price list view | Done, with a freshness line and an "old or undated" filter | `app.py` 226–264 |
| B: Authorised recyclers | **Partial.** The code works, but `data/recyclers.csv` doesn't exist, so the panel always says "No recycler list yet". | `app.py` 193–202 |
| B: Printable result | Done (an HTML slip with the font embedded, plus a text version) | `render.slip()`, `render.printable()` |
| Not in the guide: as-is discount *Assumption* sliders | Done (added in PR #4) | `app.py` 161–176 |
| C: Marathi and Hindi | Text is centralised in `ui/text.py`, but it's English only and there's no language switch | |
| C: Results page | Not started. It must wait for real results: `results/` is gitignored and nothing exists yet. | |
| C: Batch mode screen | Not started. The logic exists in `scripts/batch.py`. | |
| C: Price freshness at a glance | Done (one line on the prices tab) | |
| C: "Add a quote" form | Not started | |

### 3.3 What can be reused as-is in a redesign

- `ui/text.py`, `render.inr()`, the overall structure of `render.py`, and the `app.py` layout, `keep_choice` and `load_case`.
- The offline font pipeline: `static/fonts`, `enableStaticServing`, and `@font-face` rules pointing at `app/static/...`.
- **The class names.** `tests/test_app.py` asserts that `"um-verdict close"` appears on the page. A reskin should keep the class names and change only the styles.

### 3.4 What a new identity would have to replace

- `ui/style.css` (249 lines) is the whole theme. 53 of its lines target Streamlit's own markup, such as `data-testid`, `.st-key-*`, `data-baseweb` and `.stButton`. That's the fragile part.
- `.streamlit/config.toml` theme colours.
- `render.printable()` hard-codes Courier Prime and `#111`.
- The metaphors specific to the bill-book look: the "Best route" seal, the rubber stamp, ruled paper and carbon copies.

---

## 4. Gaps and risks

1. **The demo story at default settings (verified by running `recommend()` with placeholder plus reference prices).**

   | Saved phone | Cracked-glass discount 25% (default) | 45% | 50% |
   |---|---|---|---|
   | Redmi Note 13 5G | Sell as-is at all 3 channels | Local and service centre: **too close**, leaning repair (50 of 100). Chain: as-is. | Local and service centre: **repair** (71). Chain: as-is. |
   | iPhone 13 | Sell as-is at all 3 | As-is at all 3 | Local: as-is, too close. Chain: **repair**, too close. |
   | Galaxy A16 5G | Sell as-is | | |
   | Galaxy A06 | Sell as-is (94 of 100). The guide expected parts or recycling. | | |

   More detail:
   - For the Redmi, the service-centre repair value equals the local one (₹6,974) because no service-centre price is on file. The app says so in a price note.
   - For the iPhone at 25%, the channel difference shows only in the repair line of the channel comparison: service centre −₹4,004, chain ₹14,900, local ₹14,289.
   - Recycling never wins for any saved phone, so the recyclers panel never opens by itself.
   - **Design consequence:** the *Assumption* expander and the comparison toggle are the demo path, not secondary controls. A redesign has to keep them visible.
   - **Not a front-end issue:** the Galaxy A06 result is the model's output on placeholder data, and the model belongs to Member A. The demo script shouldn't promise that the A06 lands on recycling.
2. **Consistency with the slides and poster.** `Project_Workflow.png` uses navy, amber and red with a bold serif headline, which matches the current look. If the app switches to forest and ivory, the slides should follow, or the guide's §5 point is broken. Separately, that slide's footer reads "B.Tech CSE Project Presentation". Worth checking against the no-college rule with whoever owns the slides. I didn't touch that file.
3. **Devanagari (assumed from the fonts' published character sets; verify when downloading).** Bebas Neue, Inter and IBM Plex Mono have no Devanagari. Today, Mukta and Rozha load Devanagari subsets through `unicode-range`.
   - **Recommended:** keep Mukta, or add IBM Plex Sans Devanagari, as a `unicode-range` partner so that Marathi and Hindi still work in January.
4. **The ₹ sign (to verify).** Check that every new font contains U+20B9. If one doesn't, the big rupee figure will render in two different fonts.
5. **Contrast of the proposed palette (computed, WCAG ratio).**

   | Pair | Ratio | Usable for |
   |---|---|---|
   | Ink `#20231F` on ivory `#F3EBDD` | 13.4 | All text |
   | Forest `#183D32` on ivory | 10.1 | All text, and as a fill |
   | Ivory on forest | 10.1 | Text on buttons and the selected state |
   | Ink on pink `#DFA6A8` | 7.7 | Text on a pink fill |
   | Ink on lavender `#B7A8C8` | 7.2 | Text on a lavender fill |
   | Ink on amber `#D69A43` | 6.5 | Text on an amber fill |
   | **Amber on ivory** | **2.1** | Borders and fills only, **never text** |
   | **Pink on ivory** | **1.8** | Fills only |
   | **Lavender on ivory** | **1.9** | Fills only |

6. **Streamlit version drift.** The CSS relies on Streamlit's internal markup, and `requirements.txt` doesn't pin a version, so CI and a fresh install can get a newer Streamlit than the 1.68.0 the CSS was tested on.
   - **Recommended:** pin `streamlit==1.68.0` before the demo. That changes `requirements.txt` only, not `urbanmine/`.
7. **A broken link in the guide.** `docs/FRONTEND_GUIDE.md` §3 points to `FRONTEND_NOTES.md`, which isn't in the repo.
8. **Corrections to the context notes.**
   - PR #3 (`fix-printable-slip`) was also merged into `main`.
   - The message of commit `a34f9ec` mentions a "ReValtrix frontend guide". That's a third name, but it exists only in git history and appears in no file or screen.
9. **`docs/explainer.html` footer.** It shows the competition name and the repo URL, which includes the org name. The app never shows the explainer, so this matters only if the explainer is projected.
10. **Bebas Neue is capitals only, in one weight.** Use it for headings, route names and figures. Body sentences, the "why" lines and labels stay in Inter.

---

## 5. Applying the Scientific Museum × Technology Laboratory identity to the real screen

The core idea: **the phone is a specimen, and the screen is its exhibit label and measurement record.** Every museum or lab device below maps to something the app already does. Nothing is added for decoration alone.

### 5.1 Component mapping

| Real element | Treatment |
|---|---|
| Masthead | An exhibit title: "UrbanMine" in the display font, with the existing tagline. Next to it, a hand-drawn **inline SVG phone** with 3–4 annotation leader lines (screen, battery, board, port), drawn as a specimen plate. *Moment 1: Discovery.* |
| Saved phones | A specimen drawer: catalogue cards carrying the real `case_id` as an accession label in Plex Mono. |
| Who will do the repair? | Three large selector plates. The selected plate is filled forest **and** gets a tick, so it doesn't rely on colour alone. |
| The phone and its faults | An intake form, with labels in Inter and values in Plex Mono. The SVG phone **highlights the parts the user marked as faulty**. It's driven only by the inputs and shows no numbers. *Moment 2: Investigation.* |
| The answer | A museum placard: the route in the display font and the likely value very large, with the range and "wins in N of 100 runs" in Plex Mono. **Recommended:** a forest double rule. **Too close to call:** an amber hatched placard with the message in the same type size as the route name. It differs by pattern, border and text, so it still reads in a black-and-white printout. |
| All four routes | A measuring instrument: one shared scale with tick marks and a ₹0 datum line. Each bar reads as a calibrated measurement, with the likely value as a needle. |
| Channel comparison | Three comparison plates: "same specimen, three conditions". *Moment 3: Transformation*, because the flip becomes visible here. |
| Authorised recyclers | A "Where to take it" label citing the E-Waste (Management) Rules 2022, placed next to the recycling route. |
| Why and price notes | Numbered field notes. Price notes appear as lighter marginal notes. |
| "Where the prices come from" tab | A provenance register: source and date columns given emphasis, and old or undated quotes marked as such. |
| Placeholder banner | A full-width hatched archive label reading "UNVERIFIED: placeholder prices". It can't be dismissed. |
| Printable slip | A specimen tag in black and white, with Plex Mono embedded. |

### 5.2 Colour roles (recommended)

| Colour | Its one job |
|---|---|
| Ivory | The page background |
| Paper white | Placards and cards |
| Ink | All text |
| Forest | Recommended route, primary controls and the selected state |
| Amber | "Too close to call" and caution (as a fill or border only) |
| Dusty pink | The placeholder or unverified label |
| Lavender | The range bars of routes that aren't recommended (secondary information) |

### 5.3 Typography (recommended)

- **Bebas Neue:** masthead, section headings and the route name on the placard.
- **The big rupee value:** try both Bebas Neue and Inter with tabular figures on the projector before choosing. Condensed numerals lose legibility at a distance.
- **Inter:** body text and labels, at no less than 18 px.
- **IBM Plex Mono:** numbers in the ranges, IDs, run counts and dates.
- **A Devanagari partner** loaded through `unicode-range` (see §4, item 3).
- **Packaging:** all files as local woff2 with their OFL licence files in `static/fonts/`.

### 5.4 Motion (CSS only)

- **Moment 1:** the specimen drawing's leader lines draw once on first load, in about 600 ms, using `stroke-dashoffset`.
- **Moment 2:** a part highlights when the user ticks that fault, in about 150 ms.
- **Moment 3:** the verdict placard settles in and the range bars grow from the ₹0 line. This happens only when the answer changes, because Streamlit replaces an HTML block only when its content changes, and that's exactly the right moment.
- **No scroll-driven or parallax motion.** Judges watch a single screen for two minutes.
- **`prefers-reduced-motion`** turns all of the above off. The current CSS already does this.

**Why not GSAP or Three.js now.** In Streamlit, JavaScript can run only inside `components.html` iframes. An iframe can't reach the page around it, needs a fixed height, and reloads on every rerun, meaning every tap. Both libraries would also have to be bundled locally to work offline. CSS keyframes and SVG cover all three moments. Revisit both in January if the team moves to a separate frontend.

---

## 6. Recommended roadmap

**Before any of it:** open a pull request to merge `design-skills-polish` into `main`. It holds the layout fixes every later version needs:
- the answer above the fold at 1366×768;
- the channel buttons on one row;
- the demo cards stacking when space is narrow.

### Option A (recommended): freeze for 15 Dec, redesign for the 7–8 Jan zonal round

| When | Work |
|---|---|
| 13–15 Dec | Merge `design-skills-polish`, pin Streamlit, rehearse the demo path (the *Assumption* slider at 45–50%, then the comparison toggle), and record the demo. |
| 16–20 Dec | Phase 3: tokens, type scale and component sketches. Write `DESIGN_SYSTEM.md` and `DECISIONS.md`. Download the fonts and licences, and check the ₹ glyph and Devanagari coverage. |
| 21 Dec–2 Jan | Phases 4–6: build the reskin on its own branch, either in Streamlit or, if the team approves, in a separate frontend calling the same `recommend()`. The second option is an architecture change that needs your approval and Member A's. |
| 3–6 Jan | QA against the guide's §7 checklist and the earlier layout fixes. Align the slides and poster, and record the demo again. |

### Option B: reskin now, inside Streamlit, CSS only

| When | Work |
|---|---|
| 13 Dec (evening) | Tokens, local fonts and `config.toml`. |
| 14 Dec | Rewrite `style.css`, plus small markup changes in `render.py` with class names kept. Then QA: 1366×768, 375 px, projector, black-and-white print, Wi-Fi off, and `pytest`. |
| 14 Dec (night) | Go or no-go. If it's a no-go, the fallback is `design-skills-polish`, unchanged. |

**Cost of Option B:** the slides and poster stop matching unless their owner changes them too, and the demo recording has to be redone in the same two days the field prices are due.

---

## 7. Decision log

**Confirmed by you:**
- Stay on Streamlit until 15 Dec, and work offline only.
- No names, logos or "AI" wording on screen.
- Rupees in the Indian style with no decimals.
- "Too close to call" as visible as a confident answer.
- The placeholder banner always shows with placeholder prices, and no data is invented.
- Don't modify `urbanmine/` or `scripts/`, and don't override `docs/FRONTEND_GUIDE.md`.
- Never push to `main`, and never commit `.claude/`, `.venv/` or `PPT_Presentation/`.
- `gh` isn't installed, so you open pull requests yourself.
- Images: ask first. Inline SVG is acceptable.

**Open:**

| # | Decision | Recommendation |
|---|---|---|
| 1 | Which look ships on 15 Dec | Option A: freeze on the current polished look |
| 2 | Name on screen | UrbanMine (guide §2) |
| 3 | `design-skills-polish` | Merge it through a pull request |
| 4 | Pin Streamlit | `streamlit==1.68.0` |
| 5 | Slides and poster | Align them with whichever identity ships |
