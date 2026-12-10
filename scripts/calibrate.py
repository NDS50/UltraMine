"""Fit three global settings on the DEV split only.

    repaired_value_factor  - repaired phone price as a share of a working one
    parts_yield            - share of harvested parts that test good and sell
    asis_scale             - multiplier on all as-is defect discounts

A grid search picks the values that minimise the mean absolute error of the
point estimates against technician net values. Test devices are never used.

With --asis-survey, the as-is discounts are first set from shop answers
(urbanmine/asis_survey.py). They are then measured, not fitted, so the
asis_scale search is switched off.

Usage:
    python scripts/calibrate.py --devices data/devices.csv --prices data/price_list.csv \
        [--asis-survey data/asis_survey.csv] [--out config/params_calibrated.json]
"""

from __future__ import annotations

import argparse
import copy
import json
import sys
from itertools import product
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from urbanmine.asis_survey import apply_discounts, discounts, load_survey  # noqa: E402
from urbanmine.model import load_params, route_values  # noqa: E402
from urbanmine.schema import ROUTES, Device, PriceList, load_devices  # noqa: E402

GRID = {
    "repaired_value_factor": np.round(np.arange(0.60, 1.001, 0.05), 2),
    "parts_yield": np.round(np.arange(0.40, 1.001, 0.05), 2),
    "asis_scale": np.round(np.arange(0.60, 1.401, 0.10), 2),
}


def apply(params: dict, rvf: float, py: float, scale: float) -> dict:
    p = copy.deepcopy(params)
    p["repaired_value_factor"] = float(rvf)
    p["parts_yield"] = float(py)
    p["asis_discount"] = {k: float(min(v * scale, 0.95)) for k, v in params["asis_discount"].items()}
    return p


def objective(devices: list, truths: list, prices: PriceList, params: dict) -> float:
    errors = []
    for d, t in zip(devices, truths):
        est = route_values(d, prices, params)
        for r in ROUTES:
            if est[r] is not None and t[r] is not None:
                errors.append(abs(float(est[r]) - t[r]))
    return float(np.mean(errors)) if errors else float("inf")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--devices", default=str(ROOT / "data" / "devices.csv"))
    ap.add_argument("--prices", default=str(ROOT / "data" / "price_list.csv"))
    ap.add_argument("--params", default=str(ROOT / "config" / "params.json"))
    ap.add_argument("--out", default=str(ROOT / "config" / "params_calibrated.json"))
    ap.add_argument("--asis-survey", default=None, help="shop answers on faulty vs working offers")
    args = ap.parse_args()

    frame = load_devices(args.devices)
    frame = frame[frame["split"].astype(str).str.lower() == "dev"]
    if frame.empty:
        sys.exit("no dev devices to calibrate on")
    prices = PriceList.from_csv(args.prices)
    base = load_params(args.params)
    grid = dict(GRID)
    if args.asis_survey:
        measured = discounts(load_survey(args.asis_survey), known=set(base["asis_discount"]))
        for cond, res in sorted(measured.items()):
            state = "used" if res["used"] else "too few answers, placeholder kept"
            print(f"as-is discount {cond}: median {res['median']:.2f} "
                  f"(IQR {res['q25']:.2f} to {res['q75']:.2f}, n={res['n']}) - {state}")
        base = apply_discounts(base, measured)
        base["_asis_survey"] = {c: r for c, r in measured.items()}
        grid["asis_scale"] = np.array([1.0])

    devices, truths = [], []
    for _, r in frame.iterrows():
        devices.append(Device.from_row(r))
        truths.append({k: (None if r.get(f"tech_value_{k}_inr") != r.get(f"tech_value_{k}_inr")
                           else float(r.get(f"tech_value_{k}_inr"))) for k in ROUTES})

    start = objective(devices, truths, prices, base)
    best = (start, None)
    for rvf, py, sc in product(*grid.values()):
        score = objective(devices, truths, prices, apply(base, rvf, py, sc))
        if score < best[0]:
            best = (score, (rvf, py, sc))

    if best[1] is None:
        print(f"starting parameters already best (dev MAE {start:.0f} INR)")
        fitted = base
    else:
        rvf, py, sc = best[1]
        fitted = apply(base, rvf, py, sc)
        print(f"dev MAE {start:.0f} -> {best[0]:.0f} INR  "
              f"(repaired_value_factor={rvf}, parts_yield={py}, asis_scale={sc})")
    fitted["_note"] = f"Calibrated on {len(devices)} dev devices from {Path(args.devices).name}."
    Path(args.out).write_text(json.dumps(fitted, indent=2), encoding="utf-8")
    print(f"written to {args.out}")


if __name__ == "__main__":
    main()
