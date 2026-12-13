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
- **FastAPI** with **uvicorn** for the screen's local server (`server.py`). It serves the page and puts `recommend()` behind a small API on this computer only.
- **Plain HTML, CSS and JavaScript** for the screen (`web/`). There's no React, Node, npm or build step.
- **Streamlit** for the earlier screen (`app.py`), kept as a fallback until the team signs off. The team lead decided on 13 Dec to replace it ahead of the 15 Dec demo (see `docs/app/DECISIONS.md`).
- **NumPy, pandas** for the model and the simulations
- **matplotlib** for the study figures, **pytest** for the tests
- No internet needed: fonts are bundled in `static/fonts`, and the page loads nothing from anywhere else

## Folder structure

```
server.py               The screen's local server: validates the phone, runs recommend(), serves web/
web/
  index.html            The page: home, check a phone, where the prices come from
  design-system.html    Every colour, type style and component, drawn with live model answers
  assets/css/           Tokens, base styles, components, views
  assets/js/            One small module per view, plus shared components (no build step)
ui/
  text.py               Every piece of screen text in one place (ready for Marathi and Hindi)
  render.py             Rupee formatting and the printable slip (shared by both screens)
  style.css             The Streamlit fallback's bill-book look
static/fonts/           Bebas Neue, Inter, IBM Plex Mono (the screen); Rozha One, Mukta, Courier Prime (fallback and slip)
app.py                  The Streamlit fallback
.streamlit/config.toml  The fallback's theme and static file serving
urbanmine/              The model: recommend(), schema, prices, reports (don't edit without Member A)
scripts/                Calibration, evaluation, sensitivity, figures, batch mode
data/
  price_list_placeholder.csv   Made-up prices for testing (the screen labels them)
  demo_cases.csv               Four saved phones for the live demo
  scenario_cards.csv           Written cases for technicians to rate
  reference/                   Published brand and chain prices
config/params.json      Model settings (discounts, success rates, uncertainty)
docs/                   Study write-up, explainer.html, presentation notes
docs/app/               The screen: context, architecture, design system, journeys, status, decisions, testing
docs/FRONTEND_GUIDE.md  The front-end brief this screen follows
tests/                  Model tests, web-app tests, Streamlit smoke tests
```

## What the screen has

The look is a scientific museum × technology laboratory: ivory paper, forest ink, the phone treated as a specimen.
Open http://localhost:8000 after `python server.py`.

**Home:**
- A hero with a labelled drawing of the phone and its four possible routes.
- The four routes and how each is valued.
- How the numbers are made, with an exploded drawing of the phone's parts.
- The main finding, worked out live for the saved iPhone 13.
- What the tool is honest about.
- The saved phones.

**Check a phone** (`#/check`):

1. **Saved phones:** four demo phones in a strip at the top that load in one tap (Redmi Note 13 5G cracked, Galaxy A16 5G with no faults, Galaxy A06 that won't power on, iPhone 13 cracked).
2. **Who will do the repair?** Three big plates, first, because it's the main finding.
3. **The phone:** brand and model as separate fields (with suggestions from the price list), prices, age, weight.
4. **What's wrong with it?** Quick taps for the screen, other faults, main board and battery, with a drawing of the phone that marks every fault you tap.
5. **The answer:** a placard with the recommended route and its likely value in large type. When the result is uncertain, an amber "Too close to call. Ask a technician." stamp comes first, full width, with the route it leans to.
6. **Assumption:** the as-is discounts still to be measured, as sliders right under the answer, with the placeholder marked.
7. **All four routes, side by side:** each route drawn as a bar from low to high on one shared scale with a ₹0 line. Routes that can't work say why.
8. **Same phone, three repair channels:** always shown, with one tap to switch.
9. **Why:** the model's explanation lines, with price notes shown separately and lighter.
10. **Authorised recyclers:** opens by itself when recycling wins.
11. **Hand it to the customer:** a printable HTML slip, a text slip, or the browser's print view.

When the answer is scrolled out of sight, a bar at the bottom keeps showing it.

**Where the prices come from** (`#/prices`): every price in use, with part, channel, model or tier, source and date.
Search, filter to old or undated quotes, or filter by channel.

A **placeholder banner** stays at the top while the placeholder price file is loaded.
