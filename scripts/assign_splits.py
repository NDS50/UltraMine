"""Assign each device to the dev or test split before any analysis.

The split is stratified by price tier (budget, mid, premium) so both sets
contain every tier, and it is seeded so anyone can reproduce it. Rows that
already have a split are left alone unless --force is given, so the split
can be fixed early and never changed after results are seen.

Usage:
    python scripts/assign_splits.py data/devices.csv [--test-share 0.33] [--seed 2026] [--force]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from urbanmine.schema import tier_for  # noqa: E402


def assign(frame: pd.DataFrame, test_share: float = 1 / 3, seed: int = 2026, force: bool = False) -> pd.DataFrame:
    frame = frame.copy()
    if "split" not in frame.columns:
        frame["split"] = ""
    current = frame["split"].fillna("").astype(str).str.strip().str.lower()
    todo = frame.index[(current == "") | force]
    if len(todo) == 0:
        return frame
    ids = frame.loc[todo, "device_id"] if "device_id" in frame else pd.Series(todo, index=todo)
    unique_ids = pd.unique(ids)  # second opinions share the device's split
    tiers = {i: tier_for(float(frame.loc[ids[ids == i].index[0], "launch_price_inr"])) for i in unique_ids}
    rng = np.random.default_rng(seed)
    chosen: dict = {}
    for tier in ("budget", "mid", "premium"):
        members = sorted(i for i, t in tiers.items() if t == tier)
        rng.shuffle(members)
        n_test = int(round(len(members) * test_share))
        for k, i in enumerate(members):
            chosen[i] = "test" if k < n_test else "dev"
    frame.loc[todo, "split"] = ids.map(chosen).values
    return frame


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("devices")
    ap.add_argument("--test-share", type=float, default=1 / 3)
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    frame = assign(pd.read_csv(args.devices), args.test_share, args.seed, args.force)
    frame.to_csv(args.devices, index=False)
    print(pd.crosstab(frame["launch_price_inr"].map(tier_for), frame["split"]))


if __name__ == "__main__":
    main()
