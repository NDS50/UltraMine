"""Count phone repair outcomes in an Open Repair CSV.

Usage:
    python scripts/openrepair_priors.py path/to/openrepair.csv [--category-col product_category]
        [--status-col repair_status] [--out results/openrepair_summary.json]

Compare the printed fixed rate with the repair_success values in config/params.json.
Check the column and status names against the file you downloaded.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from urbanmine.openrepair import (  # noqa: E402
    DEFAULT_CATEGORY_COLUMN, DEFAULT_STATUS_COLUMN, load_and_summarise, write_summary,
)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("--category-col", default=DEFAULT_CATEGORY_COLUMN)
    ap.add_argument("--status-col", default=DEFAULT_STATUS_COLUMN)
    ap.add_argument("--out", default=str(ROOT / "results" / "openrepair_summary.json"))
    args = ap.parse_args()
    summary = load_and_summarise(args.csv, category_column=args.category_col, status_column=args.status_col)
    write_summary(summary, args.out)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
