"""As-is discounts measured from shop answers.

At each shop the team asks, for the same phone: "what would you pay for it
working?" and "what would you pay for it with this fault?". The discount for
that fault is 1 - faulty offer / working offer. The median over shops replaces
the placeholder in params["asis_discount"].

Template: data/asis_survey_template.csv. One row per shop, phone and fault.
"""

from __future__ import annotations

import copy
from pathlib import Path

import pandas as pd

SURVEY_COLUMNS = [
    "shop_code",
    "quote_date",
    "channel",
    "brand",
    "model",
    "condition",
    "working_offer_inr",
    "faulty_offer_inr",
    "notes",
]


def load_survey(path: str | Path) -> pd.DataFrame:
    frame = pd.read_csv(path)
    missing = [c for c in ("condition", "working_offer_inr", "faulty_offer_inr") if c not in frame.columns]
    if missing:
        raise ValueError(f"survey file is missing columns: {missing}")
    frame = frame.dropna(subset=["condition", "working_offer_inr", "faulty_offer_inr"])
    frame = frame[pd.to_numeric(frame["working_offer_inr"], errors="coerce") > 0]
    return frame.reset_index(drop=True)


def discounts(frame: pd.DataFrame, known: set[str] | None = None, min_answers: int = 3) -> dict:
    """Median discount per condition, with the number of answers and the spread.

    Conditions with fewer than ``min_answers`` answers are reported but marked
    ``used: False`` so the placeholder stays in place.
    """
    work = frame.copy()
    work["condition"] = work["condition"].astype(str).str.strip().str.lower()
    working = pd.to_numeric(work["working_offer_inr"], errors="coerce")
    faulty = pd.to_numeric(work["faulty_offer_inr"], errors="coerce")
    work["discount"] = (1 - faulty / working).clip(lower=0.0, upper=0.95)
    out = {}
    for cond, group in work.groupby("condition"):
        if known is not None and cond not in known:
            continue
        d = group["discount"].dropna()
        if d.empty:
            continue
        out[cond] = {
            "median": round(float(d.median()), 3),
            "q25": round(float(d.quantile(0.25)), 3),
            "q75": round(float(d.quantile(0.75)), 3),
            "n": int(len(d)),
            "used": bool(len(d) >= min_answers),
        }
    return out


def apply_discounts(params: dict, measured: dict) -> dict:
    """Copy of params with measured medians in place of placeholders."""
    p = copy.deepcopy(params)
    for cond, res in measured.items():
        if res["used"]:
            p["asis_discount"][cond] = res["median"]
    return p
