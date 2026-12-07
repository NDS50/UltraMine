# UrbanMine

**What if a dead phone is not dead?** UrbanMine estimates the net value of four recovery routes for a used or damaged phone and ranks them, showing how sure it is:

| Route | Net value |
|---|---|
| Repair and resell | P(success) × repaired resale price − parts − labour − handling |
| Sell as-is | working used price × (1 − defect discounts) − handling |
| Parts recovery | Σ harvestable part resale × yield − dismantling labour − handling |
| Authorised recycling | weight × recycler rate − handling |

Each input is uncertain, so the model runs a Monte Carlo simulation (2,000 draws) and reports a low / typical / high value (P10 / P50 / P90) for each route and the chance that each route is best. When the winner is best in fewer than 60 % of draws, the result is flagged *low confidence: ask a technician*.

## Research question

Can a transparent, cost-aware decision model estimate used-phone recovery values and choose a route more consistently than common rules of thumb?

Compared against:

- **B1, fifty-percent rule:** repair if the repair bill is at most half the price of a comparable working used phone, otherwise sell as-is.
- **B2, questionnaire price:** a buyback-style quote from launch price, age and fixed defect deductions, always routed to as-is sale.
- **B3, ridge regression:** a learned model fitted on the dev devices only, one regression per route, highest predicted value wins. It is skipped when there are fewer than 8 dev devices.

Ground truth is the route and net values given by local technicians, recorded *before* they see the model's output.

Metrics:

- route agreement and Cohen's kappa against the technician's route;
- mean absolute error (INR) for each route's value;
- the confusion matrix;
- seconds per decision.

## Features and where the idea comes from

Similar projects each cover one slice. This repo puts the slices in one pipeline and checks them against local technician quotes.

| Feature | Seen in | Here |
|---|---|---|
| Condition questionnaire that sets an as-is price | Cashify-style buyback, ecoATM kiosks | `baselines.py` (B2) and `checkup.py` |
| "Repair if under half the price" rule | Swappa, carrier guides | `baselines.py` (B1) |
| Used-price prediction from device attributes | price-prediction projects such as ReCell | `ml_baseline.py` (B3) |
| Repair outcomes from community repair data | Open Repair | `openrepair.py`, `scripts/openrepair_priors.py` |
| Guided self-diagnosis | Fairphone checkup app | `checkup.py` |
| Parts harvesting and recycling routes | e-waste hackathon projects | `model.py` (parts and recycle routes) |
| Authorised recycler hand-off | E-Waste Rules 2022 | `recyclers.py`, demo expander |
| Uncertainty and a "ask a technician" flag | none of the above | `model.py` (Monte Carlo, P10 to P90, P(best)) |
| Validation against local technician quotes | none of the above | `scripts/evaluate.py` |

Not included: image-based damage grading (crack detection from photos). It needs a labelled image set and a trained model, which is a separate project; the checkup takes the screen state as a typed answer instead.

## Folder layout

```
app.py                      demo interface (Streamlit, runs offline)
urbanmine/schema.py         data columns, parsing, price list
urbanmine/model.py          route values, simulation, recommendation, explanation
urbanmine/baselines.py      B1 and B2
urbanmine/metrics.py        agreement, kappa, confusion, MAE
urbanmine/ml_baseline.py    B3: ridge regression per route, trained on the dev split
urbanmine/checkup.py        guided checkup: asks the checks, saves a consented device row
urbanmine/openrepair.py     phone repair outcomes from Open Repair records
urbanmine/recyclers.py      directory of authorised recyclers; real quotes replace the placeholder rate
urbanmine/report.py         readable per-device cards and batch tables
scripts/calibrate.py        fit 3 global settings on the dev split
scripts/batch.py            recommend for every device in a CSV (table + cards)
scripts/openrepair_priors.py  count phone repair outcomes in an Open Repair CSV
scripts/evaluate.py         compare model and baselines on the test split
scripts/make_synthetic.py   invented rows for testing the pipeline only
config/params.json          starting settings (placeholders)
data/devices_template.csv   empty device file with the exact columns
data/recyclers_template.csv empty recycler directory (fill from the pollution board list)
data/price_list_placeholder.csv  placeholder part prices: replace from local quotes
data/sample_synthetic_devices.csv  SYNTHETIC rows: never report results from these
tests/test_model.py         unit tests
SOURCES.md                  references
```

## Quick start

```bash
pip install -r requirements.txt
python -m pytest -q                 # 22 tests
streamlit run app.py                # demo
```

## Workflow with real data

1. **Collect.** Fill the shared data-collection sheet (tabs `devices`, `price_list`, `how_to_collect`). Follow the protocol on the `how_to_collect` tab: consent first, no IMEI or personal data, and technician values recorded before showing the model.
2. **Export.** Download the `devices` tab as `data/devices.csv` and the `price_list` tab as `data/price_list.csv`.
3. **Calibrate on dev only.**
   ```bash
   python scripts/calibrate.py --devices data/devices.csv --prices data/price_list.csv
   ```
   This writes `config/params_calibrated.json`, which the demo picks up automatically.
4. **Evaluate on test.**
   ```bash
   python scripts/evaluate.py --devices data/devices.csv --prices data/price_list.csv \
       --params config/params_calibrated.json --split test
   ```
   Results go to `results/report.md`, `results/summary.json` and `results/per_device.csv`.
5. **Optional extras.**
   ```bash
   python -m urbanmine.checkup --out data/devices.csv           # guided entry, one phone at a time
   python scripts/batch.py --devices data/devices.csv --prices data/price_list.csv
   python scripts/openrepair_priors.py path/to/openrepair.csv   # compare with repair_success in params
   ```
6. **Demo.** Run `streamlit run app.py` with the real price list in place. Keep an offline backup: screenshots plus `results/`.

## Pipeline check on synthetic data

```bash
python scripts/make_synthetic.py
python scripts/calibrate.py --devices data/sample_synthetic_devices.csv \
    --prices data/price_list_placeholder.csv --out /tmp/cal.json
python scripts/evaluate.py --devices data/sample_synthetic_devices.csv \
    --prices data/price_list_placeholder.csv --params /tmp/cal.json --out /tmp/res
```

The synthetic "technician" values come from the model itself with hidden settings plus noise. Calibration should roughly recover those hidden settings (repaired value factor 0.78, parts yield 0.70), which checks that the fitting code works. The agreement scores on this file are circular and mean nothing.

## Safety and ethics

- Get the owner's consent before recording, and do not record IMEI, phone numbers or names. Technicians are coded T1, T2 and so on.
- Do not dismantle, puncture or charge swollen or damaged batteries.
- Do not claim environmental savings (CO₂, kg diverted) without a defensible method; the model reports money only.

## Known limitations

- All numbers in `config/params.json` and `data/price_list_placeholder.csv` are placeholders until replaced by local quotes.
- Repair is treated as infeasible when the board fault is confirmed. Board-level repair is out of scope.
- A failed repair falls back to recycling value, which is conservative: in practice some parts could still be sold.
- Price tiers (budget, mid, premium) are coarse. Per-model prices would be more accurate but need more data.
- With 20–30 devices the evaluation is a feasibility study, not a statistically powered result. Report it that way.
