"""Tests for the web app (server.py and web/): it runs offline, shows only model values and keeps the brief's rules.

These drive the FastAPI app in-process. They check behaviour and the rules in docs/FRONTEND_GUIDE.md, not looks.
"""

import re
import sys
import warnings
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

pytest.importorskip("fastapi")
with warnings.catch_warnings():
    warnings.simplefilter("ignore")  # starlette's test client warns about its httpx backend
    from fastapi.testclient import TestClient

import server  # noqa: E402
from ui.render import inr  # noqa: E402
from urbanmine import recommend  # noqa: E402

WEB_FILES = [p for p in (ROOT / "web").rglob("*") if p.suffix in {".html", ".css", ".js"}]


@pytest.fixture(scope="module")
def client():
    return TestClient(server.app)


@pytest.fixture(scope="module")
def cases(client):
    return {c["id"]: c["phone"] for c in client.get("/api/bootstrap").json()["cases"]}


def recommend_for(client, phone, **discounts):
    response = client.post("/api/recommend", json={**phone, "discounts": discounts})
    assert response.status_code == 200, response.text
    return response.json()


def test_page_fills_every_text_key_and_labels_placeholder_prices(client):
    for path in ("/", "/design-system"):
        response = client.get(path)
        assert response.status_code == 200
        assert not re.search(r"\{\{.*?\}\}", response.text), "a {{key}} was left unfilled"
    page = client.get("/").text
    assert "<title>UrbanMine</title>" in page
    assert 'class="banner"' in page  # data/price_list.csv isn't in the repo, so placeholders are in use


def test_banner_disappears_with_the_real_price_list(client, monkeypatch, tmp_path):
    real = tmp_path / "price_list.csv"
    pd.concat([pd.read_csv(server.PLACEHOLDER_PRICES), pd.read_csv(server.REFERENCE_PRICES)]).to_csv(real, index=False)
    monkeypatch.setattr(server, "REAL_PRICES", real)
    assert 'class="banner"' not in client.get("/").text
    assert client.get("/api/bootstrap").json()["placeholder"] is False


def test_nothing_loads_from_another_host():
    for path in WEB_FILES:
        found = re.findall(r"(?:https?:)?//[a-z0-9.-]+\.[a-z]{2,}", path.read_text(encoding="utf-8"), re.I)
        assert not [u for u in found if "w3.org" not in u], f"{path.name} reaches outside: {found}"


def test_page_is_served_with_a_self_only_policy(client):
    policy = client.get("/").headers["content-security-policy"]
    assert "default-src 'self'" in policy and "connect-src 'self'" in policy


def test_no_names_or_ai_wording_on_screen(client):
    from ui.text import T

    screen = " ".join([client.get("/").text, *[str(v) for v in T.values()], *[p.read_text(encoding="utf-8") for p in WEB_FILES]])
    assert not re.search(r"\bAI\b|AI-powered|\bsmart\b|intelligen", screen), "the brief bans AI, smart and intelligent"
    assert not re.search(r"UltraMine|ReValtrix", screen), "UrbanMine is the only name on screen"


def test_every_value_matches_recommend(client, cases):
    phone = cases["iphone_cracked"]
    body = recommend_for(client, phone)
    w = server.world()
    rec = recommend(server.device_of(server.Phone(**phone)), w.prices, w.params)
    assert body["answer"]["best"] == rec.best
    assert body["answer"]["likely_inr"] == inr(rec.estimates[rec.best].p50)
    for row in body["answer"]["routes"]:
        e = rec.estimates[row["key"]]
        assert row["feasible"] == e.feasible
        if e.feasible:
            assert (row["low_inr"], row["likely_inr"], row["high_inr"]) == (inr(e.p10), inr(e.p50), inr(e.p90))


def test_money_is_indian_rupees_without_decimals(client, cases):
    body = recommend_for(client, cases["iphone_cracked"])
    money = [body["answer"]["likely_inr"]] + [c.get("repair_inr") for c in body["channels"] if c.get("repair_inr")]
    for value in money:
        assert re.fullmatch(r"−?₹(\d{1,3}|\d{1,2}(,\d\d)*,\d{3})", value), value  # ₹438, ₹14,289, ₹1,20,000


def test_redmi_channel_and_discount_flip_the_answer(client, cases):
    redmi = cases["redmi_cracked"]
    at_50 = {c["channel"]: c for c in recommend_for(client, redmi, cracked_glass=50)["channels"]}
    assert at_50["local"]["best"] == "repair"
    assert at_50["third_party"]["best"] == "asis"


def test_low_confidence_says_too_close_to_call(client, cases):
    body = recommend_for(client, cases["redmi_cracked"], cracked_glass=45)
    assert body["answer"]["uncertain"] is True
    assert body["assumptions"]["changed"] == ["cracked_glass"]


def test_dead_board_makes_repair_not_possible(client, cases):
    phone = {**cases["dead_board"], "board": "yes"}
    repair = next(r for r in recommend_for(client, phone)["answer"]["routes"] if r["key"] == "repair")
    assert repair == {**repair, "feasible": False, "reason": "Not possible for this phone"}


def test_nothing_to_repair_on_a_phone_without_faults(client, cases):
    repair = recommend_for(client, cases["no_faults"])["answer"]["routes"][0]
    assert repair["key"] == "repair" and repair["reason"] == "Nothing to repair on this phone"


def test_changing_the_channel_changes_the_repair_value(client, cases):
    channels = {c["channel"]: c for c in recommend_for(client, cases["iphone_cracked"])["channels"]}
    assert channels["service_centre"]["repair_inr"] != channels["third_party"]["repair_inr"]


def test_price_notes_stay_out_of_the_why_list(client, cases):
    answer = recommend_for(client, cases["redmi_cracked"], cracked_glass=25)["answer"]
    assert answer["notes"], "the placeholder prices have no dates, so there should be notes"
    assert not any(line.startswith("Price note:") for line in answer["why"])


def test_out_of_range_input_is_refused_with_the_field_named(client):
    response = client.post("/api/recommend", json={"launch": 50, "channel": "nowhere", "discounts": {"cracked_glass": 95}})
    assert response.status_code == 422
    assert set(response.json()["fields"]) == {"launch", "channel", "discounts"}


def test_slip_downloads_carry_the_placeholder_warning_and_custom_discounts(client, cases):
    phone = {**cases["redmi_cracked"], "discounts": {"cracked_glass": 50}}
    text = client.post("/api/slip?format=txt", json=phone)
    assert text.headers["content-disposition"] == 'attachment; filename="urbanmine_slip.txt"'
    assert "PLACEHOLDER PRICES" in text.text and "cracked glass 50%" in text.text
    page = client.post("/api/slip?format=html", json=phone)
    assert page.headers["content-type"].startswith("text/html") and "PLACEHOLDER PRICES" in page.text


def test_prices_register_lists_every_row_with_a_status(client):
    body = client.get("/api/prices").json()
    w = server.world()
    assert len(body["rows"]) == len(w.frame)
    assert {r["status"] for r in body["rows"]} <= {"ok", "old", "undated"}


def test_photo_check_sample_is_labelled_and_never_claims_a_confidence(client):
    import json

    from ui.text import T

    sample = json.loads((ROOT / "web" / "assets" / "data" / "sample_annotation.json").read_text(encoding="utf-8"))
    assert sample["source"] == "sample"
    for d in sample["detections"]:
        assert d["label"] in {"screen_crack", "display_dark", "back_crack", "camera_lens_crack"}
        assert d["image"] in {"front", "back"} and d["confidence"] is None
        x1, y1, x2, y2 = d["box"]
        assert 0 <= x1 < x2 <= 1 and 0 <= y1 < y2 <= 1
    assert T["photo"]["sample_banner"] == "Sample annotation, not model output"
    assert client.get("/assets/js/photo.js").status_code == 200
    assert 'id="photo-check"' in client.get("/").text


def test_fonts_and_assets_are_served_locally(client):
    for font in ("BebasNeue-400-latin", "Inter-400-700-latin", "IBMPlexMono-600-latin"):
        response = client.get(f"/static/fonts/{font}.woff2")
        assert response.status_code == 200 and response.content[:4] == b"wOF2"
    assert client.get("/assets/js/main.js").status_code == 200
    for script in ("gsap.min.js", "ScrollTrigger.min.js", "lenis.min.js"):  # the motion layer's libraries
        assert client.get(f"/static/vendor/{script}").status_code == 200
