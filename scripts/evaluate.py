"""Compare UrbanMine with the baselines on technician ground truth.

Usage:
    python scripts/evaluate.py --devices data/devices.csv --prices data/price_list.csv \
        [--params config/params_calibrated.json] [--split test] [--out results/]

Methods compared on the same devices:
    urbanmine   cost-aware model with uncertainty (this project)
    b1          fifty-percent repair rule
    b2          questionnaire depreciation price, always sells as-is
    b3          ridge regression per route, fitted on the dev split only

Writes results/report.md, results/summary.json and results/per_device.csv.
Follows docs/05_ANALYSIS_PLAN.md: bootstrap 95 % intervals, McNemar exact
tests for route agreement and sign tests for valuation error.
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
from urbanmine.stats import agreement_ci, mae_ci, mcnemar_exact, sign_test  # noqa: E402

METHODS = [("urbanmine", "urbanmine_route"), ("b1_fifty_rule", "b1_fifty_rule_route"),
           ("b2_questionnaire", "b2_questionnaire_route"), ("b3_ridge", "b3_ridge_route")]


def primary_rows(frame: pd.DataFrame) -> pd.DataFrame:
    """One row per device: the first technician's record. Extra rows are second opinions."""
    if "device_id" not in frame.columns:
        return frame
    return frame.drop_duplicates(subset="device_id", keep="first").reset_index(drop=True)


def evaluate(frame: pd.DataFrame, prices: PriceList, params: dict,
             ml: RidgeRouteModel | None = None) -> tuple[dict, pd.DataFrame]:
    rows = []
    started = time.perf_counter()
    for _, r in frame.iterrows():
        d = Device.from_row(r)
        rec = recommend(d, prices, params)
        b3_values = ml.predict_values(d) if ml else {}
        rows.append({
            "device_id": r.get("device_id"),
            "tier": d.tier,
            "case_type": _case_type(r.get("case_type")),
            "repair_channel": d.repair_channel,
            "tech_route": r.get("tech_route"),
            "urbanmine_route": rec.best,
            "urbanmine_confidence": round(rec.confidence, 3),
            "urbanmine_low_confidence": rec.uncertain,
            "b1_fifty_rule_route": baselines.fifty_percent_rule(d, prices, params),
            "b2_questionnaire_route": baselines.questionnaire_route(d, params),
            "b2_questionnaire_asis_inr": round(baselines.questionnaire_price(d, params)),
            "b3_ridge_route": ml.predict_route(d) if ml else None,
            **{f"urbanmine_{k}_inr": (None if v.p50 is None else round(v.p50)) for k, v in rec.estimates.items()},
            **{f"b3_ridge_{k}_inr": (round(b3_values[k]) if k in b3_values else None) for k in ROUTES},
            **{f"tech_value_{k}_inr": r.get(f"tech_value_{k}_inr") for k in ROUTES},
        })
    seconds = time.perf_counter() - started
    per = pd.DataFrame(rows)
    has_truth = per["tech_route"].notna()
    t = per.loc[has_truth, "tech_route"].tolist()

    summary = {"n_devices": int(len(per)), "n_with_tech_route": int(has_truth.sum()),
               "model_seconds_per_device": round(seconds / max(len(per), 1), 4),
               "tech_route_counts": per.loc[has_truth, "tech_route"].value_counts().to_dict()}
    active = [(n, c) for n, c in METHODS if per[c].notna().all()]
    for name, col in active:
        p = per.loc[has_truth, col].tolist()
        lo, hi = agreement_ci(t, p)
        summary[name] = {"route_agreement": accuracy(t, p), "route_agreement_ci95": [lo, hi],
                         "cohens_kappa": cohens_kappa(t, p), "confusion": confusion(t, p)}

    def value_errors(prefix: str) -> dict:
        out = {}
        for k in ROUTES:
            col = f"{prefix}_{k}_inr"
            if col not in per or per[col].isna().all():
                continue
            truth, pred = per[f"tech_value_{k}_inr"].tolist(), per[col].tolist()
            out[k] = {"mae": mae(truth, pred), "ci95": list(mae_ci(truth, pred))}
        return out

    summary["urbanmine"]["mae_inr"] = value_errors("urbanmine")
    if "b3_ridge" in summary:
        summary["b3_ridge"]["mae_inr"] = value_errors("b3_ridge")
    asis_truth = per["tech_value_asis_inr"].tolist()
    summary["b2_questionnaire"]["mae_inr"] = {
        "asis": {"mae": mae(asis_truth, per["b2_questionnaire_asis_inr"].tolist()),
                 "ci95": list(mae_ci(asis_truth, per["b2_questionnaire_asis_inr"].tolist()))}}

    # Paired tests, UrbanMine against each baseline (docs/05_ANALYSIS_PLAN.md, H1 and H2)
    um = per.loc[has_truth, "urbanmine_route"].tolist()
    summary["tests"] = {}
    for name, col in active[1:]:
        summary["tests"][f"route_agreement_urbanmine_vs_{name}"] = mcnemar_exact(t, um, per.loc[has_truth, col].tolist())
    err_um = (per["urbanmine_asis_inr"] - pd.to_numeric(per["tech_value_asis_inr"], errors="coerce")).abs()
    err_b2 = (per["b2_questionnaire_asis_inr"] - pd.to_numeric(per["tech_value_asis_inr"], errors="coerce")).abs()
    summary["tests"]["asis_error_urbanmine_vs_b2_questionnaire"] = sign_test(err_um.tolist(), err_b2.tolist())
    return summary, per


def _case_type(value) -> str:
    """Blank means a phone seen in person (records made before case_type existed)."""
    text = "" if value is None or value != value else str(value).strip().lower()
    return text or "real_phone"


def by_case_type(frame: pd.DataFrame, prices: PriceList, params: dict,
                 ml: RidgeRouteModel | None = None, min_cases: int = 3) -> dict:
    """Separate results for real phones and scenario cards (docs/05_ANALYSIS_PLAN.md).

    Only run when both kinds are present; each part needs at least ``min_cases``
    devices with a technician route.
    """
    kinds = frame.get("case_type", pd.Series(dtype=str)).map(_case_type) if "case_type" in frame else None
    if kinds is None or kinds.nunique() < 2:
        return {}
    out = {}
    for kind in sorted(kinds.unique()):
        part = frame[kinds == kind]
        if part["tech_route"].notna().sum() < min_cases:
            out[kind] = {"skipped": f"fewer than {min_cases} devices with a technician route"}
            continue
        out[kind], _ = evaluate(part, prices, params, ml)
    return out


def _fmt(x, digits=2):
    return "n/a" if x is None or x != x else f"{x:.{digits}f}"


def _inr(x):
    return "n/a" if x is None or x != x else f"{x:,.0f}"


def to_markdown(summary: dict, label: str) -> str:
    names = [n for n, _ in METHODS if n in summary]
    lines = [f"# UrbanMine evaluation ({label})", "",
             f"Devices: {summary['n_devices']} (with technician route: {summary['n_with_tech_route']}). "
             f"Technician routes: {summary['tech_route_counts']}.", "",
             "## Route agreement with the technician", "",
             "| Method | Agreement | 95 % CI | Cohen's kappa |", "|---|---|---|---|"]
    for name in names:
        s = summary[name]
        lo, hi = s["route_agreement_ci95"]
        lines.append(f"| {name} | {_fmt(s['route_agreement'])} | {_fmt(lo)} to {_fmt(hi)} | {_fmt(s['cohens_kappa'])} |")
    lines += ["", "## Mean absolute valuation error vs technician (INR)", "",
              "| Route | " + " | ".join(n for n in names if "mae_inr" in summary[n]) + " |",
              "|---" * (1 + sum("mae_inr" in summary[n] for n in names)) + "|"]
    for k in ROUTES:
        cells = []
        for n in names:
            if "mae_inr" not in summary[n]:
                continue
            e = summary[n]["mae_inr"].get(k)
            cells.append("n/a" if not e else f"{_inr(e['mae'])} ({_inr(e['ci95'][0])} to {_inr(e['ci95'][1])})")
        lines.append(f"| {k} | " + " | ".join(cells) + " |")
    lines += ["", "## Paired tests", "", "| Comparison | Counts | Exact p |", "|---|---|---|"]
    for name, res in summary["tests"].items():
        counts = ", ".join(f"{k}={v}" for k, v in res.items() if k != "p_value")
        lines.append(f"| {name} | {counts} | {_fmt(res['p_value'], 3)} |")
    lines += ["", "## Confusion matrix, UrbanMine (rows = technician, columns = model)", "",
              "| | " + " | ".join(ROUTES) + " |", "|---" * (len(ROUTES) + 1) + "|"]
    for t, row in summary["urbanmine"]["confusion"].items():
        lines.append(f"| {t} | " + " | ".join(str(row[p]) for p in ROUTES) + " |")
    lines += ["", f"Model time per device: {summary['model_seconds_per_device']} s (computation only; "
              "see scripts/timing_summary.py for the human decision-time study).",
              "", "With fewer than 30 test devices these are feasibility results. Report the intervals, not only the point values."]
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

    full = primary_rows(load_devices(args.devices))
    frame = full
    if args.split != "all" and "split" in frame.columns:
        frame = frame[frame["split"].astype(str).str.lower() == args.split]
    if frame.empty:
        sys.exit(f"no devices for split={args.split!r} in {args.devices}")

    ml = None
    if "split" in full.columns and args.split == "test":
        dev = full[full["split"].astype(str).str.lower() == "dev"]
        if len(dev) >= 8:
            ml = RidgeRouteModel(alpha=args.ridge_alpha).fit(dev)  # trained on dev only
        else:
            print("note: fewer than 8 dev devices, skipping the ridge baseline B3")

    prices = PriceList.from_csv(args.prices)
    params = load_params(args.params)
    summary, per = evaluate(frame, prices, params, ml)
    split_results = by_case_type(frame, prices, params, ml)

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    label = f"split={args.split}, devices={Path(args.devices).name}, params={Path(args.params).name}"
    (out / "report.md").write_text(to_markdown(summary, label), encoding="utf-8")
    (out / "summary.json").write_text(json.dumps(summary, indent=2, default=str), encoding="utf-8")
    per.to_csv(out / "per_device.csv", index=False)
    for kind, res in split_results.items():
        if "skipped" in res:
            print(f"{kind}: skipped ({res['skipped']})")
            continue
        (out / f"report_{kind}.md").write_text(to_markdown(res, f"{label}, case_type={kind}"), encoding="utf-8")
        (out / f"summary_{kind}.json").write_text(json.dumps(res, indent=2, default=str), encoding="utf-8")
    print(to_markdown(summary, label))
    print(f"written to {out}/")


if __name__ == "__main__":
    main()
