"""Compare UrbanMine with the two baselines on technician ground truth.

Usage:
    python scripts/evaluate.py --devices data/devices.csv --prices data/price_list.csv \
        [--params config/params.json] [--split test] [--out results/]

Writes results/report.md and results/per_device.csv.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from urbanmine import baselines  # noqa: E402
from urbanmine.metrics import accuracy, cohens_kappa, confusion, mae  # noqa: E402
from urbanmine.ml_baseline import RidgeRouteModel  # noqa: E402
from urbanmine.model import load_params, recommend  # noqa: E402
from urbanmine.schema import ROUTES, Device, PriceList, load_devices  # noqa: E402


def evaluate(frame: pd.DataFrame, prices: PriceList, params: dict, ml: RidgeRouteModel | None = None) -> tuple[dict, pd.DataFrame]:
    rows = []
    started = time.perf_counter()
    for _, r in frame.iterrows():
        d = Device.from_row(r)
        rec = recommend(d, prices, params)
        rows.append(
            {
                "device_id": r.get("device_id"),
                "tech_route": r.get("tech_route"),
                "urbanmine_route": rec.best,
                "urbanmine_confidence": round(rec.confidence, 3),
                "b1_fifty_rule_route": baselines.fifty_percent_rule(d, prices, params),
                "b2_questionnaire_route": baselines.questionnaire_route(d, params),
                "b3_ridge_route": ml.predict_route(d) if ml else None,
                "b2_questionnaire_asis_inr": round(baselines.questionnaire_price(d, params)),
                **{f"urbanmine_{k}_inr": (None if v.p50 is None else round(v.p50)) for k, v in rec.estimates.items()},
                **{f"tech_value_{k}_inr": r.get(f"tech_value_{k}_inr") for k in ROUTES},
            }
        )
    seconds = time.perf_counter() - started
    per = pd.DataFrame(rows)
    has_truth = per["tech_route"].notna()
    t = per.loc[has_truth, "tech_route"].tolist()

    summary = {"n_devices": int(len(per)), "n_with_tech_route": int(has_truth.sum()),
               "model_seconds_per_device": round(seconds / max(len(per), 1), 3)}
    methods = [("urbanmine", "urbanmine_route"), ("b1_fifty_rule", "b1_fifty_rule_route"),
               ("b2_questionnaire", "b2_questionnaire_route")]
    if ml:
        methods.append(("b3_ridge", "b3_ridge_route"))
    for name, col in methods:
        p = per.loc[has_truth, col].tolist()
        summary[name] = {"route_agreement": accuracy(t, p), "cohens_kappa": cohens_kappa(t, p),
                         "confusion": confusion(t, p)}
    summary["urbanmine"]["mae_inr"] = {
        k: mae(per[f"tech_value_{k}_inr"].tolist(), per[f"urbanmine_{k}_inr"].tolist()) for k in ROUTES
    }
    summary["b2_questionnaire"]["mae_inr"] = {
        "asis": mae(per["tech_value_asis_inr"].tolist(), per["b2_questionnaire_asis_inr"].tolist())
    }
    return summary, per


def to_markdown(summary: dict, label: str) -> str:
    def f(x):
        return "n/a" if x != x else f"{x:.2f}"  # NaN check

    lines = [f"# UrbanMine evaluation ({label})", "",
             f"Devices: {summary['n_devices']} (with technician route: {summary['n_with_tech_route']})", "",
             "| Method | Route agreement | Cohen's kappa |", "|---|---|---|"]
    for name in [m for m in ("urbanmine", "b1_fifty_rule", "b2_questionnaire", "b3_ridge") if m in summary]:
        s = summary[name]
        lines.append(f"| {name} | {f(s['route_agreement'])} | {f(s['cohens_kappa'])} |")
    lines += ["", "Mean absolute error vs technician net value (INR)", "", "| Route | UrbanMine | B2 questionnaire |",
              "|---|---|---|"]
    for k in ROUTES:
        um = summary["urbanmine"]["mae_inr"][k]
        b2 = summary["b2_questionnaire"]["mae_inr"].get(k, float("nan"))
        lines.append(f"| {k} | {'n/a' if um != um else round(um)} | {'n/a' if b2 != b2 else round(b2)} |")
    lines += ["", "Confusion matrix, UrbanMine (rows = technician, columns = model)", "",
              "| | " + " | ".join(ROUTES) + " |", "|---" * (len(ROUTES) + 1) + "|"]
    for t, row in summary["urbanmine"]["confusion"].items():
        lines.append(f"| {t} | " + " | ".join(str(row[p]) for p in ROUTES) + " |")
    return "\n".join(lines) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--devices", default=str(ROOT / "data" / "devices.csv"))
    ap.add_argument("--prices", default=str(ROOT / "data" / "price_list.csv"))
    ap.add_argument("--params", default=str(ROOT / "config" / "params.json"))
    ap.add_argument("--split", default="test", help="dev, test or all")
    ap.add_argument("--out", default=str(ROOT / "results"))
    ap.add_argument("--ridge-alpha", type=float, default=3.0)
    args = ap.parse_args()

    full = load_devices(args.devices)
    frame = full
    if args.split != "all" and "split" in frame.columns:
        frame = frame[frame["split"].astype(str).str.lower() == args.split]
    if frame.empty:
        sys.exit(f"no devices for split={args.split!r} in {args.devices}")

    prices = PriceList.from_csv(args.prices)
    params = load_params(args.params)
    ml = None
    if "split" in full.columns and args.split != "dev":
        dev = full[full["split"].astype(str).str.lower() == "dev"]
        if len(dev) >= 8:
            ml = RidgeRouteModel(alpha=args.ridge_alpha).fit(dev)  # trained on dev only
        else:
            print("note: fewer than 8 dev devices, skipping the ridge baseline B3")
    summary, per = evaluate(frame, prices, params, ml)

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    label = f"split={args.split}, devices={Path(args.devices).name}"
    (out / "report.md").write_text(to_markdown(summary, label), encoding="utf-8")
    (out / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    per.to_csv(out / "per_device.csv", index=False)
    print(to_markdown(summary, label))
    print(f"written to {out}/")


if __name__ == "__main__":
    main()
