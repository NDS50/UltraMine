"""One-at-a-time sensitivity analysis.

Each setting and each kind of price is moved down and up by --step (default
20 %) while everything else stays fixed. For every change the script counts
how many devices get a different recommended route and how much the
recommended net value moves. Settings that flip many decisions are the ones
whose local values matter most, so they are the ones to measure carefully.

Usage:
    python scripts/sensitivity.py --devices data/devices.csv --prices data/price_list.csv \
        [--params config/params_calibrated.json] [--step 0.2] [--out results/sensitivity.csv]
"""

from __future__ import annotations

import argparse
import copy
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from urbanmine.model import load_params, route_values  # noqa: E402
from urbanmine.schema import Device, PriceList, load_devices  # noqa: E402

SCALAR_SETTINGS = ["handling_cost_inr", "dismantling_labour_inr", "repaired_value_factor", "parts_yield",
                   "recycle_rate_inr_per_kg"]
GROUP_SETTINGS = ["asis_discount", "repair_success"]
PRICE_KINDS = ["new", "used", "labour"]
PRICE_NAMES = {"new": "new part prices", "used": "used part resale prices", "labour": "repair labour charges"}


def best_route(d: Device, prices: PriceList, params: dict) -> tuple[str, float]:
    values = {k: v for k, v in route_values(d, prices, params).items() if v is not None}
    best = max(values, key=values.get)
    return best, float(values[best])


def variants(params: dict, prices: PriceList, factor: float):
    for key in SCALAR_SETTINGS:
        p = copy.deepcopy(params)
        p[key] = params[key] * factor
        if key in ("repaired_value_factor", "parts_yield"):
            p[key] = min(p[key], 1.0)
        yield f"setting:{key}", p, prices
    for key in GROUP_SETTINGS:
        p = copy.deepcopy(params)
        for sub, value in params[key].items():
            p[key][sub] = min(value * factor, 0.99)
        yield f"setting:{key} (all)", p, prices
    for kind in PRICE_KINDS:
        yield f"price:{PRICE_NAMES[kind]}", params, prices.scaled(**{kind: factor})


def run(devices: list[Device], prices: PriceList, params: dict, step: float) -> pd.DataFrame:
    base = [best_route(d, prices, params) for d in devices]
    rows = []
    for direction, factor in (("down", 1 - step), ("up", 1 + step)):
        for name, p, pl in variants(params, prices, factor):
            new = [best_route(d, pl, p) for d in devices]
            flips = sum(b[0] != n[0] for b, n in zip(base, new))
            shift = float(np.mean([abs(n[1] - b[1]) for b, n in zip(base, new)]))
            rows.append({"input": name, "direction": direction, "factor": round(factor, 3),
                         "devices": len(devices), "route_flips": flips, "flip_share": flips / len(devices),
                         "mean_abs_value_shift_inr": round(shift, 1)})
    table = pd.DataFrame(rows)
    order = table.groupby("input")["route_flips"].sum().sort_values(ascending=False).index
    return table.set_index("input").loc[order].reset_index()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--devices", default=str(ROOT / "data" / "devices.csv"))
    ap.add_argument("--prices", default=str(ROOT / "data" / "price_list.csv"))
    ap.add_argument("--params", default=str(ROOT / "config" / "params.json"))
    ap.add_argument("--step", type=float, default=0.2)
    ap.add_argument("--out", default=str(ROOT / "results" / "sensitivity.csv"))
    args = ap.parse_args()

    devices = [Device.from_row(r) for _, r in load_devices(args.devices).iterrows()]
    table = run(devices, PriceList.from_csv(args.prices), load_params(args.params), args.step)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(args.out, index=False)
    print(table.to_string(index=False))
    print(f"written to {args.out}")


if __name__ == "__main__":
    main()
