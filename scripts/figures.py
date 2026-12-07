"""Charts for the poster and slides, drawn from the results files.

Usage:
    python scripts/figures.py [--results results/] [--out results/figures/]

Reads summary.json and per_device.csv (from evaluate.py) and, when present,
sensitivity.csv (from sensitivity.py). Writes PNG files at 200 dpi.
Charts carry no names, institution or logos, so they are safe for slides.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROUTES = ("repair", "asis", "parts", "recycle")
LABELS = {"urbanmine": "UrbanMine", "b1_fifty_rule": "50 % rule", "b2_questionnaire": "Questionnaire",
          "b3_ridge": "Regression"}
INK, ACCENT, MUTED = "#1f2933", "#0f766e", "#9aa5b1"
COLORS = {"urbanmine": ACCENT, "b1_fifty_rule": "#cbd2d9", "b2_questionnaire": "#9aa5b1", "b3_ridge": "#616e7c"}


def _style(ax):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.tick_params(colors=INK)
    ax.yaxis.label.set_color(INK)
    ax.xaxis.label.set_color(INK)


def agreement_chart(summary: dict, out: Path) -> None:
    names = [n for n in LABELS if n in summary]
    vals = [summary[n]["route_agreement"] for n in names]
    lo = [v - summary[n]["route_agreement_ci95"][0] for n, v in zip(names, vals)]
    hi = [summary[n]["route_agreement_ci95"][1] - v for n, v in zip(names, vals)]
    fig, ax = plt.subplots(figsize=(6, 3.6))
    colors = [ACCENT if n == "urbanmine" else MUTED for n in names]
    ax.bar([LABELS[n] for n in names], vals, color=colors, yerr=[lo, hi], capsize=4, ecolor=INK)
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("Agreement with technician route")
    ax.set_title(f"Route agreement on {summary['n_with_tech_route']} held-out devices (95 % CI)", color=INK, fontsize=10)
    _style(ax)
    fig.tight_layout()
    fig.savefig(out / "route_agreement.png", dpi=200)
    plt.close(fig)


def mae_chart(summary: dict, out: Path) -> None:
    names = [n for n in LABELS if n in summary and "mae_inr" in summary[n]]
    x = np.arange(len(ROUTES))
    width = 0.8 / max(len(names), 1)
    fig, ax = plt.subplots(figsize=(6.5, 3.6))
    for i, n in enumerate(names):
        vals = [summary[n]["mae_inr"].get(k, {}).get("mae", np.nan) for k in ROUTES]
        ax.bar(x + i * width, vals, width, label=LABELS[n], color=COLORS[n])
    ax.set_xticks(x + width * (len(names) - 1) / 2, ["Repair", "As-is", "Parts", "Recycle"])
    ax.set_ylabel("Mean absolute error (INR)")
    ax.set_title("Valuation error against technician values (lower is better)", color=INK, fontsize=10)
    ax.legend(frameon=False, fontsize=8)
    _style(ax)
    fig.tight_layout()
    fig.savefig(out / "valuation_error.png", dpi=200)
    plt.close(fig)


def confusion_chart(summary: dict, out: Path) -> None:
    conf = summary["urbanmine"]["confusion"]
    grid = np.array([[conf[t][p] for p in ROUTES] for t in ROUTES])
    fig, ax = plt.subplots(figsize=(4.2, 3.8))
    ax.imshow(grid, cmap="Greens")
    ticks = ["Repair", "As-is", "Parts", "Recycle"]
    ax.set_xticks(range(4), ticks)
    ax.set_yticks(range(4), ticks)
    ax.set_xlabel("UrbanMine route")
    ax.set_ylabel("Technician route")
    for i in range(4):
        for j in range(4):
            ax.text(j, i, grid[i, j], ha="center", va="center", color=INK if grid[i, j] < grid.max() * 0.6 else "white")
    ax.set_title("Where the model and technician differ", color=INK, fontsize=10)
    fig.tight_layout()
    fig.savefig(out / "confusion.png", dpi=200)
    plt.close(fig)


def scatter_chart(per: pd.DataFrame, out: Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(7, 3.4))
    for ax, k, title in ((axes[0], "asis", "As-is value"), (axes[1], "parts", "Parts value")):
        t = pd.to_numeric(per[f"tech_value_{k}_inr"], errors="coerce")
        p = pd.to_numeric(per[f"urbanmine_{k}_inr"], errors="coerce")
        ok = t.notna() & p.notna()
        ax.scatter(t[ok], p[ok], color=ACCENT, s=18)
        top = float(max(t[ok].max(), p[ok].max(), 1)) if ok.any() else 1.0
        ax.plot([0, top], [0, top], color=MUTED, lw=1, ls="--")
        ax.set_xlabel("Technician (INR)")
        ax.set_ylabel("UrbanMine (INR)")
        ax.set_title(title, color=INK, fontsize=10)
        _style(ax)
    fig.tight_layout()
    fig.savefig(out / "estimate_vs_technician.png", dpi=200)
    plt.close(fig)


def sensitivity_chart(sens: pd.DataFrame, out: Path) -> None:
    pivot = sens.pivot_table(index="input", columns="direction", values="route_flips", aggfunc="first").fillna(0)
    pivot["total"] = pivot.sum(axis=1)
    pivot = pivot.sort_values("total")
    fig, ax = plt.subplots(figsize=(6.5, 3.8))
    y = np.arange(len(pivot))
    ax.barh(y, -pivot.get("down", 0), color=MUTED, label="input -20 %")
    ax.barh(y, pivot.get("up", 0), color=ACCENT, label="input +20 %")
    ax.set_yticks(y, [i.split(":", 1)[1] for i in pivot.index], fontsize=8)
    ax.axvline(0, color=INK, lw=0.8)
    ax.set_xlabel("Devices whose recommended route changes")
    ax.set_title("Which local inputs matter most", color=INK, fontsize=10)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{abs(int(v))}"))
    ax.legend(frameon=False, fontsize=8)
    _style(ax)
    fig.tight_layout()
    fig.savefig(out / "sensitivity.png", dpi=200)
    plt.close(fig)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default="results")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    res = Path(args.results)
    out = Path(args.out) if args.out else res / "figures"
    out.mkdir(parents=True, exist_ok=True)
    summary = json.loads((res / "summary.json").read_text(encoding="utf-8"))
    agreement_chart(summary, out)
    mae_chart(summary, out)
    confusion_chart(summary, out)
    scatter_chart(pd.read_csv(res / "per_device.csv"), out)
    if (res / "sensitivity.csv").exists():
        sensitivity_chart(pd.read_csv(res / "sensitivity.csv"), out)
    print("figures written to", out)


if __name__ == "__main__":
    main()
