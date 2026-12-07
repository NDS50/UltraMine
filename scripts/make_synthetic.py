"""Generate a SYNTHETIC device file for testing the pipeline end to end.

The rows are invented. Their "technician" values come from the model with
different hidden settings plus noise, so they exercise calibration and
evaluation code but prove nothing about real-world accuracy. Never report
results computed on this file.

Usage:  python scripts/make_synthetic.py [--n 30] [--out data/sample_synthetic_devices.csv]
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
from urbanmine.schema import DEVICE_COLUMNS, ROUTES, Device, PriceList  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=30)
    ap.add_argument("--seed", type=int, default=11)
    ap.add_argument("--out", default=str(ROOT / "data" / "sample_synthetic_devices.csv"))
    args = ap.parse_args()

    rng = np.random.default_rng(args.seed)
    prices = PriceList.from_csv(ROOT / "data" / "price_list_placeholder.csv")
    params = load_params()

    hidden = copy.deepcopy(params)  # the "true" market the technicians see
    hidden["repaired_value_factor"] = 0.78
    hidden["parts_yield"] = 0.70
    hidden["asis_discount"]["cracked_glass"] = 0.32

    rows = []
    for i in range(args.n):
        launch = float(rng.choice([9999, 12999, 16999, 21999, 27999, 34999, 54999]))
        age = int(rng.integers(6, 60))
        working = round(launch * 0.75 * (0.82 ** (age / 12)) / 100) * 100
        powers_on = rng.random() > 0.2
        row = {
            "device_id": f"SYN-{i + 1:03d}",
            "record_date": "2026-12-07",
            "brand": "DemoBrand",
            "model": f"Demo-{int(launch)}",
            "age_months": age,
            "launch_price_inr": launch,
            "working_used_price_inr": working,
            "powers_on": "yes" if powers_on else "no",
            "screen": str(rng.choice(["ok", "cracked_glass", "display_dead"], p=[0.45, 0.4, 0.15])),
            "battery_health_pct": int(rng.integers(60, 100)) if powers_on else "",
            "charging_port_ok": "yes" if rng.random() > 0.15 else "no",
            "camera_ok": "yes" if rng.random() > 0.1 else "no",
            "speaker_mic_ok": "yes" if rng.random() > 0.1 else "no",
            "back_panel_damaged": "yes" if rng.random() < 0.3 else "no",
            "water_damage": "yes" if rng.random() < 0.1 else "no",
            "board_fault": str(rng.choice(["no", "yes", "unknown"], p=[0.75, 0.1, 0.15])),
            "weight_g": int(rng.integers(160, 220)),
        }
        d = Device.from_row(row)
        truth = route_values(d, prices, hidden)
        noisy = {}
        for r in ROUTES:
            v = truth[r]
            noisy[r] = None if v is None else round(float(v) * rng.normal(1.0, 0.08) / 10) * 10
        feasible = {r: v for r, v in noisy.items() if v is not None}
        row.update(
            {
                "tech_route": max(feasible, key=feasible.get),
                "tech_value_repair_inr": noisy["repair"],
                "tech_value_asis_inr": noisy["asis"],
                "tech_value_parts_inr": noisy["parts"],
                "tech_value_recycle_inr": noisy["recycle"],
                "technician_code": "SYN",
                "split": "dev" if i % 3 != 2 else "test",
                "consent_given": "TRUE",
                "notes": "SYNTHETIC - pipeline test only",
            }
        )
        rows.append(row)

    pd.DataFrame(rows, columns=DEVICE_COLUMNS).to_csv(args.out, index=False)
    print(f"wrote {len(rows)} synthetic rows to {args.out}")


if __name__ == "__main__":
    main()
