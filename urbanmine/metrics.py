"""Evaluation metrics: route agreement and valuation error."""

from __future__ import annotations

from collections import Counter

import numpy as np

from .schema import ROUTES


def accuracy(truth: list[str], pred: list[str]) -> float:
    if not truth:
        return float("nan")
    return sum(t == p for t, p in zip(truth, pred)) / len(truth)


def cohens_kappa(truth: list[str], pred: list[str], labels=ROUTES) -> float:
    """Agreement corrected for chance (1 = perfect, 0 = chance level)."""
    n = len(truth)
    if n == 0:
        return float("nan")
    po = accuracy(truth, pred)
    ct, cp = Counter(truth), Counter(pred)
    pe = sum(ct[l] * cp[l] for l in labels) / (n * n)
    if pe == 1.0:
        return 1.0 if po == 1.0 else 0.0
    return (po - pe) / (1.0 - pe)


def confusion(truth: list[str], pred: list[str], labels=ROUTES) -> dict[str, dict[str, int]]:
    table = {t: {p: 0 for p in labels} for t in labels}
    for t, p in zip(truth, pred):
        if t in table and p in table[t]:
            table[t][p] += 1
    return table


def mae(truth, pred) -> float:
    pairs = [(t, p) for t, p in zip(truth, pred) if t is not None and p is not None and not _nan(t) and not _nan(p)]
    if not pairs:
        return float("nan")
    return float(np.mean([abs(t - p) for t, p in pairs]))


def _nan(x) -> bool:
    try:
        return bool(np.isnan(x))
    except TypeError:
        return False
