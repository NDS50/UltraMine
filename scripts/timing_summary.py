"""Summarise the decision-time study.

Each row is one timed decision: an operator decides a route for one phone,
either the usual way (method = manual: phone calls, price checks, mental
arithmetic) or with the app (method = urbanmine). Time runs from picking up
the phone to stating a route. Alternate which method goes first.

Usage:
    python scripts/timing_summary.py data/timing.csv [--out results/timing.json]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from urbanmine.stats import sign_test  # noqa: E402


def summarise(frame: pd.DataFrame) -> dict:
    frame = frame.dropna(subset=["seconds"]).copy()
    frame["method"] = frame["method"].astype(str).str.strip().str.lower()
    frame["seconds"] = pd.to_numeric(frame["seconds"], errors="coerce")
    out = {}
    for method, g in frame.groupby("method"):
        q1, med, q3 = np.percentile(g["seconds"], [25, 50, 75])
        out[method] = {"decisions": int(len(g)), "median_s": float(med), "iqr_s": [float(q1), float(q3)]}
    wide = frame.pivot_table(index=["device_id", "operator_code"], columns="method", values="seconds", aggfunc="first")
    if {"manual", "urbanmine"} <= set(wide.columns):
        paired = wide.dropna(subset=["manual", "urbanmine"])
        out["paired"] = {
            "pairs": int(len(paired)),
            "median_saving_s": float(np.median(paired["manual"] - paired["urbanmine"])) if len(paired) else None,
            "sign_test_urbanmine_faster": sign_test(paired["urbanmine"].tolist(), paired["manual"].tolist()),
        }
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("timing")
    ap.add_argument("--out", default=str(ROOT / "results" / "timing.json"))
    args = ap.parse_args()
    result = summarise(pd.read_csv(args.timing))
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
