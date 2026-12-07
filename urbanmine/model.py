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
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from .schema import ROUTES, Device, PriceList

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


def route_values(d: Device, prices: PriceList, params: dict, rng=None, n: int = 1) -> dict:
    """Net value of each route. With ``rng``, returns arrays of ``n`` draws."""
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
            row = prices.get(tier, part)
            cost = cost + (row["new"] + row["labour"]) * _draws(n, ps, rng)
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
        used = prices.get(tier, part)["used"]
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

    def point_values(self) -> dict[str, float | None]:
        return {r: e.point for r, e in self.estimates.items()}


def recommend(d: Device, prices: PriceList, params: dict) -> Recommendation:
    _check_prices(d, prices, params)
    point = route_values(d, prices, params)

    unc = params["uncertainty"]
    n = unc["n_samples"]
    rng = np.random.default_rng(unc["seed"])
    sims = route_values(d, prices, params, rng=rng, n=n)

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
    rec = Recommendation(best, conf, conf < params["min_confidence"], estimates)
    rec.explanation = explain(d, prices, params, rec)
    return rec


def explain(d: Device, prices: PriceList, params: dict, rec: Recommendation) -> list[str]:
    lines = []
    faults = repair_faults(d, params)
    if not repair_feasible(d):
        lines.append("Repair excluded: confirmed board fault is not repairable at shop level.")
    elif faults:
        cost = sum(prices.get(d.tier, f)["new"] + prices.get(d.tier, f)["labour"] for f in faults)
        p = repair_success_probability(d, faults, params)
        lines.append(
            f"Repair needs {', '.join(faults)} (parts + labour INR {cost:,.0f}); "
            f"estimated success chance {p:.0%}."
        )
    else:
        lines.append("Repair not applicable: no faults found, so the phone sells as working (see as-is).")
    cond = asis_conditions(d, params)
    if cond:
        lines.append(f"As-is price reduced for: {', '.join(cond)}.")
    harvest = harvestable_parts(d, params)
    if harvest:
        lines.append(f"Recoverable parts: {', '.join(harvest)}.")
    lines.append(f"Recycling value based on {d.weight_g:.0f} g at INR {params['recycle_rate_inr_per_kg']}/kg.")
    if rec.uncertain:
        lines.append(
            f"Low confidence: {rec.best} wins in only {rec.confidence:.0%} of simulations. "
            "Ask a technician before acting."
        )
    return lines


def _check_prices(d: Device, prices: PriceList, params: dict) -> None:
    needed = set(repair_faults(d, params)) | set(harvestable_parts(d, params))
    for part in needed:
        row = prices.get(d.tier, part)
        if any(v is None for v in row.values()):
            raise ValueError(
                f"price list row tier={d.tier}, part={part} has blank values; fill it from local quotes"
            )
