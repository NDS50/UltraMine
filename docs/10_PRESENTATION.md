# Presentation, poster and demo

Format (Anveshan Guidelines 6 and 10): podium presentation with slides, 10 minutes = **7 minutes presenting + 3 minutes Q&A**; a poster at the zonal round; live demonstration allowed. One lead presenter; others may assist.

## Hard rules for every slide and the poster

- [ ] No student names, no institution name or logo, no supervisor or mentor names, no team name that identifies the college (Guideline 6a). Check slide masters, footers, file properties and photos too.
- [ ] Problem statement, objectives, methodology and summary of major findings are each clearly visible (Guideline 6b).
- [ ] Only real results. Placeholder prices and synthetic numbers never appear.
- [ ] Every number has its sample size; intervals shown next to point values.

## 7-minute slide plan

| # | Time | Slide | Content | Criterion it serves |
|---|---|---|---|---|
| 1 | 0:00–0:30 | Hook | Hold up a cracked phone: "Is this phone dead? It depends on which of four futures you choose." | Creativity, relevance |
| 2 | 0:30–1:15 | Problem statement | Four routes, local prices, no one prices them all; e-waste context (Global E-waste Monitor 2024) | Relevance, clarity |
| 3 | 1:15–1:45 | Objectives and research question | The question plus H1–H4 in one line each | Scientific thought, clarity |
| 4 | 1:45–2:45 | Method | Four-route equation table, uncertainty (P10/P50/P90, chance best), "ask a technician" rule | Scientific thought |
| 5 | 2:45–3:15 | Study design | 20–30 phones, technician ground truth recorded first, dev/test split, three baselines, analysis plan fixed in advance | Scientific thought |
| 6 | 3:15–4:30 | **Live demo** | Enter the cracked phone's checks; show four routes, ranges and reasons | Creativity, clarity |
| 7 | 4:30–5:30 | Major findings | Route agreement chart with CIs; valuation error chart; one honest sentence on what failed | Scientific thought |
| 8 | 5:30–6:00 | What matters most | Sensitivity chart: which local prices flip decisions | Scientific thought, scalability |
| 9 | 6:00–6:30 | Cost and commercial path | Near-zero cost; shop pilot; recycler referral; willingness-to-pay quotes from the field | Cost, commercialisation |
| 10 | 6:30–7:00 | Conclusion and limits | One-line answer to the question; feasibility-study limits; next steps; scalability line | Clarity, scalability |

Charts come from `make figures` (results/figures/). Use `route_agreement.png` and `valuation_error.png` on slide 7, `sensitivity.png` on slide 8, `confusion.png` as a backup slide.

## Demo script (60–75 seconds)

1. Start the app before the session: `streamlit run app.py`, with the real price list in `data/price_list.csv` and the calibrated settings in place. No placeholder warning should show.
2. "This phone powers on, but the glass is cracked and the battery is at 76 %." Enter: powers on yes, screen cracked_glass, battery 76, others ok.
3. Read the recommendation and the range aloud. Point at the "chance best" column.
4. Change one input, for example "board fault: unknown and does not power on", and show the result switch or the low-confidence flag.
5. "The technician we asked said ___ for this phone." (Only if this phone is in the data.)

## Offline backup

- Screenshots of every demo step in the slide deck (hidden slides).
- A screen recording of the demo on the laptop and on a USB drive.
- `results/` folder and figures copied to the USB drive.
- The app runs without internet; test it with Wi-Fi off the night before.

## Poster layout (zonal round)

Portrait, about A1 or as specified by the host. Same no-identification rule.

```
+---------------------------------------------------------+
|  TITLE: one device, four futures                          |
|  One-line answer to the research question                 |
+----------------------------+----------------------------+
| PROBLEM                    | METHOD                     |
| photo of a cracked phone   | four-route equation table  |
| 3 bullet points            | uncertainty in one picture |
+----------------------------+----------------------------+
| STUDY DESIGN               | FINDINGS                   |
| n phones, technicians,     | route agreement chart      |
| split, baselines           | valuation error chart      |
+----------------------------+----------------------------+
| WHAT MATTERS MOST          | COST, USE, NEXT STEPS      |
| sensitivity chart          | cost per decision, pilot   |
+---------------------------------------------------------+
| QR code to the demo video (no names in the video)          |
+---------------------------------------------------------+
```

## Rehearsal checklist

- [ ] Full run in under 6:45 three times in a row.
- [ ] Each member can run the demo and answer the top ten questions in docs/11.
- [ ] Lead presenter confirmed to the organiser in advance.
- [ ] Laptop charged, charger, HDMI adapter, USB backup, the cracked phone used in the demo.
