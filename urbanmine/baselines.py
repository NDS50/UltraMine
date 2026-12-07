"""Baselines that UrbanMine is compared against.

B1 - Fifty-percent rule: repair if the repair bill is at most half of the
     price of a comparable working used phone, otherwise sell as-is. This
     is the rule of thumb published by used-phone marketplaces.

B2 - Questionnaire depreciation price: a buyback-style quote from launch
     price, age and fixed deductions for each defect. It always routes the
     phone to as-is sale, which is what a buyback platform does.
"""

from __future__ import annotations

from .model import asis_conditions, repair_faults, repair_feasible
from .schema import Device, PriceList

# Fixed deductions used by B2. Deliberately simple: B2 stands for a
# one-size questionnaire, not for any specific company's pricing.
B2_DEDUCTIONS = {
    "cracked_glass": 0.30,
    "display_dead": 0.50,
    "battery_worn": 0.10,
    "no_power": 0.60,
    "charging_port": 0.15,
    "camera": 0.15,
    "speaker_mic": 0.10,
    "back_panel": 0.10,
    "water_damage": 0.60,
    "board_fault": 0.80,
}


def fifty_percent_rule(d: Device, prices: PriceList, params: dict) -> str:
    if not d.powers_on and d.board_fault is True:
        return "recycle"
    if not repair_feasible(d):
        return "asis"
    faults = repair_faults(d, params)
    if not faults:
        return "asis"
    cost = sum(prices.get(d.tier, f)["new"] + prices.get(d.tier, f)["labour"] for f in faults)
    return "repair" if cost <= 0.5 * d.working_used_price_inr else "asis"


def questionnaire_price(d: Device, params: dict) -> float:
    years = d.age_months / 12.0
    value = d.launch_price_inr * 0.70 * (0.80 ** max(years - 1.0, 0.0)) if years >= 1 else d.launch_price_inr * 0.80
    for c in asis_conditions(d, params):
        value *= 1.0 - B2_DEDUCTIONS[c]
    return max(value, 0.0)


def questionnaire_route(d: Device, params: dict) -> str:
    return "asis"
