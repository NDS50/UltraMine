# UrbanMine

**One device, four futures.** UrbanMine estimates the net value of four recovery routes for a used or damaged phone (repair and resell, sell as-is, parts recovery, authorised recycling), ranks them, shows how sure it is, and says *ask a technician* when the routes are too close to call. It is checked against local technician valuations on held-out phones.

Research question: *can a transparent, cost-aware decision model estimate used-phone recovery values and choose a route more consistently with local technicians than common rules of thumb?*

> Status: the code, tests and study design are complete. Every price and setting is a **placeholder** until the field data from Chhatrapati Sambhajinagar replaces it. Results from the synthetic file are circular and must never be presented.

## Contents

| Need | Go to |
|---|---|
| Plain-language explainer with a worked example and next steps (open in a browser) | [docs/explainer.html](docs/explainer.html) |
| The screen: how it's built, its design system and what's done | [docs/app/](docs/app/PROJECT_CONTEXT.md) |
| Does the project meet every competition rule and criterion? | [docs/00_REQUIREMENTS_MAP.md](docs/00_REQUIREMENTS_MAP.md) |
| Problem, objectives, hypotheses | [docs/01_PROBLEM_STATEMENT.md](docs/01_PROBLEM_STATEMENT.md) |
| What exists already and the gap | [docs/02_RELATED_WORK.md](docs/02_RELATED_WORK.md) |
| How the model works | [docs/03_METHODOLOGY.md](docs/03_METHODOLOGY.md) |
| How to collect data, data dictionary | [docs/04_DATA_PROTOCOL.md](docs/04_DATA_PROTOCOL.md) |
| Statistical analysis plan (fixed in advance) | [docs/05_ANALYSIS_PLAN.md](docs/05_ANALYSIS_PLAN.md) |
| Consent, privacy, safety, no-funding declaration | [docs/06_ETHICS_AND_SAFETY.md](docs/06_ETHICS_AND_SAFETY.md) |
| Cost | [docs/07_COST_ANALYSIS.md](docs/07_COST_ANALYSIS.md) |
| Commercialisation | [docs/08_COMMERCIALIZATION.md](docs/08_COMMERCIALIZATION.md) |
| Scalability (tie-breaker) | [docs/09_SCALABILITY.md](docs/09_SCALABILITY.md) |
| Slides, poster, demo script | [docs/10_PRESENTATION.md](docs/10_PRESENTATION.md) |
| Likely judge questions | [docs/11_QA_PREP.md](docs/11_QA_PREP.md) |
| Plan to the round, roles | [docs/12_TIMELINE_AND_ROLES.md](docs/12_TIMELINE_AND_ROLES.md) |
| Risks and limitations | [docs/13_RISKS_AND_LIMITATIONS.md](docs/13_RISKS_AND_LIMITATIONS.md) |
| Abstract to fill after results | [docs/14_ABSTRACT_TEMPLATE.md](docs/14_ABSTRACT_TEMPLATE.md) |
| References | [SOURCES.md](SOURCES.md) |

## The model in one table

| Route | Net value |
|---|---|
| Repair and resell | P(success) × repaired resale price + P(failure) × recycling value − parts − labour − handling |
| Sell as-is | working used price × Π(1 − defect discount) − handling |
| Parts recovery | Σ used part price × yield − dismantling labour − handling |
| Authorised recycling | weight × recycler rate − handling |

2,000 simulated price scenarios give each route a low / typical / high value (P10 / P50 / P90) and the chance it is best. Details: [docs/03_METHODOLOGY.md](docs/03_METHODOLOGY.md).

Compared against B1 (fifty-percent repair rule), B2 (questionnaire buyback price) and B3 (ridge regression trained on the same dev phones).

## Quick start

```bash
pip install -r requirements.txt
make test              # 64 tests (model, web app, Streamlit fallback)
make demo              # the screen at http://localhost:8000, works offline
make demo-streamlit    # the earlier Streamlit screen, kept as a fallback
make synthetic-check   # whole pipeline on invented data (results meaningless)
make cards             # print the 20 scenario cards for technicians
make reference         # published brand and chain prices as price-list rows
```

## Workflow with real data

1. **Collect** following [docs/04_DATA_PROTOCOL.md](docs/04_DATA_PROTOCOL.md): the shared collection sheet, or `python -m urbanmine.checkup --out data/devices.csv`. Fill `data/price_list.csv` (local quotes, plus `make reference` rows for the service-centre and third-party channels), `data/asis_survey.csv`, the scenario-card ratings, and optionally `data/recyclers.csv` and `data/timing.csv`.
2. **Split once:** `make splits` (stratified by tier, seeded, existing splits never overwritten).
3. **Analyse:** `make all` runs calibration on dev, evaluation on test, sensitivity and figures, in the order fixed by the analysis plan.
4. **Extras:**
   ```bash
   python scripts/inter_rater.py data/devices.csv         # technician vs technician ceiling
   python scripts/timing_summary.py data/timing.csv       # decision-time study
   python scripts/batch.py --devices data/devices.csv --prices data/price_list.csv   # cards for every phone
   python scripts/openrepair_priors.py path/to/openrepair.csv   # sanity check on repair success rates
   ```
5. **Present** with the charts in `results/figures/` and the slide plan in [docs/10_PRESENTATION.md](docs/10_PRESENTATION.md).

## Repository layout

```
server.py                      the screen's local server: serves web/ and puts recommend() behind a small API
web/                           the screen: one page (home, check a phone, prices) and /design-system
ui/text.py                     every piece of screen text; ui/render.py rupee formatting and the slip
app.py                         the earlier Streamlit screen, kept as a fallback
urbanmine/
  schema.py                    data columns, parsing, price list (with scaling for sensitivity)
  model.py                     route values, simulation, recommendation, explanation
  baselines.py                 B1 fifty-percent rule, B2 questionnaire price
  ml_baseline.py               B3 ridge regression per route (dev only)
  metrics.py                   agreement, kappa, confusion, MAE
  stats.py                     bootstrap intervals, McNemar exact test, sign test
  checkup.py                   guided data entry with consent first
  openrepair.py                phone repair outcomes from Open Repair data
  recyclers.py                 authorised recycler directory
  report.py                    per-device cards, batch tables
  asis_survey.py               as-is discounts from shop answers
scripts/
  assign_splits.py             dev / test split
  calibrate.py                 tune 3 settings on dev
  evaluate.py                  model vs baselines on test, with intervals and tests
  sensitivity.py               which inputs flip decisions
  figures.py                   charts for slides and poster
  inter_rater.py               agreement between technicians
  timing_summary.py            decision-time study
  batch.py                     recommendations for a whole file
  openrepair_priors.py         repair-outcome counts
  make_synthetic.py            invented rows for pipeline tests only
  make_cards.py                print scenario cards, merge technician ratings
  reference_to_price_list.py   published prices -> price-list rows by channel
config/params.json             starting settings (placeholders)
data/                          templates, placeholder prices, synthetic sample, scenario cards
data/reference/                published brand, chain and scrap prices (8 Dec 2026)
data/price_list_reference.csv  those prices as price-list rows (the app adds them until real prices exist)
docs/                          everything the competition asks for (see Contents)
docs/app/                      the screen: context, architecture, design system, journeys, status, decisions, testing
static/fonts/                  bundled fonts (offline) with their licences
tests/                         model tests, web-app tests, Streamlit smoke tests
.github/workflows/tests.yml    runs the tests on every push
Makefile                       common commands
```

## Privacy and safety

No IMEI, names, numbers or phone contents are recorded; shops and technicians are coded; consent comes first; damaged batteries are never handled. Real data files are excluded from git by `.gitignore`. Full rules: [docs/06_ETHICS_AND_SAFETY.md](docs/06_ETHICS_AND_SAFETY.md).

## Licence

Not chosen yet. Pick one as a team before publishing the repository (see [docs/08_COMMERCIALIZATION.md](docs/08_COMMERCIALIZATION.md), Intellectual property).
