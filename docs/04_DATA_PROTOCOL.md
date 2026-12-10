# Data collection protocol

## Target

20–30 phones with complete records, each assessed by a local technician, plus a local price list. This is the minimum for a feasibility study; more is better if time allows.

## Sampling

Aim for a mix that exercises all four routes. If every phone is a "sell as-is" case, agreement looks high and means nothing (the synthetic test set shows exactly this problem).

| Group | Target count | Typical examples |
|---|---|---|
| Working or lightly worn | 5–8 | old phones from family and friends, worn battery |
| One cheap fault | 6–8 | cracked glass, dead charging port, worn battery |
| Expensive or multiple faults | 5–8 | dead display, several faults, older budget phone |
| Dead or water damaged | 4–6 | does not power on, water damage, board fault |

Spread across tiers: at least 5 budget, 5 mid and 3 premium phones if possible.

Where to find phones: the team's and families' old phones; classmates (with consent); repair-shop dead stock, with the shop's permission, recorded at the shop without removing the phone.

## Roles during collection

- **Recorder**: fills the sheet or runs `python -m urbanmine.checkup`, asks for consent, never records IMEI or names.
- **Technician**: gives the route and the four values **before** seeing any model output.
- **Timer**: runs the decision-time study (below) on a subset.

## Procedure for each phone

1. **Consent.** Read the consent text (docs/06_ETHICS_AND_SAFETY.md). If the owner says no, stop and record nothing.
2. **Device ID.** Use D001, D002, … Never the IMEI, number or owner's name.
3. **Model facts.** Brand, model, age in months, launch price (from the brand's launch announcement or a price-history site), and today's price for the same model working and used (median of three listings on a local marketplace; note them in `notes`).
4. **Checks.** Powers on; screen (ok / cracked_glass / display_dead); battery health % (phone settings or a diagnostic app; leave blank if it does not power on); charging port; camera; speaker and mic; back panel; water damage indicator; board fault (yes / no / unknown, the technician's call); weight in grams.
5. **Technician values.** Ask the technician, in this order and without showing the tool: which route they would choose, and what the owner would net (INR) by repair-and-resell, as-is sale, parts and recycling. A blank is fine for a route they would never consider.
6. **Technician code.** T1, T2, … per technician, never a name.
7. **Second opinion.** For at least 5 phones, ask a second technician for the same values. Add a row with the same device ID and their code. `scripts/inter_rater.py` uses these.

## Price list

For every tier and part (screen, battery, charging_port, back_panel, camera, speaker_mic, board): the new part cost, used part resale price and labour charge, with a shop code and date. Ask at least two shops and record the median. Fill `price_list` in the sheet or `data/price_list.csv`.

Where a shop quotes for a specific model, add a row with `brand` and `model` filled; it is used ahead of the tier price for that model. Mark each row's `channel`: `local` for a local shop, `service_centre` for a brand service centre. Published brand and chain prices are already in `data/reference/`; `python scripts/reference_to_price_list.py` turns them into rows to append. At the service centre, ask for the labour charge (Samsung and Xiaomi do not publish it) and whether Xiaomi's "LCD module" price is for the AMOLED screen.

## As-is discount survey

The answer for a damaged phone depends most on how much buyers knock off for each fault. At every shop, for one or two common models, ask:

1. "What would you pay for this phone, working, in good condition?"
2. "And with only this fault?" (cracked glass first; then dead display, worn battery, faulty charging port, faulty camera if time allows)

Record one row per shop, model and fault in `data/asis_survey.csv` (template `data/asis_survey_template.csv`; delete the example row). `scripts/calibrate.py --asis-survey data/asis_survey.csv` uses the median per fault when at least three answers exist.

## Scenario cards

Alongside real phones, every technician rates the same 20 written cases in `data/scenario_cards.csv`. Before printing, fill `working_used_price_inr` (and `weight_g` if known) for each card from the price survey, so that all technicians see the same numbers.

1. `python scripts/make_cards.py print` writes `results/cards/cards.html` (print one set per technician) and an empty `rating_sheet.csv`.
2. Each technician rates the cards alone, without seeing the tool's answer or another technician's sheet. Copy their answers into a copy of the rating sheet, one file per technician (`rating_T1.csv`, …).
3. `python scripts/make_cards.py merge --ratings results/cards/rating_T*.csv --out data/devices_cards.csv` turns the ratings into device rows with `case_type = scenario_card`. Append them to `data/devices.csv`, then run `assign_splits.py`.

Cards are reported separately from real phones (`docs/05_ANALYSIS_PLAN.md`, deviation 1).

## Recyclers

Copy `data/recyclers_template.csv` to `data/recyclers.csv`. List recyclers authorised by the Maharashtra Pollution Control Board (MPCB) near the city, with their authorisation reference, quoted rate per kg for phones, and the date you checked. Only rows with an authorisation reference are used.

## Decision-time study

On 8–10 phones, time one operator (a technician or a trained team member) deciding the route twice, in random order:

- **manual**: their usual way (calls, price checks, mental arithmetic);
- **urbanmine**: entering the checks in the app and reading the result.

The clock runs from picking up the phone to stating a route. Leave at least one other phone between the two decisions on the same phone. Record rows in `data/timing.csv` (template `data/timing_template.csv`) and run `python scripts/timing_summary.py data/timing.csv`.

## Optional market questions (for docs/08)

Ask each technician or shop owner, after the values:

1. How do you decide today between repairing, selling as-is and selling parts?
2. How often do you get it wrong (lose money on a repair or sell too cheap)?
3. Would a tool that prices all four routes in under a minute be useful? Why or why not?
4. Would you pay for it? Roughly how much per month?
5. Do you sell dead phones to anyone today? To whom, and at what rate per kg or per piece?

Write the answers in a separate notes file, not the device sheet.

## Splitting

After the first 20 phones, run `python scripts/assign_splits.py data/devices.csv` once. It assigns about one-third of the phones to **test**, stratified by tier and seeded. Never change a split after looking at any results. Later phones get a split when the script is run again; existing splits are kept.

## Data dictionary

### devices (one row per phone and technician)

| Column | Type | Meaning |
|---|---|---|
| device_id | text | D001, D002 … (second opinions repeat the ID) |
| record_date | date | YYYY-MM-DD |
| brand, model | text | As printed on the phone or box |
| age_months | number | Months since purchase (owner's estimate is fine) |
| launch_price_inr | number | Launch price; sets the tier |
| working_used_price_inr | number | Median price of the same model, working and used |
| powers_on | yes/no | Boots to the home screen |
| screen | ok / cracked_glass / display_dead | Glass cracked but display works = cracked_glass |
| battery_health_pct | number or blank | From settings or a diagnostic app |
| charging_port_ok, camera_ok, speaker_mic_ok | yes/no | Function checks |
| back_panel_damaged, water_damage | yes/no | Visual checks and the liquid indicator |
| board_fault | yes / no / unknown | The technician's judgement |
| weight_g | number | Grams; blank uses 180 g |
| tech_route | repair / asis / parts / recycle | The technician's choice |
| tech_value_{repair,asis,parts,recycle}_inr | number or blank | What the owner would net by each route |
| technician_code | text | T1, T2 … |
| split | dev / test | Set by `assign_splits.py` |
| consent_given | yes/no | Rows without "yes" are dropped on load |
| repair_channel | local / service_centre / third_party | Who would do the repair; blank means local |
| case_type | real_phone / scenario_card | Blank means real_phone |
| notes | text | No personal data |

### price_list (one row per tier and part, or per model and part)

| Column | Meaning |
|---|---|
| tier | budget / mid / premium |
| part | screen, battery, charging_port, back_panel, camera, speaker_mic, board |
| new_part_cost_inr | Cost of a replacement part |
| used_part_resale_inr | What a tested used part sells for |
| labour_inr | Fitting charge |
| source_shop | Shop code, e.g. S1 |
| quote_date | YYYY-MM-DD; prices older than 180 days are flagged |
| channel | local / service_centre / third_party; blank means local |
| brand, model | Blank for a tier row; filled for a model-specific row |

Files with only the first seven columns still load: every row is then a local tier row.

### asis_survey (one row per shop, model and fault)

| Column | Meaning |
|---|---|
| shop_code, quote_date, channel | As in the price list |
| brand, model | The phone asked about |
| condition | cracked_glass, display_dead, battery_worn, no_power, charging_port, camera, speaker_mic, back_panel, water_damage, board_fault |
| working_offer_inr | What the shop would pay for it working |
| faulty_offer_inr | What the shop would pay with only this fault |

### recyclers

name, city, authorisation_ref, rate_inr_per_kg, pickup, contact (business contact only), verified_on.

### timing

device_id, operator_code, method (manual / urbanmine), seconds, notes.
