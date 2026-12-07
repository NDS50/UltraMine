"""Data schema for UrbanMine device records and the local price list.

Column names match the field data-collection sheet exactly, so a CSV
exported from the sheet can be loaded without renaming.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

ROUTES = ("repair", "asis", "parts", "recycle")

ROUTE_LABELS = {
    "repair": "Repair and resell",
    "asis": "Sell as-is",
    "parts": "Parts recovery",
    "recycle": "Authorised recycling",
}

DEVICE_COLUMNS = [
    "device_id",
    "record_date",
    "brand",
    "model",
    "age_months",
    "launch_price_inr",
    "working_used_price_inr",
    "powers_on",
    "screen",
    "battery_health_pct",
    "charging_port_ok",
    "camera_ok",
    "speaker_mic_ok",
    "back_panel_damaged",
    "water_damage",
    "board_fault",
    "weight_g",
    "tech_route",
    "tech_value_repair_inr",
    "tech_value_asis_inr",
    "tech_value_parts_inr",
    "tech_value_recycle_inr",
    "technician_code",
    "split",
    "consent_given",
    "notes",
]

# Columns the model needs; the rest are ground truth or bookkeeping.
INPUT_COLUMNS = [
    "brand",
    "model",
    "age_months",
    "launch_price_inr",
    "working_used_price_inr",
    "powers_on",
    "screen",
    "battery_health_pct",
    "charging_port_ok",
    "camera_ok",
    "speaker_mic_ok",
    "back_panel_damaged",
    "water_damage",
    "board_fault",
    "weight_g",
]

PRICE_COLUMNS = [
    "tier",
    "part",
    "new_part_cost_inr",
    "used_part_resale_inr",
    "labour_inr",
    "source_shop",
    "quote_date",
]

PARTS = ("screen", "battery", "charging_port", "back_panel", "camera", "speaker_mic", "board")
TIERS = ("budget", "mid", "premium")
SCREEN_STATES = ("ok", "cracked_glass", "display_dead")

TRUE_WORDS = {"yes", "y", "true", "1", "ok"}
FALSE_WORDS = {"no", "n", "false", "0"}


def parse_bool(value, default: bool | None = None) -> bool | None:
    """Turn sheet values (yes/no, TRUE/FALSE, 1/0) into booleans.

    Returns ``default`` for blanks and for 'unknown'.
    """
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    if isinstance(value, float) and pd.isna(value):
        return default
    text = str(value).strip().lower()
    if text in TRUE_WORDS:
        return True
    if text in FALSE_WORDS:
        return False
    return default


def tier_for(launch_price_inr: float) -> str:
    """Price tier by launch price, as defined in the collection protocol."""
    if launch_price_inr < 15000:
        return "budget"
    if launch_price_inr <= 30000:
        return "mid"
    return "premium"


@dataclass(frozen=True)
class Device:
    brand: str
    model: str
    age_months: float
    launch_price_inr: float
    working_used_price_inr: float
    powers_on: bool
    screen: str
    battery_health_pct: float | None
    charging_port_ok: bool
    camera_ok: bool
    speaker_mic_ok: bool
    back_panel_damaged: bool
    water_damage: bool
    board_fault: bool | None  # None = unknown
    weight_g: float

    @property
    def tier(self) -> str:
        return tier_for(self.launch_price_inr)

    @classmethod
    def from_row(cls, row) -> "Device":
        screen = str(row.get("screen", "ok")).strip().lower() or "ok"
        if screen not in SCREEN_STATES:
            raise ValueError(f"screen must be one of {SCREEN_STATES}, got {screen!r}")
        battery = row.get("battery_health_pct")
        battery = None if battery is None or pd.isna(battery) or battery == "" else float(battery)
        weight = row.get("weight_g")
        weight = 180.0 if weight is None or pd.isna(weight) or weight == "" else float(weight)
        return cls(
            brand=str(row.get("brand", "")),
            model=str(row.get("model", "")),
            age_months=float(row["age_months"]),
            launch_price_inr=float(row["launch_price_inr"]),
            working_used_price_inr=float(row["working_used_price_inr"]),
            powers_on=bool(parse_bool(row.get("powers_on"), default=False)),
            screen=screen,
            battery_health_pct=battery,
            charging_port_ok=bool(parse_bool(row.get("charging_port_ok"), default=True)),
            camera_ok=bool(parse_bool(row.get("camera_ok"), default=True)),
            speaker_mic_ok=bool(parse_bool(row.get("speaker_mic_ok"), default=True)),
            back_panel_damaged=bool(parse_bool(row.get("back_panel_damaged"), default=False)),
            water_damage=bool(parse_bool(row.get("water_damage"), default=False)),
            board_fault=parse_bool(row.get("board_fault"), default=None),
            weight_g=weight,
        )


class PriceList:
    """Local part prices by tier, loaded from the price_list sheet."""

    def __init__(self, frame: pd.DataFrame):
        missing = [c for c in PRICE_COLUMNS[:5] if c not in frame.columns]
        if missing:
            raise ValueError(f"price list is missing columns: {missing}")
        self._rows = {}
        for _, row in frame.iterrows():
            key = (str(row["tier"]).strip().lower(), str(row["part"]).strip().lower())
            self._rows[key] = {
                "new": _num(row["new_part_cost_inr"]),
                "used": _num(row["used_part_resale_inr"]),
                "labour": _num(row["labour_inr"]),
            }

    @classmethod
    def from_csv(cls, path: str | Path) -> "PriceList":
        return cls(pd.read_csv(path))

    def get(self, tier: str, part: str) -> dict:
        try:
            return self._rows[(tier, part)]
        except KeyError as exc:
            raise KeyError(f"price list has no row for tier={tier!r}, part={part!r}") from exc

    def scaled(self, new: float = 1.0, used: float = 1.0, labour: float = 1.0) -> "PriceList":
        """Copy with every price of one kind multiplied (for sensitivity analysis)."""
        copy = PriceList.__new__(PriceList)
        factors = {"new": new, "used": used, "labour": labour}
        copy._rows = {k: {f: (None if v[f] is None else v[f] * factors[f]) for f in v} for k, v in self._rows.items()}
        return copy

    def missing_values(self) -> list[tuple[str, str]]:
        return [k for k, v in self._rows.items() if any(x is None for x in v.values())]


def _num(value):
    if value is None or (isinstance(value, float) and pd.isna(value)) or value == "":
        return None
    return float(str(value).replace(",", ""))


def load_devices(path: str | Path, require_consent: bool = True) -> pd.DataFrame:
    """Load device records exported from the sheet and drop empty rows."""
    frame = pd.read_csv(path)
    missing = [c for c in INPUT_COLUMNS if c not in frame.columns]
    if missing:
        raise ValueError(f"device file is missing columns: {missing}")
    frame = frame.dropna(subset=["model", "working_used_price_inr"])
    if require_consent and "consent_given" in frame.columns:
        frame = frame[frame["consent_given"].map(lambda v: parse_bool(v, default=False))]
    return frame.reset_index(drop=True)
