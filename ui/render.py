"""HTML pieces for the screen. Pure presentation: every number comes from recommend()."""

from __future__ import annotations

import base64
from html import escape
from pathlib import Path

from urbanmine import ROUTE_LABELS, ROUTES
from urbanmine.schema import CHANNEL_LABELS

from .text import T

FONTS = Path(__file__).resolve().parent.parent / "static" / "fonts"


def inr(value: float | None) -> str:
    """Indian-style rupees, no decimals: ₹12,800, ₹1,20,000, −₹40."""
    if value is None:
        return "—"
    n = round(value)
    digits = str(abs(n))
    if len(digits) > 3:
        head, tail = digits[:-3], digits[-3:]
        groups = []
        while len(head) > 2:
            groups.insert(0, head[-2:])
            head = head[:-2]
        if head:
            groups.insert(0, head)
        digits = ",".join(groups) + "," + tail
    return ("−₹" if n < 0 else "₹") + digits


def runs(share: float) -> int:
    """A 0–1 share written as 'N of 100 runs'."""
    return round(share * 100)


def split_notes(rec) -> tuple[list[str], list[str]]:
    """Explanation lines without the price notes (which explain() also appends), and the notes."""
    why = [line for line in rec.explanation if not line.startswith("Price note:")]
    return why, [w[0].upper() + w[1:] for w in rec.warnings]


def verdict(rec) -> str:
    best = rec.estimates[rec.best]
    label = escape(ROUTE_LABELS[rec.best])
    facts = (
        f'<div class="facts"><span><b>{T["verdict_runs"].format(n=runs(rec.confidence))}</b></span>'
        f'<span>{escape(T["verdict_channel"].format(channel=CHANNEL_LABELS[rec.channel]))}</span></div>'
    )
    rng = T["verdict_range"].format(low=inr(best.p10), high=inr(best.p90))
    if rec.uncertain:
        return (
            '<div class="um-verdict close" role="status">'
            f'<p class="stampline">{escape(T["verdict_close"])}</p>'
            f'<p class="route"><small>{T["verdict_leaning"]}</small>{label}</p>'
            f'<p class="cap">{T["verdict_in_hand"]}</p>'
            f'<p class="value">{inr(best.p50)}</p>'
            f'<p class="cap">{rng}</p>{facts}</div>'
        )
    return (
        '<div class="um-verdict ok" role="status">'
        f'<div class="seal" aria-hidden="true">{T["verdict_seal"]}</div>'
        f'<p class="route"><span class="um-sr">{T["verdict_recommended"]}: </span>{label}</p>'
        f'<p class="cap">{T["verdict_in_hand"]}</p>'
        f'<p class="value">{inr(best.p50)}</p>'
        f'<p class="cap">{rng}</p>{facts}</div>'
    )


def ranges(rec) -> str:
    """Four routes on one shared scale, each drawn as its low-to-high range with the likely value marked."""
    live = [rec.estimates[r] for r in ROUTES if rec.estimates[r].feasible]
    lo = min([0.0] + [e.p10 for e in live])
    hi = max([1.0] + [e.p90 for e in live])
    span = (hi - lo) or 1.0

    def pos(v: float) -> float:
        return (v - lo) / span * 100

    # explain() says when repair is out only because there is nothing wrong with the phone
    nothing_to_fix = any(line.startswith("Repair not applicable") for line in rec.explanation)
    rows = []
    for r in ROUTES:
        e = rec.estimates[r]
        name = escape(ROUTE_LABELS[r])
        if not e.feasible:
            reason = T["route_nothing_to_fix"] if r == "repair" and nothing_to_fix else T["route_not_possible"]
            rows.append(
                f'<div class="um-row none"><div class="name">{name}</div>'
                f'<div class="um-track">{reason}</div></div>'
            )
            continue
        state = ("lean" if rec.uncertain else "best") if r == rec.best else ""
        tag = ""
        if state:
            tag = f'<span class="tag">{T["route_lean_tag"] if rec.uncertain else T["route_best_tag"]}</span>'
        left, right, mid = pos(e.p10), pos(e.p90), pos(e.p50)
        width = max(right - left, 0.6)
        # labels on the right half grow leftward from the mark, so they never run off a narrow screen
        side = " flip" if mid > 50 else ""
        zero = f'<div class="um-zero" style="left:{pos(0):.2f}%" title="{T["zero"]}"></div>' if lo < 0 else ""
        rows.append(
            f'<div class="um-row {state}">'
            f'<div class="name">{name}<span class="sub">{T["route_wins"].format(n=runs(e.p_best))}</span>{tag}</div>'
            f'<div class="um-track" aria-label="{name}: {T["route_low"]} {inr(e.p10)}, '
            f'{T["route_likely"]} {inr(e.p50)}, {T["route_high"]} {inr(e.p90)}">'
            f'{zero}<div class="um-bar" style="left:{left:.2f}%;width:{width:.2f}%"></div>'
            f'<div class="um-mark" style="left:{mid:.2f}%"></div>'
            f'<div class="um-likely{side}" style="left:{mid:.2f}%">{inr(e.p50)}</div></div>'
            f'<div class="um-ends"><span>{T["route_low"]} {inr(e.p10)}</span>'
            f'<span>{T["route_high"]} {inr(e.p90)}</span></div></div>'
        )
    return '<div class="um-ranges">' + "".join(rows) + "</div>"


def why(lines: list[str], notes: list[str]) -> str:
    items = "".join(f"<li>{escape(line)}</li>" for line in lines)
    html = f'<ul class="um-why">{items}</ul>'
    if notes:
        html += (f'<div class="um-notes"><p><b>{T["notes_heading"]}</b></p>'
                 + "".join(f"<p>{escape(n)}</p>" for n in notes) + "</div>")
    return html


def copies(results: dict, current: str) -> str:
    """One carbon copy per repair channel for the same phone."""
    cards = []
    for channel, rec in results.items():
        e = rec.estimates[rec.best]
        repair = rec.estimates["repair"]
        repair_line = inr(repair.p50) if repair.feasible else T["route_not_possible"]
        flag = f'<span class="flag">{escape(T["verdict_close"])}</span>' if rec.uncertain else ""
        lead = T["verdict_leaning"] if rec.uncertain else T["verdict_recommended"]
        here = f'<span class="here">{T["compare_entered"]}</span>' if channel == current else ""
        cards.append(
            f'<div class="um-copy{" close" if rec.uncertain else ""}{" current" if channel == current else ""}">{here}'
            f"<h4>{escape(CHANNEL_LABELS[channel])}</h4>{flag}"
            f'<p class="c">{lead}</p><p class="r">{escape(ROUTE_LABELS[rec.best])}</p>'
            f'<p class="v">{inr(e.p50)}</p>'
            f'<p class="c">{T["verdict_runs"].format(n=runs(rec.confidence))}</p>'
            f'<p class="c">{T["compare_repair"]}: <b>{repair_line}</b></p></div>'
        )
    return '<div class="um-copies">' + "".join(cards) + "</div>"


def panel(kind: str, body: str, title: str = "") -> str:
    head = f"<h4>{escape(title)}</h4>" if title else ""
    return f'<div class="um-{kind}">{head}<p>{escape(body)}</p></div>'


def slip(device, rec, placeholder: bool) -> str:
    """Plain-text customer slip with the same content as report.card(), in Indian rupees."""
    phone = f"{device.brand} {device.model}".strip() or T["slip_unnamed"]
    best = rec.estimates[rec.best]
    if rec.uncertain:
        verdict = f"{T['verdict_close']} {T['verdict_leaning']}: {ROUTE_LABELS[rec.best]}, {inr(best.p50)}."
    else:
        verdict = f"{T['verdict_recommended']}: {ROUTE_LABELS[rec.best]}, {inr(best.p50)}."
    lines = [f"{T['slip_phone']}: {phone}", ""]
    if placeholder:
        lines += [T["slip_placeholder"], ""]
    lines += [
        verdict,
        T["verdict_range"].format(low=inr(best.p10), high=inr(best.p90)) + ".",
        T["verdict_runs"].format(n=runs(rec.confidence)) + ".",
        T["verdict_channel"].format(channel=CHANNEL_LABELS[rec.channel]) + ".",
        "",
    ]
    width = max(len(label) for label in ROUTE_LABELS.values()) + 2
    cols = T["slip_cols"]
    lines.append(cols[0].ljust(width) + "".join(c.rjust(11) for c in cols[1:]))
    for r in ROUTES:
        e = rec.estimates[r]
        cells = ([inr(e.p10), inr(e.p50), inr(e.p90), T["slip_runs"].format(n=runs(e.p_best))] if e.feasible
                 else ["", "", "", T["slip_not_possible"]])
        lines.append(ROUTE_LABELS[r].ljust(width) + "".join(c.rjust(11) for c in cells))
    why, notes = split_notes(rec)
    lines += ["", T["why_heading"] + ":"] + [f"- {line}" for line in why]
    if notes:
        lines += ["", T["notes_heading"] + ":"] + [f"- {n}" for n in notes]
    return "\n".join(lines) + "\n"


def printable(slip_text: str, placeholder: bool) -> str:
    """Stand-alone one-page slip, with the hand font embedded so it prints offline."""
    font = base64.b64encode((FONTS / "CourierPrime-400.woff2").read_bytes()).decode()
    bold = base64.b64encode((FONTS / "CourierPrime-700.woff2").read_bytes()).decode()
    note = f'<p class="ph">{escape(T["slip_placeholder"])}</p>' if placeholder else ""
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>UrbanMine slip</title>
<style>
@font-face{{font-family:"Courier Prime";src:url(data:font/woff2;base64,{font}) format("woff2");font-weight:400}}
@font-face{{font-family:"Courier Prime";src:url(data:font/woff2;base64,{bold}) format("woff2");font-weight:700}}
body{{font-family:"Courier Prime",monospace;color:#111;max-width:720px;margin:24px auto;padding:0 20px}}
h1{{font-size:28px;border-bottom:3px double #111;padding-bottom:6px;margin:0 0 14px}}
pre{{white-space:pre-wrap;font:inherit;font-size:15px;line-height:1.45}}
.ph{{border:2px dashed #111;padding:6px 10px;font-weight:700}}
@page{{margin:16mm}}
</style></head><body><h1>UrbanMine</h1>{note}<pre>{escape(slip_text)}</pre></body></html>"""
