# Analysis plan

Written and committed **before** any real device data was analysed. The commit date in the git history is the proof. Any later change to this plan must be listed under "Deviations" with the reason, and reported in the presentation.

## Data used

- Devices with consent, a technician route and a split (`data/devices.csv`).
- One row per device for evaluation: the first technician's record. Second opinions are used only for the inter-rater check.
- Exclusions: no consent (dropped on load); no technician route (excluded from agreement, kept for value errors where values exist). Report the number excluded and why.

## Order of steps (fixed)

1. `assign_splits.py`: about two-thirds dev, one-third test, stratified by tier, seed 2026.
2. `calibrate.py` on dev only. The settings are then frozen.
3. `evaluate.py --split test`: UrbanMine, B1, B2 and B3 (B3 trained on dev).
4. `sensitivity.py` on all devices with the frozen settings.
5. `inter_rater.py` and `timing_summary.py`.
6. `figures.py`.

The test results are looked at once. If the model is changed after seeing them, the new numbers must be reported as exploratory, next to the original ones.

## Primary outcome

**Route agreement with the technician on test devices: UrbanMine vs B1 (H1).**

- Point estimate with a bootstrap 95 % interval (2,000 resamples, seed 7).
- McNemar exact test (two-sided, α = 0.05) on the devices where exactly one of the two methods is right.

## Secondary outcomes

| Outcome | Comparison | Method |
|---|---|---|
| H2: as-is valuation error | UrbanMine vs B2 | Paired sign test on absolute errors; MAE with bootstrap 95 % interval |
| H3: route agreement and valuation error | UrbanMine vs B3 | McNemar exact; MAE per route with intervals |
| Agreement beyond chance | All methods | Cohen's kappa |
| Where the model errs | UrbanMine | Confusion matrix |
| H4: decision time | urbanmine vs manual | Median and IQR per method; paired sign test; median paired saving |
| Ceiling | Technician vs technician | Route agreement and kappa on second-opinion devices |
| What to measure first | All inputs ±20 % | Number of route flips per input |

No correction for multiple comparisons is applied to the secondary outcomes; they are reported as supporting evidence, not as separate claims.

## Sample size and power (honest statement)

With 20–30 devices the test set has about 7–10 phones. McNemar's test needs at least 6 discordant devices, all in one direction, to reach p < 0.05. The study is therefore a **feasibility study**: it shows whether the method works and how large the effect might be, with intervals, but it is not powered to prove small differences. Say this on the slides.

## How results will be described

- Report every planned outcome, including those that go against the hypotheses.
- Always show intervals next to point values.
- Compare model–technician agreement with technician–technician agreement before calling any agreement "good".
- Never present results from `data/sample_synthetic_devices.csv`; they are circular.

## Deviations

1. **8 Dec 2026, before any field data was collected.** Two additions, both decided before data collection:
   - *Scenario cards.* Besides real phones, technicians rate 20 written cards (`data/scenario_cards.csv`). Results are reported three ways: all cases, real phones only, and cards only (`scripts/evaluate.py` writes `report_real_phone.md` and `report_scenario_card.md` when both kinds are present). The primary outcome is unchanged and is also reported on real phones alone.
   - *Measured as-is discounts and the repair channel.* As-is discounts come from the shop survey when at least three answers exist (`docs/03_METHODOLOGY.md`, Calibration), and each case records its repair channel. Neither uses test devices.
