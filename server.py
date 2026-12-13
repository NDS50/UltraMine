"""UrbanMine web app: the screen as plain HTML, CSS and JavaScript, with the model behind a small local API.

Run locally (works offline):   python server.py      then open http://localhost:8000

This replaces the Streamlit screen; app.py stays runnable as a fallback until the team signs off.
Front-end brief: docs/FRONTEND_GUIDE.md. Screen text lives in ui/text.py, the page in web/.
Every value shown comes from recommend(): this file only turns the phone on screen into a Device,
runs the model and shapes the answer for the page. No number is computed in the browser.
"""

from __future__ import annotations

import copy
import re
from dataclasses import dataclass
from datetime import date
from functools import lru_cache
from html import escape
from pathlib import Path
from typing import Literal

import pandas as pd
from fastapi import FastAPI, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import HTMLResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator

from ui import render
from ui.text import T
from urbanmine import ROUTE_LABELS, ROUTES, Device, PriceList, load_params, recommend
from urbanmine.model import asis_conditions
from urbanmine.recyclers import RECYCLER_COLUMNS, load_recyclers
from urbanmine.schema import CHANNEL_LABELS, CHANNELS, CONDITION_LABELS

ROOT = Path(__file__).resolve().parent
WEB = ROOT / "web"
REAL_PRICES = ROOT / "data" / "price_list.csv"
PLACEHOLDER_PRICES = ROOT / "data" / "price_list_placeholder.csv"
REFERENCE_PRICES = ROOT / "data" / "price_list_reference.csv"  # published brand and chain prices
PARAMS = ROOT / "config" / "params.json"
CALIBRATED = ROOT / "config" / "params_calibrated.json"
DEMO_CASES = ROOT / "data" / "demo_cases.csv"
RECYCLERS = ROOT / "data" / "recyclers.csv"

# A sensible working phone, so the first screen is a clean "sell as-is" answer (same as app.py).
DEFAULTS = {
    "brand": "Samsung", "model": "Galaxy A16 5G", "age": 18, "launch": 18999, "working": 10500, "weight": 200,
    "screen": "ok", "faults": [], "board": "no", "battery": 90, "channel": "local",
}
# Which screen label names each input, for "check these fields" messages.
FIELD_TEXT = {
    "brand": "brand", "model": "model", "age": "age", "launch": "launch", "working": "working", "weight": "weight",
    "screen": "screen", "faults": "faults", "board": "board", "battery": "battery", "channel": "channel_heading",
    "discounts": "assume_heading",
}


# ---------- prices and settings in use ----------

@dataclass(frozen=True, eq=False)
class World:
    price_files: tuple[Path, ...]
    frame: pd.DataFrame
    prices: PriceList
    placeholder: bool
    params_path: Path
    params: dict
    discounts_measured: bool


def world() -> World:
    """Prices and settings, reloaded whenever one of their files changes, so new field data needs no restart."""
    files = (REAL_PRICES, PLACEHOLDER_PRICES, REFERENCE_PRICES, CALIBRATED, PARAMS)
    return _load_world(tuple((str(f), f.stat().st_mtime if f.exists() else None) for f in files))


@lru_cache(maxsize=4)
def _load_world(stamps: tuple) -> World:
    # Real field prices win. Until they exist, the made-up local prices are combined with the
    # published service-centre and repair-chain prices, so the channel choice has real numbers behind it.
    if REAL_PRICES.exists():
        files = (REAL_PRICES,)
    else:
        files = (PLACEHOLDER_PRICES,) + ((REFERENCE_PRICES,) if REFERENCE_PRICES.exists() else ())
    frame = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
    params_path = CALIBRATED if CALIBRATED.exists() else PARAMS
    params = load_params(params_path)
    # As-is discounts still to be measured by the shop survey can be changed on screen.
    return World(files, frame, PriceList(frame), not REAL_PRICES.exists(), params_path, params,
                 "_asis_survey" in params)


# ---------- one phone, as entered on screen ----------

class Phone(BaseModel):
    """The phone on screen. Ranges match the input fields."""

    brand: str = Field(DEFAULTS["brand"], max_length=60)
    model: str = Field(DEFAULTS["model"], max_length=80)
    age: int = Field(DEFAULTS["age"], ge=0, le=120)
    launch: int = Field(DEFAULTS["launch"], ge=1000, le=300000)
    working: int = Field(DEFAULTS["working"], ge=0, le=300000)
    weight: int = Field(DEFAULTS["weight"], ge=80, le=400)
    screen: Literal[tuple(T["screen_options"])] = "ok"
    faults: list[Literal[tuple(T["fault_options"])]] = []
    board: Literal[tuple(T["board_options"])] = "no"
    battery: int = Field(DEFAULTS["battery"], ge=0, le=100)
    channel: Literal[CHANNELS] = "local"
    # As-is discounts in percent, for faults the shop survey hasn't measured yet. Missing keys keep the placeholder.
    discounts: dict[str, int] = {}

    @field_validator("discounts")
    @classmethod
    def _percentages(cls, value: dict[str, int]) -> dict[str, int]:
        for key, pct in value.items():
            if key not in CONDITION_LABELS or not 0 <= pct <= 90:
                raise ValueError(f"{key} must be a known fault with a discount from 0 to 90")
        return value


def device_of(phone: Phone) -> Device:
    """The Device the model sees, built the same way as app.py builds it."""
    powers_on = "no_power" not in phone.faults

    def yes(flag: bool) -> str:
        return "yes" if flag else "no"

    return Device.from_row({
        "brand": phone.brand.strip(), "model": phone.model.strip(), "age_months": phone.age,
        "launch_price_inr": phone.launch, "working_used_price_inr": phone.working, "powers_on": yes(powers_on),
        "screen": phone.screen, "battery_health_pct": phone.battery if powers_on else "",
        "charging_port_ok": yes("port" not in phone.faults), "camera_ok": yes("camera" not in phone.faults),
        "speaker_mic_ok": yes("speaker" not in phone.faults), "back_panel_damaged": yes("back" in phone.faults),
        "water_damage": yes("water" in phone.faults), "board_fault": phone.board, "weight_g": phone.weight,
        "repair_channel": phone.channel,
    })


def assumptions(w: World, device: Device, discounts: dict[str, int]) -> tuple[dict, dict]:
    """Settings for this phone with the on-screen as-is discounts, and the sliders that set them."""
    params = copy.deepcopy(w.params)
    conditions = asis_conditions(device, params)
    sliders, changed = [], []
    if not w.discounts_measured:
        for cond in conditions:
            placeholder = w.params["asis_discount"][cond]
            if cond in discounts:
                params["asis_discount"][cond] = discounts[cond] / 100
                if discounts[cond] / 100 != placeholder:
                    changed.append(cond)
            sliders.append({
                "key": cond, "label": T["assume_slider"].format(fault=CONDITION_LABELS.get(cond, cond)),
                "base": round(placeholder * 100), "value": discounts.get(cond, round(placeholder * 100)),
            })
    return params, {"conditions": conditions, "sliders": sliders, "changed": changed}


# ---------- the answer, shaped for the page ----------

def routes_of(rec) -> list[dict]:
    """All four routes. Infeasible ones say why instead of showing ₹0."""
    # explain() says when repair is out only because there is nothing wrong with the phone
    nothing_to_fix = any(line.startswith("Repair not applicable") for line in rec.explanation)
    rows = []
    for r in ROUTES:
        e = rec.estimates[r]
        row = {"key": r, "label": ROUTE_LABELS[r], "feasible": e.feasible, "best": r == rec.best}
        if e.feasible:
            row |= {"low": e.p10, "likely": e.p50, "high": e.p90, "low_inr": render.inr(e.p10),
                    "likely_inr": render.inr(e.p50), "high_inr": render.inr(e.p90), "wins": render.runs(e.p_best)}
        else:
            row["reason"] = T["route_nothing_to_fix"] if r == "repair" and nothing_to_fix else T["route_not_possible"]
        rows.append(row)
    return rows


def answer_of(rec) -> dict:
    best = rec.estimates[rec.best]
    why, notes = render.split_notes(rec)
    return {
        "best": rec.best, "best_label": ROUTE_LABELS[rec.best], "uncertain": rec.uncertain,
        "wins": render.runs(rec.confidence), "channel": rec.channel, "channel_label": CHANNEL_LABELS[rec.channel],
        "likely_inr": render.inr(best.p50), "low_inr": render.inr(best.p10), "high_inr": render.inr(best.p90),
        "routes": routes_of(rec), "why": why, "notes": notes,
    }


def channel_of(rec, current: str) -> dict:
    """One repair channel for the comparison: its answer and what repair is worth there."""
    best, repair = rec.estimates[rec.best], rec.estimates["repair"]
    row = {
        "channel": rec.channel, "label": CHANNEL_LABELS[rec.channel], "current": rec.channel == current,
        "best": rec.best, "best_label": ROUTE_LABELS[rec.best], "uncertain": rec.uncertain,
        "wins": render.runs(rec.confidence), "likely_inr": render.inr(best.p50), "repair_feasible": repair.feasible,
    }
    if repair.feasible:
        row |= {"repair_inr": render.inr(repair.p50), "repair_low_inr": render.inr(repair.p10),
                "repair_high_inr": render.inr(repair.p90)}
    return row


def problem(exc: Exception) -> JSONResponse:
    """A phone the price list can't cover yet: say what's missing instead of failing."""
    return JSONResponse({"error": {"heading": T["error_heading"], "message": f"{exc}. {T['error_fix']}"}},
                        status_code=422)


def attachment(name: str) -> dict:
    return {"Content-Disposition": f'attachment; filename="{name}"'}


# ---------- pages ----------

TOKEN = re.compile(r"\{\{(!?)\s*(\w+)\s*\}\}")


def page(name: str) -> HTMLResponse:
    """A page from web/ with {{key}} filled from the screen text ({{!key}} for text that is already HTML)."""
    context = {**T, **page_context(world())}

    def fill(match: re.Match) -> str:
        value = str(context[match.group(2)])
        return value if match.group(1) else escape(value)

    return HTMLResponse(TOKEN.sub(fill, (WEB / name).read_text(encoding="utf-8")))


def page_context(w: World) -> dict:
    """Text that depends on the files in use: the placeholder banner and the model settings it quotes."""
    unc = w.params["uncertainty"]
    n, runs = f"{unc['n_samples']:,}", render.runs(w.params["min_confidence"])
    banner = ""
    if w.placeholder:
        banner = (f'<div class="banner" role="note"><p class="banner__tag">{escape(T["banner_tag"])}</p>'
                  f'<p class="banner__text">{escape(T["placeholder_banner"])}</p></div>')
    return {
        "banner": banner,
        "how_title": T["how_title"].format(n=n),
        "how_4_title": T["how_4_title"].format(n=n),
        "how_4_body": T["how_4_body"].format(spread=round(unc["price_spread"] * 100)),
        "how_5_body": T["how_5_body"].format(runs=runs),
        "honest_1_body": T["honest_1_body"].format(runs=runs),
        "routes_footnote": T["routes_footnote"].format(n=unc["n_samples"]),
        **{f"route_{r}": ROUTE_LABELS[r] for r in ROUTES},
    }


# ---------- the app ----------

# The interactive API docs load from a CDN, so they are off: the screen must work with Wi-Fi off.
app = FastAPI(title="UrbanMine", docs_url=None, redoc_url=None)
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")
app.mount("/assets", StaticFiles(directory=WEB / "assets"), name="assets")

# Only this computer: nothing may load from or talk to another host (offline rule, enforced by the browser).
CSP = ("default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; "
       "font-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'none'; form-action 'self'; "
       "frame-ancestors 'none'")


@app.middleware("http")
async def headers(request: Request, call_next):
    response = await call_next(request)
    response.headers.setdefault("Cache-Control", "no-cache")  # an edited file shows on the next reload
    response.headers.setdefault("Content-Security-Policy", CSP)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    return response


@app.exception_handler(RequestValidationError)
async def invalid(request: Request, exc: RequestValidationError) -> JSONResponse:
    fields = list(dict.fromkeys(str(e["loc"][1]) for e in exc.errors() if len(e["loc"]) > 1))
    names = ", ".join(T.get(FIELD_TEXT.get(f, ""), f) for f in fields)
    return JSONResponse({"error": {"heading": T["error_invalid_heading"],
                                   "message": T["error_invalid"].format(fields=names)}, "fields": fields},
                        status_code=422)


@app.get("/", response_class=HTMLResponse)
def index() -> HTMLResponse:
    return page("index.html")


@app.get("/design-system", response_class=HTMLResponse)
def design_system() -> HTMLResponse:
    return page("design-system.html")


@app.get("/api/bootstrap")
def bootstrap() -> dict:
    """Everything the page needs before the first answer: text, choices, saved phones, recyclers."""
    w = world()
    catalog = (w.frame[["brand", "model"]].dropna().drop_duplicates().sort_values(["brand", "model"])
               if {"brand", "model"} <= set(w.frame.columns) else pd.DataFrame(columns=["brand", "model"]))
    return {
        "text": T,
        "defaults": DEFAULTS,
        "placeholder": w.placeholder,
        "channels": [{"key": c, "label": CHANNEL_LABELS[c]} for c in CHANNELS],
        "routes": [{"key": r, "label": ROUTE_LABELS[r]} for r in ROUTES],
        "cases": saved_phones(),
        "recyclers": recyclers(),
        "catalog": catalog.to_dict(orient="records"),
        "n_samples": w.params["uncertainty"]["n_samples"],
    }


def saved_phones() -> list[dict]:
    """The demo phones from data/demo_cases.csv, as screen inputs (same mapping as load_case in app.py)."""
    if not DEMO_CASES.exists():
        return []
    phones = []
    for _, row in pd.read_csv(DEMO_CASES).iterrows():
        def no(field: str) -> bool:
            return str(row[field]).strip().lower() == "no"

        battery = row["battery_health_pct"]
        phones.append({"id": row["case_id"], "title": row["title"], "note": row["note"], "phone": {
            "brand": row["brand"], "model": row["model"], "age": int(row["age_months"]),
            "launch": int(row["launch_price_inr"]), "working": int(row["working_used_price_inr"]),
            "weight": int(row["weight_g"]), "screen": row["screen"], "channel": row["repair_channel"],
            "board": str(row["board_fault"]).strip().lower(),
            "battery": DEFAULTS["battery"] if pd.isna(battery) else int(battery),
            "faults": [k for k, hit in {
                "no_power": no("powers_on"), "port": no("charging_port_ok"), "camera": no("camera_ok"),
                "speaker": no("speaker_mic_ok"), "back": not no("back_panel_damaged"), "water": not no("water_damage"),
            }.items() if hit],
        }})
    return phones


def recyclers() -> dict:
    """Authorised recyclers for the recycling route, or why there are none to show yet."""
    if not RECYCLERS.exists():
        return {"state": "missing", "message": T["recyclers_missing"]}
    directory = load_recyclers(RECYCLERS)
    if directory.empty:
        return {"state": "empty", "message": T["recyclers_empty"]}
    cells = directory[RECYCLER_COLUMNS].astype("string").fillna("—")
    return {"state": "ok", "columns": [T["recyclers_cols"][c] for c in RECYCLER_COLUMNS],
            "rows": cells.values.tolist()}


@app.post("/api/recommend")
def api_recommend(phone: Phone):
    """The answer for one phone, plus the same phone at all three repair channels."""
    w = world()
    device = device_of(phone)
    params, assumed = assumptions(w, device, phone.discounts)
    try:
        rec = recommend(device, w.prices, params)
    except (ValueError, KeyError) as exc:
        return problem(exc)
    others, channels = {rec.channel: rec}, []
    for ch in CHANNELS:
        try:
            others[ch] = others.get(ch) or recommend(device, w.prices, params, channel=ch)
            channels.append(channel_of(others[ch], rec.channel))
        except (ValueError, KeyError) as exc:
            channels.append({"channel": ch, "label": CHANNEL_LABELS[ch], "current": False, "error": str(exc)})
    same = len(others) == len(CHANNELS) and len({tuple(r.point_values().items()) for r in others.values()}) == 1
    return {"answer": answer_of(rec), "assumptions": assumed, "channels": channels, "channels_same": same}


@app.post("/api/slip")
def api_slip(phone: Phone, kind: Literal["html", "txt"] = Query("html", alias="format")):
    """The customer slip from report.card()'s content, as a printable page or plain text."""
    w = world()
    device = device_of(phone)
    params, assumed = assumptions(w, device, phone.discounts)
    try:
        rec = recommend(device, w.prices, params)
    except (ValueError, KeyError) as exc:
        return problem(exc)
    extra = ""
    if assumed["changed"]:
        values = ", ".join(f"{CONDITION_LABELS.get(c, c)} {phone.discounts[c]}%" for c in assumed["changed"])
        extra = "\n" + T["slip_assumed"].format(values=values) + "\n"
    if kind == "txt":
        return Response(render.slip(device, rec, w.placeholder) + extra, media_type="text/plain; charset=utf-8",
                        headers=attachment("urbanmine_slip.txt"))
    # the HTML page shows the placeholder warning as its own box, so its text leaves it out
    return Response(render.printable(render.slip(device, rec, False) + extra, w.placeholder),
                    media_type="text/html; charset=utf-8", headers=attachment("urbanmine_slip.html"))


@app.get("/api/prices")
def api_prices() -> dict:
    """Every price in use, with source, date and whether the quote is old or undated."""
    w = world()
    raw = w.frame.copy()
    raw = raw.reindex(columns=[*raw.columns, *[c for c in ("channel", "brand", "model") if c not in raw.columns]])
    max_age = w.params.get("stale_after_days", 180)
    dates = pd.to_datetime(raw["quote_date"], errors="coerce")
    age_days = (pd.Timestamp(date.today()) - dates).dt.days
    status = pd.Series("ok", index=raw.index)
    status[dates.isna()] = "undated"
    status[age_days > max_age] = "old"

    def money(value) -> str:
        return render.inr(value) if pd.notna(value) else "—"

    def text(value) -> str:
        return str(value).strip() if pd.notna(value) and str(value).strip() else "—"

    rows = []
    for i, row in raw.iterrows():
        channel = str(row["channel"]).strip() if pd.notna(row["channel"]) else "local"
        named = " ".join(str(row[c]).strip() for c in ("brand", "model") if pd.notna(row[c])).strip()
        rows.append({
            "part": str(row["part"]).replace("_", " ").capitalize(), "channel": channel,
            "channel_label": CHANNEL_LABELS.get(channel, channel),
            "applies_to": named or T["tier_word"].format(tier=str(row["tier"]).capitalize()),
            "new": money(row["new_part_cost_inr"]), "used": money(row["used_part_resale_inr"]),
            "labour": money(row["labour_inr"]), "source": text(row["source_shop"]), "date": text(row["quote_date"]),
            "status": status[i],
        })
    old, undated = int((status == "old").sum()), int((status == "undated").sum())
    fresh = (T["prices_fresh"].format(old=old, undated=undated, total=len(rows), days=max_age) if old or undated
             else T["prices_all_fresh"].format(total=len(rows), days=max_age))
    return {
        "loaded": T["prices_file"].format(file=" + ".join(f.name for f in w.price_files), params=w.params_path.name),
        "fresh": fresh, "rows": rows,
        "status": {"ok": T["status_ok"], "old": T["status_old"], "undated": T["status_undated"]},
    }


if __name__ == "__main__":
    import argparse

    import uvicorn

    parser = argparse.ArgumentParser(description="UrbanMine web app. Works offline.")
    parser.add_argument("--host", default="127.0.0.1", help="0.0.0.0 lets a phone on the same Wi-Fi open it")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    print(f"UrbanMine is running: open http://localhost:{args.port}  (Ctrl+C to stop)")
    uvicorn.run(app, host=args.host, port=args.port, log_level="warning")
