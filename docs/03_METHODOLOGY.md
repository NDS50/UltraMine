# Methodology

## Inputs

For each phone: launch price (sets the price tier), price of the same model working and used, age, weight, and the checks (powers on, screen state, battery health, charging port, camera, speaker and mic, back panel, water damage, board fault). From the price list, per part: new part cost, used part resale price, and labour, for the phone's tier or, where available, its exact model. The repair channel (who would do the repair) chooses which prices apply. Global settings live in `config/params.json`.

Tiers by launch price: budget < INR 15,000; mid INR 15,000–30,000; premium > INR 30,000.

## The four routes

Let W be the working used price, H the handling cost, and w the weight in kg.

| Route | Net value |
|---|---|
| Recycle | R = w × recycler rate − H |
| Repair and resell | p × (W × repaired value factor) + (1 − p) × max(R, 0) − Σ(part cost + labour) − H, offered only if there is a fault and the board is not confirmed dead |
| Sell as-is | max( W × Π(1 − discount for each defect) − H, R ) |
| Parts recovery | Σ(used part price × yield) − dismantling labour − H, over parts that still work |

p is the chance the repair succeeds: the product of per-part success rates, lowered when the phone does not power on for an unknown reason or has water damage. Part yield is lower for untested parts (phone does not power on) and for water-damaged phones. A failed repair falls back to the recycling value, which is conservative.

## Repair channel

The same repair costs very different amounts depending on who does it. In prices collected on 8 Dec 2026 (`data/reference/third_party_compare_2026-12-08.csv`), a third-party chain charged 63–84 % more than the Xiaomi service centre for Redmi screens and batteries, about the same as Samsung for a Galaxy A15 5G screen, and 60–68 % less than Apple for iPhone 13–15 screens and batteries. A single repair price per part would therefore be wrong for whole brands.

Each device has a `repair_channel`: `local` (a local repair shop, the default), `service_centre` (the brand's own centre) or `third_party` (a repair chain). The channel affects only the repair route's part and labour cost. Used-part prices for the parts route always come from local shops, because that is where harvested parts are sold.

## Which price is used

For every part the tool tries, in order:

1. the chosen channel's price for this exact model;
2. the chosen channel's price for the tier;
3. a local shop's price for this exact model;
4. a local shop's price for the tier.

A row with a blank in a field the route needs (part and labour for a repair, used price for parts) is skipped. When a fallback is used, the recommendation carries a plain note, for example "no brand service centre price for screen; local shop price used instead". If even the local tier price is blank, the tool stops and asks for it rather than guessing.

## Price freshness

Every price row has a quote date. The tool adds a note when a needed price has no date or is older than `stale_after_days` (180 by default). Notes never change the numbers; they tell the user how far to trust them. Refreshing prices means editing the price list, not the code.

## Uncertainty

Each price, rate and probability is uncertain. The model draws 2,000 scenarios (fixed seed 7):

- every price and cost is multiplied by a uniform factor in [1 − 0.20, 1 + 0.20];
- repair success probabilities move by up to ±0.10;
- as-is discounts move by up to ±20 % of their value.

For each route it reports P10, P50 and P90 (low, typical, high) and the share of scenarios in which that route is best. The recommended route has the highest P50. If it is best in fewer than 60 % of scenarios, the output says *low confidence: ask a technician*. This keeps the tool honest about close calls instead of hiding them.

## Explanation

Every recommendation comes with plain reasons: which faults need repair and what they cost, which defects reduced the as-is price, which parts are recoverable, and the weight-based recycling value (`urbanmine/model.py`, `explain`).

## Calibration

Three global settings are tuned by grid search on the **dev** devices only, minimising the mean absolute error of the point estimates against technician values:

- repaired value factor (0.60–1.00),
- parts yield (0.40–1.00),
- a common scale on the as-is discounts (0.6–1.4).

Test devices are never used for tuning (`scripts/calibrate.py`).

When shop answers on faulty-versus-working offers are available (`data/asis_survey.csv`, see `docs/04_DATA_PROTOCOL.md`), the as-is discounts are measured directly: the median of 1 − faulty offer / working offer per fault, used only when at least three answers exist. The common as-is scale is then fixed at 1.0 instead of fitted (`--asis-survey`, `urbanmine/asis_survey.py`).

Why this matters: in the worked example (Redmi Note 13 5G, cracked glass, working used price INR 12,800), selling as-is wins with 100 % confidence at the placeholder discount of 25 %, but at 50 % the best route depends on the channel, and at the service centre the tool reports low confidence (57 %). The discount is the input the answer depends on most, so it is measured rather than assumed.

## Baselines

| ID | Method | Routes it can choose |
|---|---|---|
| B1 | Fifty-percent rule: repair if parts + labour ≤ 0.5 × W, otherwise sell as-is; recycle if dead with a board fault | repair, as-is, recycle |
| B2 | Questionnaire price: launch price depreciated by age, minus fixed deductions per defect | as-is only |
| B3 | Ridge regression per route on 16 device features, trained on dev devices; highest predicted value wins | all four |

B3 matters scientifically: if a plain regression trained on the same 20 devices did as well, the cost structure would add nothing. With so few devices we expect the structured model to generalise better (H3), but the comparison decides that.

## Metrics

- Route agreement with the technician and Cohen's kappa (agreement beyond chance), with a confusion matrix.
- Mean absolute error in INR for each route's value.
- Decision time per phone, with and without the tool (human study, docs/04).
- Inter-technician agreement on phones assessed twice: the realistic ceiling for any model.
- Sensitivity: how many decisions flip when each input moves by ±20 %.

Statistical tests and intervals are fixed in docs/05_ANALYSIS_PLAN.md.

## Why not deep learning or photo grading

With 20–30 devices, a deep model cannot be trained or validated honestly. A transparent model with explicit costs can be checked line by line by a technician, which is what a repair counter needs. Photo grading is a separate problem with its own datasets (see docs/02) and is listed as future work.
