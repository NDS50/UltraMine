"""UrbanMine demo interface.

Run locally (works offline):   streamlit run app.py

Front-end brief: docs/FRONTEND_GUIDE.md. Screen text lives in ui/text.py,
styles in ui/style.css, fonts in static/fonts. Every value shown comes from
recommend(); this file only collects the phone and lays out the answer.
"""

from __future__ import annotations

import copy
from datetime import date
from pathlib import Path

import pandas as pd
import streamlit as st

from ui import render
from ui.text import T
from urbanmine import Device, PriceList, load_params, recommend
from urbanmine.recyclers import load_recyclers
from urbanmine.model import asis_conditions
from urbanmine.schema import CHANNEL_LABELS, CHANNELS, CONDITION_LABELS

ROOT = Path(__file__).resolve().parent
REAL_PRICES = ROOT / "data" / "price_list.csv"
PLACEHOLDER_PRICES = ROOT / "data" / "price_list_placeholder.csv"
REFERENCE_PRICES = ROOT / "data" / "price_list_reference.csv"  # published brand and chain prices
CALIBRATED = ROOT / "config" / "params_calibrated.json"
DEMO_CASES = ROOT / "data" / "demo_cases.csv"
RECYCLERS = ROOT / "data" / "recyclers.csv"

# A sensible working phone, so the first screen is a clean "sell as-is" answer.
DEFAULTS = {
    "brand": "Samsung", "model": "Galaxy A16 5G", "age": 18, "launch": 18999, "working": 10500, "weight": 200,
    "screen": "ok", "faults": [], "board": "no", "battery": 90, "channel": "local",
}

st.set_page_config(page_title=T["page_title"], layout="wide", initial_sidebar_state="collapsed")
st.markdown(f"<style>{(ROOT / 'ui' / 'style.css').read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)

for key, value in DEFAULTS.items():
    st.session_state.setdefault(key, value)

# Real field prices win. Until they exist, the made-up local prices are combined with the
# published service-centre and repair-chain prices, so the channel choice has real numbers behind it.
if REAL_PRICES.exists():
    price_files = [REAL_PRICES]
else:
    price_files = [PLACEHOLDER_PRICES] + ([REFERENCE_PRICES] if REFERENCE_PRICES.exists() else [])
placeholder = not REAL_PRICES.exists()
price_frame = pd.concat([pd.read_csv(f) for f in price_files], ignore_index=True)
prices = PriceList(price_frame)
params_path = CALIBRATED if CALIBRATED.exists() else ROOT / "config" / "params.json"
base_params = load_params(params_path)
# As-is discounts still to be measured by the shop survey can be changed on screen (see below).
discounts_measured = "_asis_survey" in base_params


def keep_choice(key: str, fallback: str) -> None:
    """Single-choice buttons: clicking the selected one again keeps it selected instead of clearing it."""
    last = f"_last_{key}"
    if st.session_state.get(key) is None:
        st.session_state[key] = st.session_state.get(last, fallback)
    st.session_state[last] = st.session_state[key]


def load_case(row: dict) -> None:
    """Copy a saved phone into the input widgets."""
    def no(field):
        return str(row[field]).strip().lower() == "no"

    battery = row["battery_health_pct"]
    for key in [k for k in st.session_state if str(k).startswith("disc_")]:
        del st.session_state[key]  # each saved phone starts from the placeholder discounts
    st.session_state.update({
        "brand": row["brand"], "model": row["model"], "age": int(row["age_months"]),
        "launch": int(row["launch_price_inr"]), "working": int(row["working_used_price_inr"]),
        "weight": int(row["weight_g"]), "screen": row["screen"], "channel": row["repair_channel"],
        "board": str(row["board_fault"]).strip().lower(),
        "battery": DEFAULTS["battery"] if pd.isna(battery) else int(battery),
        "faults": [k for k, hit in {
            "no_power": no("powers_on"), "port": no("charging_port_ok"), "camera": no("camera_ok"),
            "speaker": no("speaker_mic_ok"), "back": not no("back_panel_damaged"), "water": not no("water_damage"),
        }.items() if hit],
    })


def label(text: str, help_text: str = "") -> None:
    st.markdown(f'<p class="um-label">{text}</p>' + (f'<p class="um-help">{help_text}</p>' if help_text else ""),
                unsafe_allow_html=True)


# ---------- masthead ----------
st.markdown(f'<div class="um-mast"><h1>{T["page_title"]}</h1><p>{T["tagline"]}</p></div>', unsafe_allow_html=True)
if placeholder:
    st.markdown(f'<div class="um-banner" role="alert"><b>PLACEHOLDER</b>{T["placeholder_banner"]}</div>',
                unsafe_allow_html=True)

check_tab, prices_tab = st.tabs([T["tab_check"], T["tab_prices"]])

with check_tab:
    # Inputs on the left and the answer on the right from the top of the page, so the answer is
    # the first thing seen even on a 1366x768 projector (docs/FRONTEND_GUIDE.md section 4A).
    inputs, answer = st.columns([5, 7], gap="large")

    # ---------- saved phones and repair channel: one tap each ----------
    with inputs:
        if DEMO_CASES.exists():
            cases = pd.read_csv(DEMO_CASES)
            label(T["demo_heading"])
            with st.container(key="demos"):
                # one columns block per row, so the two cards in a row share a height
                for start in range(0, len(cases), 2):
                    for col, (_, case) in zip(st.columns(2), cases.iloc[start:start + 2].iterrows()):
                        col.button(f"**{case['title']}**  \n{case['note']}", key=f"case_{case['case_id']}",
                                   on_click=load_case, args=(case.to_dict(),), width="stretch")

        label(T["channel_heading"], T["channel_help"])
        channel = st.segmented_control(T["channel_heading"], CHANNELS, format_func=CHANNEL_LABELS.get,
                                       key="channel", label_visibility="collapsed",
                                       on_change=keep_choice, args=("channel", "local")) or "local"

    # ---------- the phone, as a technician enters it at the counter ----------
    with inputs:
        label(T["phone_heading"])
        a, b = st.columns(2)
        brand = a.text_input(T["brand"], key="brand")
        model = b.text_input(T["model"], key="model")
        a, b = st.columns(2)
        launch = a.number_input(T["launch"], 1000, 300000, step=500, key="launch")
        working = b.number_input(T["working"], 0, 300000, step=100, key="working", help=T["working_help"])
        a, b = st.columns(2)
        age = a.number_input(T["age"], 0, 120, key="age")
        weight = b.number_input(T["weight"], 80, 400, key="weight")

        label(T["checks_heading"], T["checks_help"])
        screen = st.segmented_control(T["screen"], list(T["screen_options"]), format_func=T["screen_options"].get,
                                      key="screen", on_change=keep_choice, args=("screen", "ok")) or "ok"
        faults = st.pills(T["faults"], list(T["fault_options"]), format_func=T["fault_options"].get,
                          selection_mode="multi", key="faults") or []
        board = st.segmented_control(T["board"], list(T["board_options"]), format_func=T["board_options"].get,
                                     key="board", on_change=keep_choice, args=("board", "no")) or "no"
        powers_on = "no_power" not in faults
        battery = st.slider(T["battery"], 0, 100, key="battery", disabled=not powers_on,
                            help=None if powers_on else T["battery_off"])

    def yes(flag: bool) -> str:
        return "yes" if flag else "no"

    device = Device.from_row({
        "brand": brand.strip(), "model": model.strip(), "age_months": age, "launch_price_inr": launch,
        "working_used_price_inr": working, "powers_on": yes(powers_on), "screen": screen,
        "battery_health_pct": battery if powers_on else "", "charging_port_ok": yes("port" not in faults),
        "camera_ok": yes("camera" not in faults), "speaker_mic_ok": yes("speaker" not in faults),
        "back_panel_damaged": yes("back" in faults), "water_damage": yes("water" in faults),
        "board_fault": board, "weight_g": weight, "repair_channel": channel,
    })

    # ---------- the one unmeasured input the answer depends on most ----------
    params = copy.deepcopy(base_params)
    conditions = asis_conditions(device, params)
    if conditions and not discounts_measured:
        with inputs:
            with st.expander(T["assume_heading"], expanded=False):
                st.markdown(f'<p class="um-help">{T["assume_help"]}</p>', unsafe_allow_html=True)
                for cond in conditions:
                    key = f"disc_{cond}"
                    st.session_state.setdefault(key, round(base_params["asis_discount"][cond] * 100))
                    pct = st.slider(T["assume_slider"].format(fault=CONDITION_LABELS.get(cond, cond)),
                                    0, 90, step=5, key=key, format="%d%%")
                    params["asis_discount"][cond] = pct / 100
                changed = any(params["asis_discount"][c] != base_params["asis_discount"][c] for c in conditions)
                if changed:
                    st.markdown(f'<p class="um-help"><b>{T["assume_changed"]}</b></p>', unsafe_allow_html=True)

    # ---------- the answer ----------
    with answer:
        try:
            rec = recommend(device, prices, params)
        except (ValueError, KeyError) as exc:
            rec = None
            st.markdown(render.panel("error", f"{exc}. {T['error_fix']}", T["error_heading"]), unsafe_allow_html=True)
        if rec is not None:
            st.markdown(render.verdict(rec), unsafe_allow_html=True)

            label(T["routes_heading"], T["routes_help"])
            st.markdown(render.ranges(rec), unsafe_allow_html=True)
            st.markdown(f'<p class="um-foot">{T["routes_footnote"].format(n=params["uncertainty"]["n_samples"])}</p>',
                        unsafe_allow_html=True)

            with st.expander(T["recyclers_heading_best"] if rec.best == "recycle" else T["recyclers_heading"],
                             expanded=rec.best == "recycle"):
                if RECYCLERS.exists():
                    directory = load_recyclers(RECYCLERS)
                    if directory.empty:
                        st.markdown(render.panel("empty", T["recyclers_empty"]), unsafe_allow_html=True)
                    else:
                        st.dataframe(directory, hide_index=True, width="stretch")
                else:
                    st.markdown(render.panel("empty", T["recyclers_missing"]), unsafe_allow_html=True)

            label(T["why_heading"])
            st.markdown(render.why(*render.split_notes(rec)), unsafe_allow_html=True)

            label(T["print_heading"])
            # the HTML page shows the placeholder warning as its own box, so its text leaves it out
            slip = render.slip(device, rec, placeholder)
            a, b = st.columns(2)
            a.download_button(T["print_html"], render.printable(render.slip(device, rec, False), placeholder),
                              file_name="urbanmine_slip.html",
                              mime="text/html", width="stretch")
            b.download_button(T["print_md"], slip, file_name="urbanmine_slip.txt", mime="text/plain", width="stretch")

    # ---------- the main finding: who repairs changes the answer ----------
    if rec is not None:
        st.write("")
        if st.toggle(T["compare_toggle"], key="compare"):
            label(T["compare_heading"], T["compare_help"])
            results = {ch: recommend(device, prices, params, channel=ch) for ch in CHANNELS}
            st.markdown(render.copies(results, channel), unsafe_allow_html=True)
            if len({tuple(r.point_values().items()) for r in results.values()}) == 1:
                st.markdown(render.panel("notes", T["compare_same"]), unsafe_allow_html=True)

with prices_tab:
    label(T["prices_heading"], T["prices_file"].format(file=" + ".join(f.name for f in price_files),
                                                       params=Path(params_path).name))
    raw = price_frame.copy()
    raw = raw.reindex(columns=[*raw.columns, *[c for c in ("channel", "brand", "model") if c not in raw.columns]])
    max_age = base_params.get("stale_after_days", 180)
    dates = pd.to_datetime(raw["quote_date"], errors="coerce")
    age_days = (pd.Timestamp(date.today()) - dates).dt.days
    status = pd.Series(T["status_ok"], index=raw.index)
    status[dates.isna()] = T["status_undated"]
    status[age_days > max_age] = T["status_old"]

    def applies_to(row) -> str:
        named = f"{row['brand'] if pd.notna(row['brand']) else ''} {row['model'] if pd.notna(row['model']) else ''}"
        return named.strip() or T["tier_word"].format(tier=str(row["tier"]).capitalize())

    cols = T["prices_cols"]
    table = pd.DataFrame({
        cols["part"]: raw["part"].str.replace("_", " ").str.capitalize(),
        cols["channel"]: raw["channel"].fillna("local").map(lambda c: CHANNEL_LABELS.get(str(c).strip(), str(c))),
        cols["applies_to"]: raw.apply(applies_to, axis=1),
        cols["new"]: raw["new_part_cost_inr"].map(lambda v: render.inr(v) if pd.notna(v) else "—"),
        cols["used"]: raw["used_part_resale_inr"].map(lambda v: render.inr(v) if pd.notna(v) else "—"),
        cols["labour"]: raw["labour_inr"].map(lambda v: render.inr(v) if pd.notna(v) else "—"),
        cols["source"]: raw["source_shop"].astype("string").fillna("—"),
        cols["date"]: raw["quote_date"].astype("string").fillna("—"),
        cols["status"]: status,
    })

    flagged = status != T["status_ok"]
    old, undated = int((status == T["status_old"]).sum()), int((status == T["status_undated"]).sum())
    fresh = (T["prices_fresh"].format(old=old, undated=undated, total=len(table), days=max_age) if flagged.any()
             else T["prices_all_fresh"].format(total=len(table), days=max_age))
    st.markdown(render.panel("notes", fresh), unsafe_allow_html=True)
    st.session_state.setdefault("price_filter", "all")
    show = st.segmented_control(T["prices_filter"], ["all", "flagged"], key="price_filter",
                                format_func={"all": T["prices_filter_all"], "flagged": T["prices_filter_flagged"]}.get)
    st.dataframe(table[flagged] if show == "flagged" else table, hide_index=True, width="stretch",
                 height=min(38 + 35 * len(table), 720))

st.markdown(f'<p class="um-footer">{T["footer"]}</p>', unsafe_allow_html=True)
