# UrbanMine, explained

## What it is

UrbanMine helps someone decide what to do with **one used or damaged phone**. There are four ways to turn it into money:

| Route | What it means |
|---|---|
| Repair and resell | Fix the faults, then sell it as a working phone |
| Sell as-is | Sell it in its current state, at a discount for each fault |
| Parts recovery | Take it apart and sell the working parts |
| Authorised recycling | Hand it to a recycler licensed under the E-Waste (Management) Rules, 2022 |

You enter the phone (brand, model, age, prices, faults) and pick **who will do the repair**: a local shop, the brand service centre or a third-party repair chain. UrbanMine then tells you:

- which route leaves the most money in your hand,
- a **range** for each route (low, likely, high), not a single number,
- how sure it is ("wins in 57 of 100 runs"), and when the routes are **too close to call**, it says to ask a technician,
- why, in plain sentences.

It's a transparent cost model, not a black box. It runs 2,000 simulated price scenarios to get the ranges, and it's checked against what local technicians decide for the same phones.

**Who uses it:** repair-shop owners at the counter, phone owners deciding whether a repair is worth it, and competition judges watching the demo.

**Main finding the screen shows:** who does the repair changes the answer. A cracked Redmi is worth repairing at one channel and not at another; for an iPhone the opposite channel wins.

## Tech stack

- **Python 3.11+** (tested on 3.14)
- **Streamlit** for the screen (`app.py`). The team brief says to stay on Streamlit until 15 Dec, so there is no React, Node or npm here.
- **NumPy, pandas** for the model and the simulations
- **matplotlib** for the study figures, **pytest** for the tests
- No internet needed: fonts are bundled in `static/fonts`, nothing loads from a CDN

## Folder structure

```
app.py                  The screen (Streamlit). Collects the phone, lays out the answer.
ui/
  text.py               Every piece of screen text in one place (ready for Marathi and Hindi)
  render.py             HTML for the verdict, range chart, channel comparison, printable slip
  style.css             The bill-book look: ruled paper, blue ink, red stamp
static/fonts/           Rozha One, Mukta, Courier Prime (woff2, served locally)
.streamlit/config.toml  Theme colours, static file serving, no usage stats
urbanmine/              The model: recommend(), schema, prices, reports (don't edit without Member A)
scripts/                Calibration, evaluation, sensitivity, figures, batch mode
data/
  price_list_placeholder.csv   Made-up prices for testing (the screen labels them)
  demo_cases.csv               Four saved phones for the live demo
  scenario_cards.csv           Written cases for technicians to rate
  reference/                   Published brand and chain prices
config/params.json      Model settings (discounts, success rates, uncertainty)
docs/                   Study write-up, explainer.html, presentation notes
tests/test_model.py     Model tests
ReValtrix/FRONTEND_GUIDE.md   The front-end brief this screen follows
```

## What the screen has

**Check a phone** tab:

1. **Saved phones:** four demo phones that load in one tap (Redmi Note 13 5G cracked, Galaxy A16 5G with no faults, Galaxy A06 that won't power on, iPhone 13 cracked).
2. **Who will do the repair?** A big three-way choice at the top, because it's the main finding.
3. **The phone:** brand and model as separate fields, prices, age, weight.
4. **What's wrong with it?** Quick taps: screen state, a list of other faults, main board (fine, faulty, not sure), battery health.
5. **The answer:** the recommended route and its likely value in large type. When the result is uncertain, a red "Too close to call. Ask a technician." stamp is just as large, with the route it leans to.
6. **All four routes, side by side:** each route drawn as a bar from low to high on one shared scale, with the likely value marked. Routes that can't work show "Not possible for this phone".
7. **Authorised recyclers:** listed next to the routes; it opens automatically when recycling wins.
8. **Why:** the model's own explanation lines, with price notes shown separately and lighter.
9. **Printable slip:** a one-page HTML or text slip from `urbanmine/report.py` to hand to a customer.
10. **Compare all three repair channels:** one switch shows the same phone at all three channels side by side.

**Where the prices come from** tab: every price in use, with part, channel, model or tier, source and date. Old or undated quotes are marked, and there's a one-line freshness count.

A **placeholder banner** stays at the top while the placeholder price file is loaded.
