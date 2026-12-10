"""Guided device checkup: ask the checks in order and save a device record.

Run:  python -m urbanmine.checkup --out data/devices.csv

Meant for the person holding the phone at a shop. It asks for consent first,
never asks for IMEI, phone number or names, and writes one row in the exact
column order of the collection sheet.
"""

from __future__ import annotations

import argparse
import csv
from datetime import date
from pathlib import Path
from typing import Callable

from .schema import DEVICE_COLUMNS, SCREEN_STATES, parse_bool

Ask = Callable[[str], str]


def _choice(ask: Ask, prompt: str, options: tuple[str, ...], default: str | None = None) -> str:
    while True:
        raw = ask(f"{prompt} [{'/'.join(options)}]{' (default ' + default + ')' if default else ''}: ").strip().lower()
        if not raw and default:
            return default
        if raw in options:
            return raw
        print(f"  please type one of: {', '.join(options)}")


def _number(ask: Ask, prompt: str, low: float, high: float, optional: bool = False) -> str:
    while True:
        raw = ask(f"{prompt}{' (blank if unknown)' if optional else ''}: ").strip().replace(",", "")
        if not raw and optional:
            return ""
        try:
            value = float(raw)
        except ValueError:
            print("  please type a number")
            continue
        if low <= value <= high:
            return str(int(value)) if value == int(value) else str(value)
        print(f"  expected a value between {low:g} and {high:g}")


def run_checkup(ask: Ask = input, device_id: str = "", technician_code: str = "", split: str = "") -> dict | None:
    """Return a device row dict, or None when the owner does not consent."""
    consent = _choice(ask, "Owner agrees to the phone being recorded (no IMEI, no personal data)?", ("yes", "no"))
    if consent != "yes":
        return None
    row = {c: "" for c in DEVICE_COLUMNS}
    row.update(
        device_id=device_id, record_date=date.today().isoformat(), technician_code=technician_code,
        split=split, consent_given="yes", repair_channel="local", case_type="real_phone",
    )
    row["brand"] = ask("Brand: ").strip()
    row["model"] = ask("Model: ").strip()
    row["age_months"] = _number(ask, "Age in months", 0, 180)
    row["launch_price_inr"] = _number(ask, "Launch price (INR)", 500, 300000)
    row["working_used_price_inr"] = _number(ask, "Price of the same model, working, used (INR)", 0, 300000)
    row["powers_on"] = _choice(ask, "Does it power on?", ("yes", "no"))
    row["screen"] = _choice(ask, "Screen", SCREEN_STATES, default="ok")
    if row["powers_on"] == "yes":
        row["battery_health_pct"] = _number(ask, "Battery health %", 0, 100, optional=True)
    for key, prompt in [("charging_port_ok", "Charging port works?"), ("camera_ok", "Camera works?"),
                        ("speaker_mic_ok", "Speaker and mic work?")]:
        row[key] = _choice(ask, prompt, ("yes", "no"), default="yes")
    row["back_panel_damaged"] = _choice(ask, "Back panel damaged?", ("yes", "no"), default="no")
    row["water_damage"] = _choice(ask, "Water damage indicator triggered?", ("yes", "no"), default="no")
    row["board_fault"] = _choice(ask, "Board fault confirmed?", ("yes", "no", "unknown"), default="unknown")
    row["weight_g"] = _number(ask, "Weight (g)", 50, 500, optional=True)
    row["notes"] = ask("Notes (optional, no personal data): ").strip()
    assert parse_bool(row["consent_given"]) is True
    return row


def append_row(path: str | Path, row: dict) -> None:
    path = Path(path)
    new = not path.exists() or path.stat().st_size == 0
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=DEVICE_COLUMNS)
        if new:
            writer.writeheader()
        writer.writerow(row)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="data/devices.csv")
    ap.add_argument("--technician", default="T1", help="technician code, e.g. T1")
    args = ap.parse_args()
    count = 0
    while True:
        count += 1
        row = run_checkup(device_id=f"D{count:03d}", technician_code=args.technician)
        if row:
            append_row(args.out, row)
            print(f"saved {row['device_id']} to {args.out}")
        else:
            print("no consent, nothing saved")
            count -= 1
        if _choice(input, "Another phone?", ("yes", "no"), default="yes") == "no":
            break


if __name__ == "__main__":
    main()
