"""Directory of authorised e-waste recyclers for the recycling route.

Recycling is only a real route when the phone goes to a recycler authorised
under the E-Waste (Management) Rules, 2022. The directory is a plain CSV the
team fills from the state pollution control board's published list and from
phone calls; no names are bundled here, because inventing them would be wrong.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

RECYCLER_COLUMNS = ["name", "city", "authorisation_ref", "rate_inr_per_kg", "pickup", "contact", "verified_on"]


def load_recyclers(path: str | Path) -> pd.DataFrame:
    frame = pd.read_csv(path)
    missing = [c for c in RECYCLER_COLUMNS if c not in frame.columns]
    if missing:
        raise ValueError(f"recycler file is missing columns: {missing}")
    frame = frame.dropna(subset=["name"])
    frame = frame[frame["authorisation_ref"].astype(str).str.strip().ne("") & frame["authorisation_ref"].notna()]
    return frame.reset_index(drop=True)


def median_rate(frame: pd.DataFrame) -> float | None:
    """Median quoted rate (INR/kg), or None when no recycler quoted one."""
    rates = pd.to_numeric(frame["rate_inr_per_kg"], errors="coerce").dropna()
    return float(rates.median()) if len(rates) else None


def with_recycler_rate(params: dict, frame: pd.DataFrame) -> dict:
    """Copy of params using the median real quote instead of the placeholder rate."""
    rate = median_rate(frame)
    if rate is None:
        return params
    updated = dict(params)
    updated["recycle_rate_inr_per_kg"] = rate
    return updated
