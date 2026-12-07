"""Agreement between two technicians who assessed the same phones.

Technicians often disagree. Measuring how much tells us the ceiling: a model
cannot be expected to agree with one technician more than a second
technician does. Add a second opinion as an extra row with the same
device_id and a different technician_code.

Usage:
    python scripts/inter_rater.py data/devices.csv [--out results/inter_rater.json]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from urbanmine.metrics import accuracy, cohens_kappa, mae  # noqa: E402
from urbanmine.schema import ROUTES, load_devices  # noqa: E402


def inter_rater(frame: pd.DataFrame) -> dict:
    groups = [g for _, g in frame.groupby("device_id") if g["technician_code"].nunique() >= 2]
    if not groups:
        return {"devices_with_two_opinions": 0}
    first = pd.DataFrame([g.iloc[0] for g in groups])
    second = pd.DataFrame([g[g["technician_code"] != g.iloc[0]["technician_code"]].iloc[0] for g in groups])
    a, b = first["tech_route"].tolist(), second["tech_route"].tolist()
    return {
        "devices_with_two_opinions": len(groups),
        "route_agreement": accuracy(a, b),
        "cohens_kappa": cohens_kappa(a, b),
        "value_gap_mae_inr": {k: mae(pd.to_numeric(first[f"tech_value_{k}_inr"], errors="coerce").tolist(),
                                     pd.to_numeric(second[f"tech_value_{k}_inr"], errors="coerce").tolist())
                              for k in ROUTES},
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("devices")
    ap.add_argument("--out", default=str(ROOT / "results" / "inter_rater.json"))
    args = ap.parse_args()
    result = inter_rater(load_devices(args.devices))
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
