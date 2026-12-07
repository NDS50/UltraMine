import copy
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from urbanmine import baselines  # noqa: E402
from urbanmine.metrics import accuracy, cohens_kappa, mae  # noqa: E402
from urbanmine.model import load_params, recommend, repair_faults, route_values  # noqa: E402
from urbanmine.schema import DEVICE_COLUMNS, Device, PriceList, parse_bool, tier_for  # noqa: E402

PRICES = PriceList.from_csv(ROOT / "data" / "price_list_placeholder.csv")
PARAMS = load_params()


def device(**overrides) -> Device:
    row = {
        "brand": "Test", "model": "T1", "age_months": 24, "launch_price_inr": 20000,
        "working_used_price_inr": 8000, "powers_on": "yes", "screen": "ok", "battery_health_pct": 90,
        "charging_port_ok": "yes", "camera_ok": "yes", "speaker_mic_ok": "yes",
        "back_panel_damaged": "no", "water_damage": "no", "board_fault": "no", "weight_g": 190,
    }
    row.update(overrides)
    return Device.from_row(row)


def test_template_matches_schema():
    header = pd.read_csv(ROOT / "data" / "devices_template.csv").columns.tolist()
    assert header == DEVICE_COLUMNS


def test_parse_bool_handles_sheet_values():
    assert parse_bool("yes") is True and parse_bool("TRUE") is True and parse_bool(True) is True
    assert parse_bool("no") is False and parse_bool("FALSE") is False
    assert parse_bool("unknown") is None and parse_bool(float("nan")) is None


def test_tiers():
    assert tier_for(9999) == "budget" and tier_for(20000) == "mid" and tier_for(30001) == "premium"


def test_recycle_value_is_weight_times_rate_minus_handling():
    v = route_values(device(weight_g=200), PRICES, PARAMS)["recycle"]
    assert v == pytest.approx(0.2 * PARAMS["recycle_rate_inr_per_kg"] - PARAMS["handling_cost_inr"])


def test_board_fault_makes_repair_infeasible():
    rec = recommend(device(board_fault="yes"), PRICES, PARAMS)
    assert rec.estimates["repair"].feasible is False
    assert rec.best != "repair"


def test_cracked_screen_lowers_asis_value():
    ok = route_values(device(), PRICES, PARAMS)["asis"]
    cracked = route_values(device(screen="cracked_glass"), PRICES, PARAMS)["asis"]
    assert cracked < ok


def test_cracked_screen_is_a_repair_fault_and_not_harvested():
    d = device(screen="cracked_glass")
    assert "screen" in repair_faults(d, PARAMS)
    ok_parts = route_values(device(), PRICES, PARAMS)["parts"]
    assert route_values(d, PRICES, PARAMS)["parts"] < ok_parts


def test_water_damage_lowers_repair_value():
    dry = route_values(device(screen="cracked_glass"), PRICES, PARAMS)["repair"]
    wet = route_values(device(screen="cracked_glass", water_damage="yes"), PRICES, PARAMS)["repair"]
    assert wet < dry


def test_asis_never_below_recycle():
    d = device(powers_on="no", screen="display_dead", water_damage="yes", board_fault="yes", battery_health_pct="")
    v = route_values(d, PRICES, PARAMS)
    assert v["asis"] >= v["recycle"]


def test_recommendation_ranges_are_ordered_and_probabilities_sum_to_one():
    rec = recommend(device(screen="cracked_glass"), PRICES, PARAMS)
    total = 0.0
    for e in rec.estimates.values():
        if e.feasible:
            assert e.p10 <= e.p50 <= e.p90
            total += e.p_best
    assert total == pytest.approx(1.0)


def test_simulation_is_reproducible():
    a = recommend(device(screen="cracked_glass"), PRICES, PARAMS)
    b = recommend(device(screen="cracked_glass"), PRICES, PARAMS)
    assert a.point_values() == b.point_values() and a.confidence == b.confidence


def test_blank_price_row_is_reported():
    frame = pd.read_csv(ROOT / "data" / "price_list_placeholder.csv")
    frame.loc[(frame.tier == "mid") & (frame.part == "screen"), "new_part_cost_inr"] = None
    with pytest.raises(ValueError, match="blank values"):
        recommend(device(screen="cracked_glass"), PriceList(frame), PARAMS)


def test_fifty_percent_rule():
    cheap = device(battery_health_pct=70)  # battery only
    assert baselines.fifty_percent_rule(cheap, PRICES, PARAMS) == "repair"
    costly = device(screen="display_dead", working_used_price_inr=3000)
    assert baselines.fifty_percent_rule(costly, PRICES, PARAMS) == "asis"


def test_metrics():
    t = ["repair", "asis", "parts", "asis"]
    assert accuracy(t, t) == 1.0
    assert cohens_kappa(t, t) == pytest.approx(1.0)
    assert accuracy(t, ["asis"] * 4) == 0.5
    assert cohens_kappa(t, ["asis"] * 4) == pytest.approx(0.0)
    assert mae([100, 200, None], [110, 180, 5]) == pytest.approx(15.0)


def test_calibration_does_not_touch_original_params():
    sys.path.insert(0, str(ROOT / "scripts"))
    import calibrate

    before = copy.deepcopy(PARAMS)
    calibrate.apply(PARAMS, 0.7, 0.6, 1.2)
    assert PARAMS == before


def test_repair_not_offered_when_nothing_is_broken():
    rec = recommend(device(), PRICES, PARAMS)
    assert rec.estimates["repair"].feasible is False
    assert rec.best == "asis" and not rec.uncertain


# ---- features added from the comparison projects -------------------------

def _synthetic_frame():
    return pd.read_csv(ROOT / "data" / "sample_synthetic_devices.csv")


def test_ridge_baseline_fits_and_predicts_a_route():
    from urbanmine.ml_baseline import RidgeRouteModel
    from urbanmine.schema import ROUTES

    frame = _synthetic_frame()
    model = RidgeRouteModel(alpha=3.0).fit(frame)
    d = Device.from_row(frame.iloc[0])
    assert model.predict_route(d) in ROUTES
    assert set(model.predict_values(d)) <= set(ROUTES)


def test_checkup_writes_a_row_matching_the_schema(tmp_path):
    from urbanmine.checkup import append_row, run_checkup

    answers = iter(["yes", "Acme", "A1", "30", "18000", "7000", "yes", "cracked_glass", "85",
                    "yes", "yes", "yes", "no", "no", "no", "190", "test row"])
    row = run_checkup(ask=lambda _prompt: next(answers), device_id="D001", technician_code="T1", split="dev")
    assert row["screen"] == "cracked_glass" and row["consent_given"] == "yes"
    path = tmp_path / "devices.csv"
    append_row(path, row)
    assert pd.read_csv(path).columns.tolist() == DEVICE_COLUMNS
    Device.from_row(pd.read_csv(path).iloc[0])  # the saved row loads back into the model


def test_checkup_refuses_without_consent():
    from urbanmine.checkup import run_checkup

    assert run_checkup(ask=lambda _p: "no") is None


def test_openrepair_summary_counts_phone_rows_only():
    from urbanmine.openrepair import phone_repair_outcomes

    frame = pd.DataFrame({
        "product_category": ["Mobile phone", "Smartphone", "Toaster", "Mobile phone", "Mobile phone"],
        "repair_status": ["Fixed", "Fixed", "Fixed", "End of life", "Repairable"],
    })
    out = phone_repair_outcomes(frame)
    assert out["phone_records"] == 4 and out["fixed"] == 2 and out["end_of_life"] == 1
    assert out["fixed_rate_of_decided"] == pytest.approx(2 / 3)
    with pytest.raises(ValueError):
        phone_repair_outcomes(frame, status_column="missing")


def test_recycler_directory_keeps_only_authorised_rows(tmp_path):
    from urbanmine.recyclers import RECYCLER_COLUMNS, load_recyclers, median_rate, with_recycler_rate

    rows = pd.DataFrame([
        ["A", "X", "AUTH-1", 400, "yes", "", ""],
        ["B", "X", "", 900, "no", "", ""],
        ["C", "X", "AUTH-3", 600, "yes", "", ""],
    ], columns=RECYCLER_COLUMNS)
    path = tmp_path / "r.csv"
    rows.to_csv(path, index=False)
    directory = load_recyclers(path)
    assert list(directory["name"]) == ["A", "C"]
    assert median_rate(directory) == 500
    assert with_recycler_rate(PARAMS, directory)["recycle_rate_inr_per_kg"] == 500
    assert PARAMS["recycle_rate_inr_per_kg"] != 500  # original untouched


def test_report_card_and_batch():
    from urbanmine.report import batch

    frame = _synthetic_frame().head(3)
    table, cards = batch(frame, PRICES, PARAMS)
    assert len(table) == 3 and cards.count("## ") == 3
    assert {"route", "confidence", "low_confidence"} <= set(table.columns)


# ---- statistics, splits, sensitivity, timing, inter-rater ------------------

def test_exact_tests_match_hand_values():
    from urbanmine.stats import binom_two_sided, mcnemar_exact, sign_test

    assert binom_two_sided(0, 6) == pytest.approx(2 / 64)
    assert binom_two_sided(3, 6) == 1.0
    res = mcnemar_exact(["a"] * 6, ["a"] * 6, ["b"] * 6)
    assert res["a_right_b_wrong"] == 6 and res["p_value"] == pytest.approx(2 / 64)
    st = sign_test([1, 1, 5, 2], [2, 2, 3, 2])
    assert (st["a_smaller_error"], st["b_smaller_error"], st["ties"]) == (2, 1, 1)


def test_bootstrap_interval_contains_point_estimate():
    from urbanmine.stats import agreement_ci

    truth = ["asis"] * 10 + ["repair"] * 10
    pred = ["asis"] * 15 + ["parts"] * 5
    lo, hi = agreement_ci(truth, pred)
    assert lo <= 0.5 <= hi and 0 <= lo < hi <= 1


def test_splits_are_stratified_reproducible_and_never_overwritten():
    sys.path.insert(0, str(ROOT / "scripts"))
    from assign_splits import assign

    frame = pd.DataFrame({"device_id": [f"D{i}" for i in range(12)],
                          "launch_price_inr": [9000] * 6 + [40000] * 6, "split": [""] * 12})
    a, b = assign(frame), assign(frame)
    assert a["split"].tolist() == b["split"].tolist()
    assert (a[a["launch_price_inr"] == 9000]["split"] == "test").sum() == 2
    fixed = a.copy()
    fixed.loc[0, "split"] = "dev" if a.loc[0, "split"] == "test" else "test"
    assert assign(fixed)["split"].tolist() == fixed["split"].tolist()


def test_sensitivity_reports_every_input_both_ways():
    sys.path.insert(0, str(ROOT / "scripts"))
    from sensitivity import run

    devices = [Device.from_row(r) for _, r in _synthetic_frame().head(8).iterrows()]
    table = run(devices, PRICES, PARAMS, 0.2)
    assert set(table["direction"]) == {"down", "up"} and len(table) == 2 * 10
    assert (table["route_flips"] <= 8).all()


def test_price_list_scaling_leaves_original_untouched():
    scaled = PRICES.scaled(used=2.0)
    assert scaled.get("mid", "screen")["used"] == 2 * PRICES.get("mid", "screen")["used"]
    assert scaled.get("mid", "screen")["new"] == PRICES.get("mid", "screen")["new"]


def test_timing_summary_pairs_methods():
    sys.path.insert(0, str(ROOT / "scripts"))
    from timing_summary import summarise

    frame = pd.DataFrame({"device_id": ["D1", "D1", "D2", "D2"], "operator_code": ["O1"] * 4,
                          "method": ["manual", "urbanmine", "manual", "urbanmine"], "seconds": [300, 60, 200, 80]})
    out = summarise(frame)
    assert out["paired"]["pairs"] == 2 and out["paired"]["median_saving_s"] == 180


def test_inter_rater_uses_devices_with_two_technicians():
    sys.path.insert(0, str(ROOT / "scripts"))
    from inter_rater import inter_rater

    base = _synthetic_frame().head(3).copy()
    second = base.head(2).copy()
    second["technician_code"] = "T2"
    second.loc[second.index[0], "tech_route"] = "parts"
    out = inter_rater(pd.concat([base, second], ignore_index=True))
    assert out["devices_with_two_opinions"] == 2 and out["route_agreement"] == 0.5


def test_evaluate_keeps_one_row_per_device():
    sys.path.insert(0, str(ROOT / "scripts"))
    from evaluate import primary_rows

    frame = pd.concat([_synthetic_frame().head(2)] * 2, ignore_index=True)
    assert len(primary_rows(frame)) == 2
