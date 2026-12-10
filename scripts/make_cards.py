"""Print scenario cards for technicians, and merge their ratings back.

Every technician rates the same written cards, so agreement between
technicians can be measured on identical cases (docs/04_DATA_PROTOCOL.md).
Cards never show the model's answer.

    # 1. fill working_used_price_inr and weight_g in data/scenario_cards.csv
    #    from the price survey, then print:
    python scripts/make_cards.py print --cards data/scenario_cards.csv --out results/cards
    #    -> results/cards/cards.html (print it) and rating_sheet.csv (one per technician)

    # 2. after rating, turn the filled sheets into device rows:
    python scripts/make_cards.py merge --cards data/scenario_cards.csv \
        --ratings results/cards/rating_T1.csv results/cards/rating_T2.csv --out data/devices_cards.csv
"""

from __future__ import annotations

import argparse
import html
import sys
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from urbanmine.schema import CHANNEL_LABELS, DEVICE_COLUMNS, ROUTES, parse_channel  # noqa: E402

RATING_COLUMNS = ["card_id", "technician_code", "tech_route",
                  *[f"tech_value_{r}_inr" for r in ROUTES], "notes"]

FAULTS = [
    ("screen", {"cracked_glass": "Front glass cracked (display works)", "display_dead": "Display dead"}),
    ("powers_on", {"no": "Does not switch on"}),
    ("charging_port_ok", {"no": "Charging port faulty"}),
    ("camera_ok", {"no": "Camera faulty"}),
    ("speaker_mic_ok", {"no": "Speaker / mic faulty"}),
    ("back_panel_damaged", {"yes": "Back panel cracked"}),
    ("water_damage", {"yes": "Water damage"}),
    ("board_fault", {"yes": "Board fault confirmed", "unknown": "Board not checked"}),
]


def _val(v) -> str:
    return "" if v is None or (isinstance(v, float) and pd.isna(v)) else str(v).strip()


def _inr(v) -> str:
    text = _val(v)
    try:
        return f"INR {float(text):,.0f}"
    except ValueError:
        return "INR ________"


def faults(card: pd.Series) -> list[str]:
    out = [label for col, labels in FAULTS for key, label in labels.items() if _val(card.get(col)).lower() == key]
    battery = _val(card.get("battery_health_pct"))
    if battery and float(battery) < 80:
        out.append(f"Battery health {float(battery):.0f}%")
    return out or ["No faults found"]


def card_html(card: pd.Series) -> str:
    rows = [
        ("Phone", f"{_val(card['brand'])} {_val(card['model'])}"),
        ("Age", f"{_val(card['age_months'])} months"),
        ("Launch price", _inr(card.get("launch_price_inr"))),
        ("Same model, working, used", _inr(card.get("working_used_price_inr"))),
        ("Repair would be done at", CHANNEL_LABELS[parse_channel(card.get("repair_channel"))]),
    ]
    table = "".join(f"<tr><th>{html.escape(k)}</th><td>{html.escape(v)}</td></tr>" for k, v in rows)
    items = "".join(f"<li>{html.escape(f)}</li>" for f in faults(card))
    return (f'<section class="card"><h2>Card {html.escape(_val(card["card_id"]))}</h2>'
            f'<p class="sit">{html.escape(_val(card.get("situation")))}</p><table>{table}</table>'
            f"<h3>Condition</h3><ul>{items}</ul>"
            '<h3>Your answer</h3><p>Best route (tick one): &#9744; Repair and resell &#9744; Sell as-is '
            "&#9744; Parts &#9744; Recycle</p>"
            "<p>Net value you would expect, INR: repair ______ as-is ______ parts ______ recycle ______</p>"
            "</section>")


PAGE = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>UrbanMine scenario cards</title>
<style>body{{font-family:Arial,sans-serif;font-size:12pt;margin:12mm}}.card{{border:1.5px solid #000;
padding:8mm;margin:0 0 8mm;break-inside:avoid}}h2{{margin:0 0 2mm}}th{{text-align:left;padding:1mm 6mm 1mm 0;
font-weight:normal;color:#444}}.sit{{font-style:italic}}</style></head><body>
<p>Rate each card on your own. Use local prices you would charge or pay today. Date: {today}</p>
{cards}</body></html>"""


def cmd_print(args) -> None:
    cards = pd.read_csv(args.cards)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "cards.html").write_text(
        PAGE.format(today=date.today().isoformat(), cards="\n".join(card_html(c) for _, c in cards.iterrows())),
        encoding="utf-8")
    sheet = pd.DataFrame({c: "" for c in RATING_COLUMNS}, index=range(len(cards)))
    sheet["card_id"] = cards["card_id"].values
    sheet.to_csv(out / "rating_sheet.csv", index=False)
    missing = cards[cards["working_used_price_inr"].isna() | cards["launch_price_inr"].isna()]["card_id"].tolist()
    if missing:
        print(f"note: fill working_used_price_inr / launch_price_inr before evaluation for {', '.join(missing)}")
    print(f"written {out / 'cards.html'} and {out / 'rating_sheet.csv'}")


def merge(cards: pd.DataFrame, ratings: list[pd.DataFrame]) -> pd.DataFrame:
    rated = pd.concat(ratings, ignore_index=True).dropna(subset=["tech_route"])
    rated = rated.merge(cards, on="card_id", how="left", suffixes=("", "_card"))
    rows = pd.DataFrame({c: "" for c in DEVICE_COLUMNS}, index=rated.index)
    for col in DEVICE_COLUMNS:
        if col in rated.columns:
            rows[col] = rated[col]
    rows["device_id"] = rated["card_id"]
    rows["record_date"] = date.today().isoformat()
    rows["case_type"] = "scenario_card"
    rows["consent_given"] = "yes"  # written cards, no owner involved
    rows["notes"] = rated.get("notes", "").fillna("") if "notes" in rated else ""
    return rows[DEVICE_COLUMNS]


def cmd_merge(args) -> None:
    out = merge(pd.read_csv(args.cards), [pd.read_csv(p) for p in args.ratings])
    out.to_csv(args.out, index=False)
    print(f"{len(out)} rated card rows written to {args.out}; run scripts/assign_splits.py next")


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("print")
    p.add_argument("--cards", default=str(ROOT / "data" / "scenario_cards.csv"))
    p.add_argument("--out", default=str(ROOT / "results" / "cards"))
    m = sub.add_parser("merge")
    m.add_argument("--cards", default=str(ROOT / "data" / "scenario_cards.csv"))
    m.add_argument("--ratings", nargs="+", required=True)
    m.add_argument("--out", required=True)
    args = ap.parse_args()
    cmd_print(args) if args.cmd == "print" else cmd_merge(args)


if __name__ == "__main__":
    main()
