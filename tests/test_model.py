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


# ---------------------------------------------------------------------------
# Repair channel, model-specific prices, stale quotes, as-is survey, cards
# ---------------------------------------------------------------------------

from datetime import date  # noqa: E402

from urbanmine.asis_survey import apply_discounts, discounts  # noqa: E402
from urbanmine.schema import CHANNELS, parse_channel  # noqa: E402


def _price_rows(rows):
    cols = ["tier", "part", "new_part_cost_inr", "used_part_resale_inr", "labour_inr",
            "source_shop", "quote_date", "channel", "brand", "model"]
    base = pd.read_csv(ROOT / "data" / "price_list_placeholder.csv")
    return PriceList(pd.concat([base, pd.DataFrame(rows, columns=cols)], ignore_index=True))


def test_old_price_files_without_new_columns_still_load():
    old = pd.read_csv(ROOT / "data" / "price_list_placeholder.csv").iloc[:, :7]
    prices = PriceList(old)
    assert prices.get("mid", "screen") == PRICES.get("mid", "screen")
    assert not prices.has_model_rows


def test_parse_channel_accepts_aliases_and_rejects_unknown():
    assert parse_channel("") == "local"
    assert parse_channel("Service Center") == "service_centre"
    assert parse_channel("third-party") == "third_party"
    assert set(CHANNELS) == {"local", "service_centre", "third_party"}
    with pytest.raises(ValueError):
        parse_channel("online")


def test_channel_changes_repair_cost_and_can_flip_the_route():
    prices = _price_rows([
        ["mid", "screen", 3612, None, 0, "official", "2026-12-08", "service_centre", "Xiaomi", "Redmi Note 13 5G"],
        ["mid", "screen", 5899, None, 0, "chain", "2026-12-08", "third_party", "Xiaomi", "Redmi Note 13 5G"],
    ])
    params = copy.deepcopy(PARAMS)
    params["asis_discount"]["cracked_glass"] = 0.5
    d = device(brand="Xiaomi", model="Redmi Note 13 5G", launch_price_inr=17999,
               working_used_price_inr=12800, screen="cracked_glass", battery_health_pct=88, weight_g=175)
    sc = route_values(d, prices, params, channel="service_centre")["repair"]
    tp = route_values(d, prices, params, channel="third_party")["repair"]
    assert sc - tp == pytest.approx(5899 - 3612)
    assert recommend(d, prices, params, channel="service_centre").best == "repair"
    assert recommend(d, prices, params, channel="third_party").best == "asis"


def test_device_channel_is_used_by_default_and_can_be_overridden():
    prices = _price_rows([["mid", "screen", 100, None, 0, "x", "2026-12-08", "third_party", "", ""]])
    d = device(screen="cracked_glass", repair_channel="third_party")
    assert d.repair_channel == "third_party"
    assert recommend(d, prices, PARAMS).channel == "third_party"
    assert recommend(d, prices, PARAMS, channel="local").channel == "local"
    with pytest.raises(ValueError):
        recommend(d, prices, PARAMS, channel="online")


def test_missing_channel_price_falls_back_to_local_with_a_warning():
    d = device(screen="cracked_glass")
    rec = recommend(d, PRICES, PARAMS, channel="service_centre")
    local = recommend(d, PRICES, PARAMS, channel="local")
    assert rec.estimates["repair"].p50 == pytest.approx(local.estimates["repair"].p50)
    assert any("local shop price used instead" in w for w in rec.warnings)


def test_incomplete_model_row_is_skipped_for_the_route_that_needs_the_blank():
    # labour blank: repair falls back; used price blank does not matter for a repair
    prices = _price_rows([["mid", "screen", 3000, None, None, "official", "2026-12-08",
                           "service_centre", "Test", "T1"]])
    row = prices.lookup("mid", "screen", "service_centre", "Test", "T1", need=("new", "labour"))
    assert (row.channel, row.level) == ("local", "tier")
    prices = _price_rows([["mid", "screen", 3000, None, 400, "official", "2026-12-08",
                           "service_centre", "Test", "T1"]])
    row = prices.lookup("mid", "screen", "service_centre", "Test", "T1", need=("new", "labour"))
    assert (row.channel, row.level, row.new) == ("service_centre", "model", 3000)


def test_model_row_matches_when_brand_is_typed_into_the_model_field():
    prices = _price_rows([["mid", "screen", 999, 400, 100, "s", "2026-12-08", "local", "Xiaomi", "Redmi Note 13 5G"]])
    row = prices.lookup("mid", "screen", "local", "", "xiaomi redmi-note 13 5g")
    assert row.level == "model" and row.new == 999


def test_stale_and_undated_quotes_are_flagged_but_numbers_do_not_change():
    d = device(screen="cracked_glass")
    dated = _price_rows([["mid", "screen", 2800, 1000, 400, "s", "2026-01-01", "local", "", ""]])
    rec_old = recommend(d, dated, PARAMS, today=date(2026, 12, 8))
    rec_new = recommend(d, dated, PARAMS, today=date(2026, 2, 1))
    assert any("older than 180 days" in w and "screen" in w for w in rec_old.warnings)
    assert not any("older than" in w for w in rec_new.warnings)
    assert rec_old.estimates["repair"].p50 == rec_new.estimates["repair"].p50
    assert any("no quote date" in w for w in recommend(d, PRICES, PARAMS).warnings)
    assert any(line.startswith("Price note:") for line in rec_old.explanation)


def test_sensitivity_scaling_also_scales_model_rows():
    prices = _price_rows([["mid", "screen", 1000, 500, 200, "s", "2026-12-08", "local", "Test", "T1"]])
    scaled = prices.scaled(new=1.2)
    assert scaled.lookup("mid", "screen", "local", "Test", "T1").new == pytest.approx(1200)
    assert prices.lookup("mid", "screen", "local", "Test", "T1").new == 1000


def test_asis_survey_medians_replace_placeholders_only_with_enough_answers():
    survey = pd.DataFrame({
        "condition": ["cracked_glass"] * 3 + ["camera"],
        "working_offer_inr": [10000, 8000, 12000, 9000],
        "faulty_offer_inr": [5000, 4400, 6000, 8000],
    })
    measured = discounts(survey, known=set(PARAMS["asis_discount"]))
    assert measured["cracked_glass"]["median"] == pytest.approx(0.5)
    assert measured["cracked_glass"]["used"] and not measured["camera"]["used"]
    fitted = apply_discounts(PARAMS, measured)
    assert fitted["asis_discount"]["cracked_glass"] == pytest.approx(0.5)
    assert fitted["asis_discount"]["camera"] == PARAMS["asis_discount"]["camera"]
    assert PARAMS["asis_discount"]["cracked_glass"] == 0.25  # original untouched


def test_scenario_cards_print_without_answers_and_merge_to_device_rows(tmp_path):
    sys.path.insert(0, str(ROOT / "scripts"))
    import make_cards

    cards = pd.read_csv(ROOT / "data" / "scenario_cards.csv")
    assert len(cards) == 20 and cards["card_id"].is_unique
    page = make_cards.card_html(cards.iloc[0])
    assert "Front glass cracked" in page and "urbanmine" not in page.lower()
    rating = pd.DataFrame({"card_id": ["C01", "C01"], "technician_code": ["T1", "T2"],
                           "tech_route": ["repair", "asis"], "tech_value_repair_inr": [7000, 6000],
                           "tech_value_asis_inr": [6000, 6500], "tech_value_parts_inr": [2500, 2000],
                           "tech_value_recycle_inr": [50, 50], "notes": ["", ""]})
    rows = make_cards.merge(cards, [rating])
    assert rows.columns.tolist() == DEVICE_COLUMNS
    assert set(rows["case_type"]) == {"scenario_card"} and set(rows["repair_channel"]) == {"service_centre"}
    assert rows["device_id"].tolist() == ["C01", "C01"]


def test_evaluate_reports_real_phones_and_cards_separately():
    sys.path.insert(0, str(ROOT / "scripts"))
    import evaluate

    frame = pd.read_csv(ROOT / "data" / "sample_synthetic_devices.csv")
    frame = evaluate.primary_rows(frame)
    frame["case_type"] = ["scenario_card" if i % 2 else "real_phone" for i in range(len(frame))]
    parts = evaluate.by_case_type(frame, PRICES, PARAMS)
    assert set(parts) == {"real_phone", "scenario_card"}
    assert all("urbanmine" in v or "skipped" in v for v in parts.values())
    assert evaluate.by_case_type(frame.assign(case_type=""), PRICES, PARAMS) == {}
