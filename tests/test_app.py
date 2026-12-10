"""Smoke tests for the screen: it runs offline, keeps its choices and shows the main finding.

These drive app.py headless with Streamlit's test harness. They check behaviour, not looks.
"""

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

AppTest = pytest.importorskip("streamlit.testing.v1").AppTest


def start():
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60)
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    return at


def page(at) -> str:
    return " ".join(m.value for m in at.markdown)


def load(at, case_id):
    at.button(key=f"case_{case_id}").click().run()
    assert not at.exception, [e.value for e in at.exception]


def channel(at):
    return next(w for w in at.get("button_group") if w.key == "channel")


def test_first_screen_runs_and_labels_placeholder_prices():
    at = start()
    text = page(at)
    assert "PLACEHOLDER" in text and "Recommended" in text


def test_reselecting_the_current_channel_keeps_it():
    at = start()
    ctl = channel(at)
    ctl.set_value(None).run()  # what clicking the selected button sends
    assert channel(at).value == "local"
    channel(at).set_value("third_party").run()
    channel(at).set_value(None).run()
    assert channel(at).value == "third_party"
    assert "Repair priced at: Third-party repair chain" in page(at)


def test_redmi_demo_channel_and_discount_flip_the_answer():
    at = start()
    load(at, "redmi_cracked")
    at.slider(key="disc_cracked_glass").set_value(50).run()
    channel(at).set_value("local").run()
    assert "Repair and resell" in page(at).split("All four routes")[0]
    channel(at).set_value("third_party").run()
    assert "Sell as-is" in page(at).split("All four routes")[0]
    assert "Using your values" in page(at)


def test_low_confidence_shows_too_close_to_call():
    at = start()
    load(at, "redmi_cracked")
    at.slider(key="disc_cracked_glass").set_value(45).run()
    text = page(at)
    assert "um-verdict close" in text


def test_why_text_is_plain_and_names_the_fallback():
    at = start()
    load(at, "redmi_cracked")
    channel(at).set_value("service_centre").run()
    text = page(at)
    assert "cracked_glass" not in text and "INR " not in text
    assert "no brand service centre price is on file" in text
