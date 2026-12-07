"""Recommend a route for every device in a CSV.

Usage:
    python scripts/batch.py --devices data/devices.csv --prices data/price_list.csv \
        [--params config/params.json] [--recyclers data/recyclers.csv] [--out results/batch]

Writes recommendations.csv and cards.md (one readable card per device).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from urbanmine.model import load_params  # noqa: E402
from urbanmine.recyclers import load_recyclers, with_recycler_rate  # noqa: E402
from urbanmine.report import batch  # noqa: E402
from urbanmine.schema import PriceList, load_devices  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--devices", default=str(ROOT / "data" / "devices.csv"))
    ap.add_argument("--prices", default=str(ROOT / "data" / "price_list.csv"))
    ap.add_argument("--params", default=str(ROOT / "config" / "params.json"))
    ap.add_argument("--recyclers", default=None, help="optional recycler directory CSV; its median rate replaces the placeholder")
    ap.add_argument("--out", default=str(ROOT / "results" / "batch"))
    args = ap.parse_args()

    params = load_params(args.params)
    if args.recyclers:
        params = with_recycler_rate(params, load_recyclers(args.recyclers))
    table, cards = batch(load_devices(args.devices), PriceList.from_csv(args.prices), params)

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    table.to_csv(out / "recommendations.csv", index=False)
    (out / "cards.md").write_text(cards, encoding="utf-8")
    print(table.to_string(index=False))
    print(f"written to {out}/")


if __name__ == "__main__":
    main()
