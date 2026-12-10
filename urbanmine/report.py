"""Plain-text and CSV outputs for a batch of recommendations."""

from __future__ import annotations

import pandas as pd

from .model import Recommendation, recommend
from .schema import CHANNEL_LABELS, ROUTE_LABELS, ROUTES, Device, PriceList


def card(device_id: str, d: Device, rec: Recommendation) -> str:
    """One-page markdown card a technician or customer can read."""
    est = rec.estimates[rec.best]
    head = f"## {device_id}: {d.brand} {d.model}".strip()
    verdict = (
        f"Leaning **{ROUTE_LABELS[rec.best]}** ({rec.confidence:.0%} confident). Ask a technician."
        if rec.uncertain
        else f"Recommended: **{ROUTE_LABELS[rec.best]}**, typical net INR {est.p50:,.0f} "
             f"(range {est.p10:,.0f} to {est.p90:,.0f})."
    )
    rows = ["| Route | Low | Typical | High | Best in |", "|---|---|---|---|---|"]
    for r in ROUTES:
        e = rec.estimates[r]
        if e.feasible:
            rows.append(f"| {ROUTE_LABELS[r]} | {e.p10:,.0f} | {e.p50:,.0f} | {e.p90:,.0f} | {e.p_best:.0%} |")
        else:
            rows.append(f"| {ROUTE_LABELS[r]} | n/a | n/a | n/a | not feasible |")
    why = "\n".join(f"- {line}" for line in rec.explanation)
    channel = f"Repair priced at: {CHANNEL_LABELS[rec.channel]}."
    return f"{head}\n\n{verdict}\n\n{channel}\n\n" + "\n".join(rows) + f"\n\nWhy:\n{why}\n"


def batch(frame: pd.DataFrame, prices: PriceList, params: dict) -> tuple[pd.DataFrame, str]:
    rows, cards = [], []
    for i, r in frame.iterrows():
        d = Device.from_row(r)
        rec = recommend(d, prices, params)
        device_id = str(r.get("device_id") or f"row{i + 1}")
        rows.append({
            "device_id": device_id, "model": d.model, "route": rec.best, "confidence": round(rec.confidence, 3),
            "low_confidence": rec.uncertain, "repair_channel": rec.channel,
            "price_warnings": len(rec.warnings),
            **{f"{k}_p50_inr": None if not v.feasible else round(v.p50) for k, v in rec.estimates.items()},
        })
        cards.append(card(device_id, d, rec))
    return pd.DataFrame(rows), "\n".join(cards)
