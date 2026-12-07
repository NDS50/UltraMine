"""UrbanMine demo interface.

Run locally (works offline):   streamlit run app.py
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from urbanmine import ROUTE_LABELS, ROUTES, Device, PriceList, load_params, recommend
from urbanmine.recyclers import load_recyclers
from urbanmine.report import card

ROOT = Path(__file__).resolve().parent
REAL_PRICES = ROOT / "data" / "price_list.csv"
PLACEHOLDER_PRICES = ROOT / "data" / "price_list_placeholder.csv"
CALIBRATED = ROOT / "config" / "params_calibrated.json"

st.set_page_config(page_title="UrbanMine", layout="wide")
st.title("UrbanMine")
st.caption("One device, four possible futures: which recovery route gives the most value?")

prices_path = REAL_PRICES if REAL_PRICES.exists() else PLACEHOLDER_PRICES
params_path = CALIBRATED if CALIBRATED.exists() else ROOT / "config" / "params.json"
prices = PriceList.from_csv(prices_path)
params = load_params(params_path)
if prices_path == PLACEHOLDER_PRICES:
    st.warning("Using PLACEHOLDER part prices. Export the field price list to data/price_list.csv before any demo.")

with st.sidebar:
    st.header("Device")
    model = st.text_input("Brand and model", "Example phone")
    launch = st.number_input("Launch price (INR)", 1000, 200000, 18999, step=500)
    working = st.number_input("Price of same model, working, used (INR)", 0, 200000, 7500, step=100)
    age = st.number_input("Age (months)", 0, 120, 30)
    weight = st.number_input("Weight (g)", 80, 400, 190)

    st.header("Checks")
    powers_on = st.radio("Powers on?", ["yes", "no"], horizontal=True)
    screen = st.selectbox("Screen", ["ok", "cracked_glass", "display_dead"])
    battery = st.slider("Battery health (%)", 0, 100, 85, disabled=powers_on == "no")
    port = st.radio("Charging port works?", ["yes", "no"], horizontal=True)
    camera = st.radio("Camera works?", ["yes", "no"], horizontal=True)
    speaker = st.radio("Speaker and mic work?", ["yes", "no"], horizontal=True)
    back = st.radio("Back panel damaged?", ["no", "yes"], horizontal=True)
    water = st.radio("Water damage?", ["no", "yes"], horizontal=True)
    board = st.radio("Board fault?", ["no", "yes", "unknown"], horizontal=True)

device = Device.from_row({
    "brand": "", "model": model, "age_months": age, "launch_price_inr": launch,
    "working_used_price_inr": working, "powers_on": powers_on, "screen": screen,
    "battery_health_pct": battery if powers_on == "yes" else "", "charging_port_ok": port,
    "camera_ok": camera, "speaker_mic_ok": speaker, "back_panel_damaged": back,
    "water_damage": water, "board_fault": board, "weight_g": weight,
})

try:
    rec = recommend(device, prices, params)
except (ValueError, KeyError) as exc:
    st.error(str(exc))
    st.stop()

label = ROUTE_LABELS[rec.best]
est = rec.estimates[rec.best]
if rec.uncertain:
    st.warning(f"Leaning: **{label}**, but only {rec.confidence:.0%} confident. Check with a technician.")
else:
    st.success(f"Recommended: **{label}**, expected net INR {est.p50:,.0f} "
               f"(likely range {est.p10:,.0f} to {est.p90:,.0f}); best in {rec.confidence:.0%} of simulations.")

rows = []
for r in ROUTES:
    e = rec.estimates[r]
    rows.append({
        "Route": ROUTE_LABELS[r],
        "Net value, low (P10)": None if not e.feasible else round(e.p10),
        "Net value, typical (P50)": None if not e.feasible else round(e.p50),
        "Net value, high (P90)": None if not e.feasible else round(e.p90),
        "Chance it is best": f"{e.p_best:.0%}" if e.feasible else "not feasible",
    })
table = pd.DataFrame(rows)

left, right = st.columns([3, 2])
with left:
    st.subheader("All four routes (INR, net of parts, labour and handling)")
    st.dataframe(table, hide_index=True, width="stretch")
    st.bar_chart(table.set_index("Route")["Net value, typical (P50)"].fillna(0))
with right:
    st.subheader("Why")
    for line in rec.explanation:
        st.markdown(f"- {line}")
    st.caption(f"Tier: {device.tier}. Prices: {prices_path.name}. Settings: {Path(params_path).name}.")

st.download_button("Download this recommendation (markdown)", card("device", device, rec), file_name="urbanmine_recommendation.md")

with st.expander("Authorised recyclers" + (" (best route for this phone)" if rec.best == "recycle" else "")):
    recyclers_path = ROOT / "data" / "recyclers.csv"
    if recyclers_path.exists():
        directory = load_recyclers(recyclers_path)
        if directory.empty:
            st.info("data/recyclers.csv has no rows with an authorisation reference yet.")
        else:
            st.dataframe(directory, hide_index=True, width="stretch")
    else:
        st.info("Copy data/recyclers_template.csv to data/recyclers.csv and fill it from the state pollution board list. Only recyclers with an authorisation reference are shown.")
