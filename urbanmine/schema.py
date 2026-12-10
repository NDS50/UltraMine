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
    "repair_channel",
    "case_type",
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
    "channel",
    "brand",
    "model",
]

PARTS = ("screen", "battery", "charging_port", "back_panel", "camera", "speaker_mic", "board")
PART_LABELS = {
    "screen": "screen", "battery": "battery", "charging_port": "charging port", "back_panel": "back panel",
    "camera": "camera", "speaker_mic": "speaker and mic", "board": "main board",
}
# Faults that lower the as-is price (keys of params["asis_discount"]).
CONDITION_LABELS = {
    "cracked_glass": "cracked glass", "display_dead": "dead display", "battery_worn": "worn battery",
    "no_power": "does not power on", "charging_port": "faulty charging port", "camera": "faulty camera",
    "speaker_mic": "faulty speaker or mic", "back_panel": "damaged back panel", "water_damage": "water damage",
    "board_fault": "board fault",
}
TIERS = ("budget", "mid", "premium")
SCREEN_STATES = ("ok", "cracked_glass", "display_dead")

# Who does the repair. Prices differ a lot between them (see docs/03_METHODOLOGY.md).
CHANNELS = ("local", "service_centre", "third_party")
CHANNEL_LABELS = {
    "local": "Local repair shop",
    "service_centre": "Brand service centre",
    "third_party": "Third-party repair chain",
}
# A device record is either a phone seen in person or a written scenario card.
CASE_TYPES = ("real_phone", "scenario_card")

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


def model_key(brand: str, model: str = "") -> str:
    """Normalised "brand model" text used to match price rows to devices."""
    text = f"{brand or ''} {model or ''}".lower()
    return " ".join(text.replace("-", " ").split())


def parse_channel(value) -> str:
    """Repair channel from a sheet value; blank means a local shop."""
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return "local"
    text = str(value).strip().lower().replace(" ", "_").replace("-", "_")
    if text in ("", "nan"):
        return "local"
    aliases = {"service_center": "service_centre", "brand": "service_centre", "official": "service_centre",
               "thirdparty": "third_party", "chain": "third_party", "shop": "local"}
    text = aliases.get(text, text)
    if text not in CHANNELS:
        raise ValueError(f"repair_channel must be one of {CHANNELS}, got {value!r}")
    return text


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
    repair_channel: str = "local"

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
            repair_channel=parse_channel(row.get("repair_channel")),
        )


@dataclass(frozen=True)
class PriceRow:
    """One resolved price with where it came from."""

    new: float | None
    used: float | None
    labour: float | None
    channel: str
    level: str  # "model" if the row names this phone's model, else "tier"
    source_shop: str
    quote_date: str

    def prices(self) -> dict:
        return {"new": self.new, "used": self.used, "labour": self.labour}

    def complete(self, need: tuple[str, ...] = ("new", "used", "labour")) -> bool:
        return all(self.prices()[f] is not None for f in need)


class PriceList:
    """Part prices loaded from the price_list sheet.

    Each row is for one tier (budget, mid, premium) or, when the brand and
    model columns are filled, for one phone model. The optional channel
    column says who charges that price: a local shop (default), the brand
    service centre or a third-party chain. Old files with only the first
    seven columns still load: every row is then a local tier row.
    """

    def __init__(self, frame: pd.DataFrame):
        missing = [c for c in PRICE_COLUMNS[:5] if c not in frame.columns]
        if missing:
            raise ValueError(f"price list is missing columns: {missing}")
        self._tier: dict[tuple[str, str, str], dict] = {}
        self._model: dict[tuple[str, str, str], dict] = {}
        for _, row in frame.iterrows():
            channel = parse_channel(row.get("channel"))
            part = str(row["part"]).strip().lower()
            entry = {
                "new": _num(row["new_part_cost_inr"]),
                "used": _num(row["used_part_resale_inr"]),
                "labour": _num(row["labour_inr"]),
                "source_shop": _text(row.get("source_shop")),
                "quote_date": _text(row.get("quote_date")),
            }
            key = model_key(_text(row.get("brand")), _text(row.get("model")))
            if key:
                self._model[(channel, key, part)] = entry
            else:
                self._tier[(channel, str(row["tier"]).strip().lower(), part)] = entry

    @classmethod
    def from_csv(cls, path: str | Path) -> "PriceList":
        return cls(pd.read_csv(path))

    @property
    def has_model_rows(self) -> bool:
        return bool(self._model)

    def get(self, tier: str, part: str) -> dict:
        """Local-shop tier price (new, used, labour). Kept for older callers."""
        try:
            e = self._tier[("local", tier, part)]
        except KeyError as exc:
            raise KeyError(f"price list has no row for tier={tier!r}, part={part!r}") from exc
        return {"new": e["new"], "used": e["used"], "labour": e["labour"]}

    def lookup(self, tier: str, part: str, channel: str = "local", brand: str = "", model: str = "",
               need: tuple[str, ...] = ("new", "used", "labour")) -> PriceRow:
        """Best available price for one part.

        Order tried: this channel and model, this channel and tier, then the
        same two for a local shop. Rows with a blank in any ``need`` field are
        skipped unless nothing else exists, so the caller can report the blank.
        Repairs need ("new", "labour"); the parts route needs ("used",).
        """
        keys = {model_key(brand, model), model_key("", model)} - {""}
        order = []
        for ch in dict.fromkeys([channel, "local"]):
            order += [(self._model, (ch, k, part), ch, "model") for k in keys]
            order.append((self._tier, (ch, tier, part), ch, "tier"))
        found = []
        for table, key, ch, level in order:
            e = table.get(key)
            if e is None:
                continue
            row = PriceRow(e["new"], e["used"], e["labour"], ch, level, e["source_shop"], e["quote_date"])
            if row.complete(need):
                return row
            found.append(row)
        if found:
            return found[0]
        raise KeyError(f"price list has no row for tier={tier!r}, part={part!r}")

    def scaled(self, new: float = 1.0, used: float = 1.0, labour: float = 1.0) -> "PriceList":
        """Copy with every price of one kind multiplied (for sensitivity analysis)."""
        copy = PriceList.__new__(PriceList)
        factors = {"new": new, "used": used, "labour": labour}

        def scale(table):
            return {k: {f: (v[f] * factors[f] if f in factors and v[f] is not None else v[f]) for f in v}
                    for k, v in table.items()}

        copy._tier = scale(self._tier)
        copy._model = scale(self._model)
        return copy

    def missing_values(self) -> list[tuple[str, str]]:
        return [(k[1], k[2]) for k, v in self._tier.items()
                if k[0] == "local" and any(v[f] is None for f in ("new", "used", "labour"))]


def _text(value) -> str:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return ""
    return str(value).strip()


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
