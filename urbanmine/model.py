"""Cost-aware recovery-route model for used phones.

For one device the model estimates the net value (INR) of four routes:

    repair   - repair the faults, then sell as a working used phone
    asis     - sell the phone in its current condition
    parts    - dismantle and sell the working parts
    recycle  - hand over to an authorised recycler by weight

Net value = expected proceeds - parts - labour - handling.

Every price and probability is uncertain, so the model also runs a Monte
Carlo simulation: each input is drawn from a range around its point value,
the four routes are recomputed, and we report the 10th, 50th and 90th
percentiles and how often each route comes out best.
"""

from __future__ import annotations

import json
from datetime import date
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from .schema import (CHANNEL_LABELS, CHANNELS, CONDITION_LABELS, PART_LABELS, ROUTE_LABELS, ROUTES, Device,
                     PriceList, PriceRow)

REPAIR_NEED = ("new", "labour")  # price fields a repair needs
PARTS_NEED = ("used",)  # price field the parts route needs

DEFAULT_PARAMS = Path(__file__).resolve().parent.parent / "config" / "params.json"


def load_params(path: str | Path = DEFAULT_PARAMS) -> dict:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


# --------------------------------------------------------------------------
# Fault analysis
# --------------------------------------------------------------------------

def repair_faults(d: Device, params: dict) -> list[str]:
    """Parts that need replacing for the phone to work as a used phone."""
    faults = []
    if d.screen != "ok":
        faults.append("screen")
    worn = d.battery_health_pct is not None and d.battery_health_pct < params["battery_replace_below_pct"]
    if worn or (not d.powers_on and d.board_fault is not True):
        faults.append("battery")
    if not d.charging_port_ok:
        faults.append("charging_port")
    if d.back_panel_damaged:
        faults.append("back_panel")
    if not d.camera_ok:
        faults.append("camera")
    if not d.speaker_mic_ok:
        faults.append("speaker_mic")
    return faults


def repair_feasible(d: Device) -> bool:
    """A confirmed board fault is treated as not repairable at shop level."""
    return d.board_fault is not True


def repair_success_probability(d: Device, faults: list[str], params: dict) -> float:
    rs = params["repair_success"]
    p = 1.0
    for part in faults:
        p *= rs[part]
    if not d.powers_on and d.board_fault is None:
        p *= rs["no_power_unknown_cause"]
    if d.water_damage:
        p *= rs["water_damage_factor"]
    return p


def asis_conditions(d: Device, params: dict) -> list[str]:
    """Conditions that reduce the as-is sale price."""
    cond = []
    if d.screen in ("cracked_glass", "display_dead"):
        cond.append(d.screen)
    if d.battery_health_pct is not None and d.battery_health_pct < params["battery_replace_below_pct"]:
        cond.append("battery_worn")
    if not d.powers_on:
        cond.append("no_power")
    if not d.charging_port_ok:
        cond.append("charging_port")
    if not d.camera_ok:
        cond.append("camera")
    if not d.speaker_mic_ok:
        cond.append("speaker_mic")
    if d.back_panel_damaged:
        cond.append("back_panel")
    if d.water_damage:
        cond.append("water_damage")
    if d.board_fault is True:
        cond.append("board_fault")
    return cond


def harvestable_parts(d: Device, params: dict) -> dict[str, float]:
    """Parts worth recovering, with the share expected to test good."""
    base = params["parts_yield"]
    if d.water_damage:
        base *= params["water_damage_parts_yield"]
    untested = params["untested_parts_yield"]
    parts: dict[str, float] = {}
    if d.screen == "ok":
        parts["screen"] = base if d.powers_on else base * untested
    if d.powers_on and d.battery_health_pct is not None and d.battery_health_pct >= params["battery_replace_below_pct"]:
        parts["battery"] = base
    if d.charging_port_ok:
        parts["charging_port"] = base if d.powers_on else base * untested
    if not d.back_panel_damaged:
        parts["back_panel"] = base
    if d.camera_ok:
        parts["camera"] = base if d.powers_on else base * untested
    if d.speaker_mic_ok:
        parts["speaker_mic"] = base if d.powers_on else base * untested
    if d.powers_on and d.board_fault is not True and not d.water_damage:
        parts["board"] = base
    return parts


# --------------------------------------------------------------------------
# Route values. Each function works on scalars (point estimate) and on
# numpy arrays of multipliers (Monte Carlo) with the same arithmetic.
# --------------------------------------------------------------------------

def _draws(n: int, spread: float, rng: np.random.Generator | None):
    if rng is None:
        return 1.0
    return rng.uniform(1.0 - spread, 1.0 + spread, size=n)


def route_values(d: Device, prices: PriceList, params: dict, rng=None, n: int = 1,
                 channel: str | None = None) -> dict:
    """Net value of each route. With ``rng``, returns arrays of ``n`` draws.

    ``channel`` sets who does the repair; by default the device's own
    ``repair_channel``. Used-part prices for the parts route always come
    from local shops, because that is where harvested parts are sold.
    """
    channel = channel or d.repair_channel
    unc = params["uncertainty"]
    ps, pp = unc["price_spread"], unc["prob_spread"]
    tier = d.tier

    working = d.working_used_price_inr * _draws(n, ps, rng)
    handling = params["handling_cost_inr"] * _draws(n, ps, rng)
    rate = params["recycle_rate_inr_per_kg"] * _draws(n, ps, rng)
    recycle = d.weight_g / 1000.0 * rate - handling

    # Repair and resell
    faults = repair_faults(d, params)
    if repair_feasible(d) and faults:
        cost = 0.0
        for part in faults:
            row = prices.lookup(tier, part, channel, d.brand, d.model, need=REPAIR_NEED)
            cost = cost + (row.new + row.labour) * _draws(n, ps, rng)
        p = repair_success_probability(d, faults, params)
        if rng is not None:
            p = np.clip(p + rng.uniform(-pp, pp, size=n), 0.0, 1.0)
        success_value = working * params["repaired_value_factor"]
        repair = p * success_value + (1 - p) * np.maximum(recycle, 0) - cost - handling
    else:
        repair = None

    # Sell as-is
    keep = 1.0
    for c in asis_conditions(d, params):
        disc = params["asis_discount"][c]
        if rng is not None:
            disc = np.clip(disc * _draws(n, pp * 2, rng), 0.0, 0.95)
        keep = keep * (1.0 - disc)
    asis = np.maximum(working * keep - handling, recycle)

    # Parts recovery
    gross = 0.0
    for part, yld in harvestable_parts(d, params).items():
        used = prices.lookup(tier, part, "local", d.brand, d.model, need=PARTS_NEED).used
        gross = gross + used * yld * _draws(n, ps, rng)
    labour = params["dismantling_labour_inr"] * _draws(n, ps, rng)
    parts = gross - labour - handling

    return {"repair": repair, "asis": asis, "parts": parts, "recycle": recycle}


# --------------------------------------------------------------------------
# Public API
# --------------------------------------------------------------------------

@dataclass
class RouteEstimate:
    route: str
    feasible: bool
    point: float | None
    p10: float | None
    p50: float | None
    p90: float | None
    p_best: float


@dataclass
class Recommendation:
    best: str
    confidence: float
    uncertain: bool
    estimates: dict[str, RouteEstimate]
    explanation: list[str] = field(default_factory=list)
    channel: str = "local"
    warnings: list[str] = field(default_factory=list)

    def point_values(self) -> dict[str, float | None]:
        return {r: e.point for r, e in self.estimates.items()}


def recommend(d: Device, prices: PriceList, params: dict, channel: str | None = None,
              today: date | None = None) -> Recommendation:
    """Best route for one device.

    ``channel`` overrides the device's repair channel. ``today`` is the date
    used for the stale-price check (defaults to the real date).
    """
    channel = channel or d.repair_channel
    if channel not in CHANNELS:
        raise ValueError(f"channel must be one of {CHANNELS}, got {channel!r}")
    used_rows = _check_prices(d, prices, params, channel)
    point = route_values(d, prices, params, channel=channel)

    unc = params["uncertainty"]
    n = unc["n_samples"]
    rng = np.random.default_rng(unc["seed"])
    sims = route_values(d, prices, params, rng=rng, n=n, channel=channel)

    feasible = [r for r in ROUTES if sims[r] is not None]
    stack = np.vstack([np.broadcast_to(sims[r], (n,)) for r in feasible])
    winners = np.argmax(stack, axis=0)
    p_best = {r: float(np.mean(winners == i)) for i, r in enumerate(feasible)}

    estimates = {}
    for r in ROUTES:
        if sims[r] is None:
            estimates[r] = RouteEstimate(r, False, None, None, None, None, 0.0)
            continue
        arr = np.broadcast_to(sims[r], (n,))
        estimates[r] = RouteEstimate(
            r,
            True,
            float(point[r]),
            float(np.percentile(arr, 10)),
            float(np.percentile(arr, 50)),
            float(np.percentile(arr, 90)),
            p_best[r],
        )

    best = max(feasible, key=lambda r: estimates[r].p50)
    conf = estimates[best].p_best
    rec = Recommendation(best, conf, conf < params["min_confidence"], estimates, channel=channel)
    rec.warnings = price_warnings(used_rows, channel, prices, params, today)
    rec.explanation = explain(d, prices, params, rec)
    return rec


def inr(value: float) -> str:
    """Rupees in Indian grouping, no decimals: ₹3,612, ₹1,20,000, −₹6."""
    n = round(value)
    digits = str(abs(n))
    if len(digits) > 3:
        head, groups = digits[:-3], []
        while len(head) > 2:
            groups.insert(0, head[-2:])
            head = head[:-2]
        digits = ",".join(([head] if head else []) + groups + [digits[-3:]])
    return ("−₹" if n < 0 else "₹") + digits


def _names(keys, labels: dict) -> str:
    return ", ".join(labels.get(k, k.replace("_", " ")) for k in keys)


def explain(d: Device, prices: PriceList, params: dict, rec: Recommendation) -> list[str]:
    """Plain sentences for the "why" list. Names the channel whose prices were actually used."""
    lines = []
    faults = repair_faults(d, params)
    if not repair_feasible(d):
        lines.append("Repair excluded: confirmed board fault is not repairable at shop level.")
    elif faults:
        rows = [prices.lookup(d.tier, f, rec.channel, d.brand, d.model, need=REPAIR_NEED) for f in faults]
        cost = sum(r.new + r.labour for r in rows)
        p = repair_success_probability(d, faults, params)
        used = {r.channel for r in rows}
        if used == {rec.channel}:
            where = f"at {CHANNEL_LABELS[rec.channel].lower()} prices"
        else:
            where = (f"using local repair shop prices for part of it, because no "
                     f"{CHANNEL_LABELS[rec.channel].lower()} price is on file")
        lines.append(
            f"Repair needs {_names(faults, PART_LABELS)}: parts and labour {inr(cost)}, {where}. "
            f"Chance the repair works: {p:.0%}."
        )
    else:
        lines.append("Repair not applicable: no faults found, so the phone sells as working (see as-is).")
    cond = asis_conditions(d, params)
    if cond:
        lines.append(f"Selling as-is, buyers knock money off for: {_names(cond, CONDITION_LABELS)}.")
    harvest = harvestable_parts(d, params)
    if harvest:
        lines.append(f"Parts that still work and can be sold: {_names(harvest, PART_LABELS)}.")
    lines.append(f"Recycling is paid by weight: {d.weight_g:.0f} g at {inr(params['recycle_rate_inr_per_kg'])}/kg.")
    if rec.uncertain:
        lines.append(
            f"Low confidence: {ROUTE_LABELS[rec.best].lower()} wins in only {rec.confidence:.0%} of simulations. "
            "Ask a technician before acting."
        )
    lines.extend(f"Price note: {w}" for w in rec.warnings)
    return lines


def _check_prices(d: Device, prices: PriceList, params: dict, channel: str = "local") -> dict:
    """Resolve every price the device needs; fail clearly on blanks.

    Returns {(purpose, part): PriceRow} so warnings can say where each price came from.
    """
    rows: dict[tuple[str, str], PriceRow] = {}
    for part in repair_faults(d, params) if repair_feasible(d) else []:
        rows[("repair", part)] = prices.lookup(d.tier, part, channel, d.brand, d.model, need=REPAIR_NEED)
    for part in harvestable_parts(d, params):
        rows[("parts", part)] = prices.lookup(d.tier, part, "local", d.brand, d.model, need=PARTS_NEED)
    for (purpose, part), row in rows.items():
        if not row.complete(REPAIR_NEED if purpose == "repair" else PARTS_NEED):
            raise ValueError(
                f"price list row tier={d.tier}, part={part} has blank values; fill it from local quotes"
            )
    return rows


def price_warnings(rows: dict, channel: str, prices: PriceList, params: dict,
                   today: date | None = None) -> list[str]:
    """Plain-language notes about fallbacks and old or undated quotes.

    These never change the numbers; they tell the user how far to trust them.
    """
    today = today or date.today()
    max_age = params.get("stale_after_days", 180)
    notes = []
    other_channel = sorted({p for (purpose, p), r in rows.items() if purpose == "repair" and r.channel != channel})
    if other_channel:
        notes.append(f"no {CHANNEL_LABELS[channel].lower()} price for {_names(other_channel, PART_LABELS)}; "
                     "local shop price used instead.")
    if prices.has_model_rows:
        tier_only = sorted({p for (purpose, p), r in rows.items() if purpose == "repair" and r.level == "tier"})
        if tier_only:
            notes.append(f"no price for this exact model for {_names(tier_only, PART_LABELS)}; tier average used.")
    undated, old = set(), set()
    for (_, part), r in rows.items():
        when = _parse_date(r.quote_date)
        if when is None:
            undated.add(part)
        elif (today - when).days > max_age:
            old.add(part)
    if undated:
        notes.append(f"no quote date for {_names(sorted(undated), PART_LABELS)}.")
    if old:
        notes.append(f"quotes older than {max_age} days for {_names(sorted(old), PART_LABELS)}; refresh them.")
    return notes


def _parse_date(text: str) -> date | None:
    if not text:
        return None
    try:
        return date.fromisoformat(str(text)[:10])
    except ValueError:
        return None
