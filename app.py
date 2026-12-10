"""UrbanMine demo interface.

Run locally (works offline):   streamlit run app.py

Front-end brief: ReValtrix/FRONTEND_GUIDE.md. Screen text lives in ui/text.py,
styles in ui/style.css, fonts in static/fonts. Every value shown comes from
recommend(); this file only collects the phone and lays out the answer.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pandas as pd
import streamlit as st

from ui import render
from ui.text import T
from urbanmine import Device, PriceList, load_params, recommend
from urbanmine.recyclers import load_recyclers
from urbanmine.schema import CHANNEL_LABELS, CHANNELS

ROOT = Path(__file__).resolve().parent
REAL_PRICES = ROOT / "data" / "price_list.csv"
PLACEHOLDER_PRICES = ROOT / "data" / "price_list_placeholder.csv"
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

prices_path = REAL_PRICES if REAL_PRICES.exists() else PLACEHOLDER_PRICES
params_path = CALIBRATED if CALIBRATED.exists() else ROOT / "config" / "params.json"
placeholder = prices_path == PLACEHOLDER_PRICES
prices = PriceList.from_csv(prices_path)
params = load_params(params_path)


def load_case(row: dict) -> None:
    """Copy a saved phone into the input widgets."""
    def no(field):
        return str(row[field]).strip().lower() == "no"

    battery = row["battery_health_pct"]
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
    # ---------- saved phones and repair channel: one tap each ----------
    if DEMO_CASES.exists():
        cases = pd.read_csv(DEMO_CASES)
        label(T["demo_heading"], T["demo_help"])
        with st.container(key="demos"):
            for col, (_, case) in zip(st.columns(len(cases)), cases.iterrows()):
                col.button(f"**{case['title']}**  \n{case['note']}", key=f"case_{case['case_id']}",
                           on_click=load_case, args=(case.to_dict(),), width="stretch")

    label(T["channel_heading"], T["channel_help"])
    channel = st.segmented_control(T["channel_heading"], CHANNELS, format_func=CHANNEL_LABELS.get,
                                   key="channel", label_visibility="collapsed") or "local"

    inputs, answer = st.columns([5, 7], gap="large")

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
                                      key="screen") or "ok"
        faults = st.pills(T["faults"], list(T["fault_options"]), format_func=T["fault_options"].get,
                          selection_mode="multi", key="faults") or []
        board = st.segmented_control(T["board"], list(T["board_options"]), format_func=T["board_options"].get,
                                     key="board") or "no"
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
    label(T["prices_heading"], T["prices_file"].format(file=prices_path.name, params=Path(params_path).name))
    raw = pd.read_csv(prices_path)
    raw = raw.reindex(columns=[*raw.columns, *[c for c in ("channel", "brand", "model") if c not in raw.columns]])
    max_age = params.get("stale_after_days", 180)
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
