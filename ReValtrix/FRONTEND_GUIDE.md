# UrbanMine front end: brief

For whoever owns `app.py`. This is a brief, not a spec. It says what the screen has to get across and what can't change. How it looks and how it's built is your call.

Read `docs/explainer.html` first (open it in a browser). It's the quickest way to see what the tool does, and its worked example is the story the demo should tell.

---

## 1. What the front end is for

A shop owner or a phone owner has one damaged phone. They describe it, and the screen tells them:

- which of the four routes leaves the most money in their hand,
- roughly how much each route is worth, as a range and not a single number,
- how sure the tool is, and when it's too close to call,
- why, in plain words.

Judges will see this screen for about two minutes of a seven-minute talk. In those two minutes they should get three things without anyone explaining them:

1. The tool puts a rupee value on **all four routes**, not just one.
2. **Who does the repair changes the answer.** This is our main finding.
3. The tool **says when it's unsure** instead of faking confidence.

If a screen doesn't help with one of those three, it's secondary.

---

## 2. Fixed rules

These come from the competition, the team or the science. Don't work around them.

- **No numbers computed in the front end.** Every value comes from `recommend()` in `urbanmine/model.py`. The app, the evaluation and the report card must always agree. If the front end needs a number the model doesn't return, ask Member A to add it to the model.
- **Works offline.** No CDN fonts, no remote scripts, no API calls, no login. The venue Wi-Fi will fail. Test it with Wi-Fi off.
- **No names, college, mentor or logo** anywhere on screen. That's a competition rule for anything shown to judges. "UrbanMine" is the only name.
- **No "smart", "AI-powered", "intelligent" or similar wording.** The tool is a transparent cost model, and that's the selling point. Words like "estimate", "range" and "confidence" are fine.
- **Low confidence must never be hidden or softened.** When `rec.uncertain` is true, the "ask a technician" message is as visible as the recommendation itself.
- **Placeholder prices must be labelled** as placeholders while they're in use. Never let a placeholder result pass for a real one on stage.
- **Stay on Streamlit until 15 Dec.** A rewrite now risks the demo and earns no marks. A React or other front end can be considered for the zonal round in January, once the Streamlit version is solid. Any rewrite still calls the same Python model.
- **Don't touch `urbanmine/` or `scripts/`** without telling Member A. Those are the scientific part and they're under test.

---

## 3. What the model gives you

Treat this as the contract. Field names are exact; everything about how they're shown is up to you.

**Input:** a `Device`, built with `Device.from_row({...})`. Fields: brand, model, age in months, launch price, working used price, powers on, screen state (`ok`, `cracked_glass`, `display_dead`), battery health %, charging port, camera, speaker and mic, back panel, water damage, board fault (`yes`, `no`, `unknown`), weight in grams, and `repair_channel`.

**Repair channels:** `CHANNELS` and `CHANNEL_LABELS` in `urbanmine/schema.py`. Three options: local repair shop, brand service centre, third-party repair chain.

**Output:** `recommend(device, prices, params, channel=...)` returns:

| Field | Meaning |
|---|---|
| `best` | The winning route key: `repair`, `asis`, `parts` or `recycle` |
| `confidence` | Share of the 2,000 runs where the best route won (0 to 1) |
| `uncertain` | True when confidence is below 60%. Show "too close to call" |
| `estimates[route]` | For each route: `feasible`, `point`, `p10`, `p50`, `p90`, `p_best` |
| `explanation` | List of plain sentences for a "why" section |
| `warnings` | Price notes: fallbacks, missing dates, old quotes |
| `channel` | Which channel was actually used |

Route display names are in `ROUTE_LABELS`. A route with `feasible = False` (for example repair on a phone with a dead board) has blank values. Show that it isn't possible rather than showing ₹0.

`FRONTEND_NOTES.md` has a little more on channels and price notes.

---

## 4. What needs to be on screen

Grouped by priority. Items in A are needed for tomorrow (11 Dec) if at all possible, and for 15 Dec for certain.

### A. Must have

**Phone details input.** All the fields above. Today it's one long sidebar. Think about how a technician at a counter would actually enter a phone: the checks are quick yes/no taps, and most phones have zero or one fault. Brand and model should be separate fields, because model prices only match when the brand is known. Defaults should be a sensible working phone.

**Repair channel choice.** Make it prominent, not buried with the checks. It's the finding we lead with.

**The answer.** One clear recommended route with its likely value, and the confidence. This is the first thing anyone's eye should land on. When `uncertain` is true it should look different, and the message is "too close to call, ask a technician", along with which route it's leaning to.

**All four routes compared.** Each route's likely value (P50) and its range (P10 to P90), side by side, on the same scale. A table alone isn't enough: the range is the point, so it needs to be visible as a range. How you draw it is your choice (ranges as bars, a dot plot, anything that reads at a glance). Infeasible routes are shown as not possible. Recycling will usually be near zero or slightly negative; that's correct, so don't hide it.

**Why.** The `explanation` lines in plain language. Price notes from `warnings` shown separately and lighter, so they inform without alarming. Note: the warnings are also appended to `explanation` with a "Price note:" prefix, so filter them out of one list to avoid showing them twice.

**Placeholder banner** while placeholder prices are loaded.

### B. Should have (by 15 Dec)

**Channel comparison for the same phone.** Run `recommend()` once per channel and show the three results together. This turns our main finding into something judges can see in five seconds: same phone, same fault, different answer depending on who repairs it. Ideally one action from the main screen.

**Demo cases.** Three or four saved phones that load in one click, so nobody types live on stage. At least:
- Redmi Note 13 5G, cracked glass, working used price ₹12,800. Shows the channel flip and the "too close" case once the as-is discount is around 50%.
- A phone with no faults (sell as-is clearly wins).
- A phone that doesn't power on with an unknown board (parts or recycling).
- An iPhone 13 with cracked glass (the third-party chain is far cheaper than Apple, the opposite of Redmi).

Check each case against the real numbers before 15 Dec; the field data will change them.

**Price list view.** A read-only look at the prices in use: part, channel, model or tier, price, source and date, with old or undated quotes marked. Judges will ask where the numbers come from. This screen answers it.

**Authorised recyclers.** The app already shows the MPCB directory when a recyclers file exists. Keep it, and put it near the recycling route so it reads as "where to take it".

**Printable result.** A one-page summary for one phone that a shop could hand to a customer. `urbanmine/report.py` already produces the text (`card()`); the front end just needs a clean print or download.

### C. Nice to have (for the zonal round, 7–8 Jan)

- **Marathi and Hindi labels** with a language switch. Keep all screen text in one place from now on so translation is easy later. Ask a native speaker to check, as with the consent forms.
- **Results page** showing the validation after `make all`: agreement with technicians and its interval, the comparison with the three baselines, technician-to-technician agreement, and the sensitivity chart. The figures are written to `results/figures/`. This page should only ever show real results, never synthetic ones.
- **Batch mode** for a shop: upload a CSV of phones, get a table of recommendations (`scripts/batch.py` has the logic).
- **Price freshness at a glance:** how many prices are older than six months.
- **"Add a quote" form** that writes to a staging file for later approval, not straight into the price list.

---

## 5. Look and feel

No house style is fixed. Some things to aim for:

- **Readable on a projector from the back of a hall.** Large numbers, strong contrast, nothing important in light grey. Test it on a projector or a TV before the round.
- **Rupee formatting** in the Indian style (₹12,800, ₹1,20,000). No decimals on money.
- **Colour has meaning or isn't used.** If the recommended route gets a colour, the "too close" state needs a clearly different one. Don't rely on colour alone, so it still works in a black-and-white printout and for colour-blind viewers.
- **Consistent with the poster and slides.** Whoever does the poster and whoever does the app should agree on two or three colours and one or two fonts early. The explainer page uses a shop bill-book look (cream ruled paper, blue ink, red stamps, Rozha One, Mukta and Courier Prime). It's one possible direction, not a requirement.
- **Avoid the generic dashboard look:** gradient headers, glowing cards, emoji in headings, and stock icon sets. It should look like a tool someone built for repair counters in this city.
- **Fonts and images bundled locally**, for the offline rule.

Streamlit allows a custom theme (`.streamlit/config.toml`) and some CSS. Use as much as you need, as long as it stays stable.

---

## 6. Wording on screen

Plain and short. Write for a shop owner, not for a statistician.

| Instead of | Prefer |
|---|---|
| P10 / P50 / P90 | low / likely / high |
| Monte Carlo confidence 0.57 | wins in 57 of 100 runs |
| Uncertain | Too close to call. Ask a technician |
| Infeasible | Not possible for this phone |
| Net value | What you'd get in hand |

The statistical terms can stay in a small tooltip or a footnote for judges who ask.

---

## 7. Checking your work

Before saying a screen is done:

- [ ] Every rupee value on screen matches `recommend()` for the same inputs (spot-check three phones against `python -c` or the report card).
- [ ] Works with Wi-Fi off, on a fresh launch.
- [ ] A low-confidence case clearly shows "too close to call".
- [ ] A phone with a dead board shows repair as not possible.
- [ ] Changing the repair channel visibly changes the repair value.
- [ ] Placeholder banner appears with the placeholder price file, and disappears with the real one.
- [ ] No names, college, logos, or "AI" wording anywhere, including the browser tab title and page footer.
- [ ] `python -m pytest -q` still passes (the app must not break the tests).
- [ ] Readable from five metres on a projector.
- [ ] A screen recording of the demo saved on a USB stick, in case the laptop fails.

Open a pull request for your changes like the others, using the team template, and attach two or three screenshots.

---

## 8. Dates

| When | Front end needs |
|---|---|
| Fri 11 Dec | Section A working with the placeholder or pilot prices. Demo cases if possible |
| Tue 15 Dec | All of A and B, checked against the final prices, plus the recording |
| 7–8 Jan | Whatever from C the team agrees on after the 15th |

If time runs short, cut B and C, never A. A plain screen that is correct and fast beats a beautiful one that breaks on stage.

---

Questions about the model or a number that looks wrong go to Member A. Questions about wording, field data or the poster go to Member C.
