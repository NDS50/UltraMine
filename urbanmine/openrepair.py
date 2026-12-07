"""Turn Open Repair community-repair records into repair-outcome priors.

Open Repair publishes repair events from repair cafes, each with a product
category and an outcome (fixed, repairable, end of life). This module
counts outcomes for phone categories so the repair success settings in
config/params.json can be sanity-checked against a large public sample.

The column and value names below are the ones the data standard uses as far
as we know. They are arguments on purpose: check them against the file you
download and pass the right names if they differ.

The data is licensed CC BY-SA 4.0; cite it if you use these numbers.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

DEFAULT_CATEGORY_COLUMN = "product_category"
DEFAULT_STATUS_COLUMN = "repair_status"
DEFAULT_PHONE_WORDS = ("phone", "smartphone", "mobile")
DEFAULT_FIXED_VALUES = ("fixed",)
DEFAULT_FAILED_VALUES = ("end of life",)  # 'repairable' = not resolved on the day, left out


def phone_repair_outcomes(
    frame: pd.DataFrame,
    category_column: str = DEFAULT_CATEGORY_COLUMN,
    status_column: str = DEFAULT_STATUS_COLUMN,
    phone_words: tuple[str, ...] = DEFAULT_PHONE_WORDS,
    fixed_values: tuple[str, ...] = DEFAULT_FIXED_VALUES,
    failed_values: tuple[str, ...] = DEFAULT_FAILED_VALUES,
) -> dict:
    for col in (category_column, status_column):
        if col not in frame.columns:
            raise ValueError(f"column {col!r} not found; columns are: {list(frame.columns)}")
    category = frame[category_column].astype(str).str.lower()
    is_phone = category.apply(lambda c: any(w in c for w in phone_words))
    status = frame.loc[is_phone, status_column].astype(str).str.strip().str.lower()
    fixed = int(status.isin([v.lower() for v in fixed_values]).sum())
    failed = int(status.isin([v.lower() for v in failed_values]).sum())
    other = int(len(status) - fixed - failed)
    decided = fixed + failed
    return {
        "phone_records": int(len(status)),
        "fixed": fixed,
        "end_of_life": failed,
        "other_status": other,
        "fixed_rate_of_decided": (fixed / decided) if decided else None,
        "categories_matched": sorted(frame.loc[is_phone, category_column].astype(str).unique().tolist()),
    }


def load_and_summarise(path: str | Path, **kwargs) -> dict:
    frame = pd.read_csv(path, low_memory=False)
    result = phone_repair_outcomes(frame, **kwargs)
    result["source_file"] = Path(path).name
    return result


def write_summary(summary: dict, out: str | Path) -> None:
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps(summary, indent=2), encoding="utf-8")
