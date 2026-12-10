"""Turn the published reference prices into price-list rows.

    python scripts/reference_to_price_list.py \
        [--official data/reference/official_parts_2026-12-08.csv] \
        [--third-party data/reference/third_party_compare_2026-12-08.csv] \
        [--labour-assumption 413] --out data/price_list_reference.csv

Writes model-specific rows for two channels:
    service_centre  official part price incl. GST, plus labour
    third_party     the chain's all-in price (part and labour together)

Labour: Apple's fee already includes it, vivo and realme publish it (GST
added at 18 %), Samsung and Xiaomi do not. For those two the labour cell is
left blank, so the tool falls back to a local price and says so, unless
--labour-assumption is given. Used-part resale is always blank here: it is
a local-market price and must come from shop quotes.

Append the output to data/price_list.csv (the local rows stay as they are).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from urbanmine.schema import PARTS, PRICE_COLUMNS  # noqa: E402

GST = 0.18
PUBLISHED_LABOUR = {"vivo": 250, "realme": 350}  # "repair with part", excluding tax
REPAIR_TO_PART = {"screen": "screen", "battery": "battery", "rear camera": "camera"}


def official_rows(frame: pd.DataFrame, labour_assumption: float | None) -> pd.DataFrame:
    rows = []
    for _, r in frame.iterrows():
        part = str(r["part"]).strip().lower()
        if part not in PARTS:
            continue
        brand = str(r["brand"]).strip()
        if str(r.get("includes_labour", "")).strip().lower() == "yes":
            labour = 0.0
        elif brand.lower() in PUBLISHED_LABOUR:
            labour = round(PUBLISHED_LABOUR[brand.lower()] * (1 + GST))
        else:
            labour = labour_assumption
        rows.append({
            "tier": r["tier"], "part": part, "new_part_cost_inr": round(float(r["price_incl_gst_inr"])),
            "used_part_resale_inr": None, "labour_inr": labour, "source_shop": f"{brand} official price list",
            "quote_date": r["checked_on"], "channel": "service_centre", "brand": brand, "model": r["model"],
        })
    return pd.DataFrame(rows, columns=PRICE_COLUMNS)


def third_party_rows(frame: pd.DataFrame, official: pd.DataFrame) -> pd.DataFrame:
    """Cashify all-in prices; tier and brand taken from the official sheet by model."""
    lookup = official.drop_duplicates("model").set_index("model")[["brand", "tier"]]
    rows = []
    for _, r in frame.iterrows():
        part = REPAIR_TO_PART.get(str(r["repair"]).strip().lower())
        model = str(r["model"]).strip()
        if part is None or model not in lookup.index or pd.isna(r["cashify_all_in_inr"]):
            continue
        rows.append({
            "tier": lookup.loc[model, "tier"], "part": part, "new_part_cost_inr": round(float(r["cashify_all_in_inr"])),
            "used_part_resale_inr": None, "labour_inr": 0, "source_shop": "Cashify (Pune price)",
            "quote_date": r["checked_on"], "channel": "third_party", "brand": lookup.loc[model, "brand"],
            "model": model,
        })
    return pd.DataFrame(rows, columns=PRICE_COLUMNS)


def main() -> None:
    ap = argparse.ArgumentParser()
    ref = ROOT / "data" / "reference"
    ap.add_argument("--official", default=str(ref / "official_parts_2026-12-08.csv"))
    ap.add_argument("--third-party", default=str(ref / "third_party_compare_2026-12-08.csv"))
    ap.add_argument("--labour-assumption", type=float, default=None,
                    help="labour (INR incl. GST) for brands that do not publish it; blank if omitted")
    ap.add_argument("--out", default=str(ROOT / "data" / "price_list_reference.csv"))
    args = ap.parse_args()

    official = pd.read_csv(args.official)
    out = pd.concat([official_rows(official, args.labour_assumption),
                     third_party_rows(pd.read_csv(args.third_party), official)], ignore_index=True)
    out.to_csv(args.out, index=False)
    blank = out["labour_inr"].isna().sum()
    print(f"{len(out)} rows written to {args.out} "
          f"({(out.channel == 'service_centre').sum()} service centre, {(out.channel == 'third_party').sum()} third party); "
          f"{blank} rows with blank labour")


if __name__ == "__main__":
    main()
