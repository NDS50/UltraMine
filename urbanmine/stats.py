"""Small-sample statistics for the evaluation.

With 20-30 devices, point scores alone can mislead, so every headline
number is reported with a bootstrap 95 % interval, and paired comparisons
use exact tests that stay valid at small n:

- McNemar exact test: do two methods differ in route agreement on the
  same devices? Only devices where exactly one method is right count.
- Sign test: is one method's absolute valuation error smaller than the
  other's on the same devices more often than chance?

Pure python and numpy so results do not depend on extra packages.
"""

from __future__ import annotations

from math import comb
from typing import Callable, Sequence

import numpy as np


def binom_two_sided(k: int, n: int) -> float:
    """Exact two-sided binomial p-value for k successes in n trials at p=0.5."""
    if n == 0:
        return 1.0
    k = min(k, n - k)
    tail = sum(comb(n, i) for i in range(0, k + 1)) / 2**n
    return float(min(1.0, 2 * tail))


def mcnemar_exact(truth: Sequence[str], a: Sequence[str], b: Sequence[str]) -> dict:
    """Compare two methods' route agreement on the same devices."""
    a_only = sum(1 for t, x, y in zip(truth, a, b) if x == t and y != t)
    b_only = sum(1 for t, x, y in zip(truth, a, b) if y == t and x != t)
    return {"a_right_b_wrong": a_only, "b_right_a_wrong": b_only,
            "p_value": binom_two_sided(a_only, a_only + b_only)}


def sign_test(errors_a: Sequence[float], errors_b: Sequence[float]) -> dict:
    """Paired sign test on absolute errors; ties are dropped."""
    pairs = [(x, y) for x, y in zip(errors_a, errors_b) if _ok(x) and _ok(y)]
    a_better = sum(1 for x, y in pairs if x < y)
    b_better = sum(1 for x, y in pairs if y < x)
    return {"a_smaller_error": a_better, "b_smaller_error": b_better, "ties": len(pairs) - a_better - b_better,
            "p_value": binom_two_sided(a_better, a_better + b_better)}


def bootstrap_ci(values: Sequence, statistic: Callable[[np.ndarray], float], n_boot: int = 2000,
                 seed: int = 7, level: float = 0.95) -> tuple[float, float]:
    """Percentile bootstrap interval for ``statistic`` over resampled rows.

    ``values`` is a sequence of rows (tuples are fine); ``statistic`` gets an
    array of resampled rows and returns a number.
    """
    rows = np.asarray(values, dtype=object)
    if len(rows) == 0:
        return (float("nan"), float("nan"))
    rng = np.random.default_rng(seed)
    stats = []
    for _ in range(n_boot):
        sample = rows[rng.integers(0, len(rows), size=len(rows))]
        value = statistic(sample)
        if value == value:  # skip NaN
            stats.append(value)
    if not stats:
        return (float("nan"), float("nan"))
    lo, hi = np.percentile(stats, [(1 - level) / 2 * 100, (1 + level) / 2 * 100])
    return (float(lo), float(hi))


def agreement_ci(truth: Sequence[str], pred: Sequence[str], **kw) -> tuple[float, float]:
    rows = list(zip(truth, pred))
    return bootstrap_ci(rows, lambda s: float(np.mean([t == p for t, p in s])), **kw)


def mae_ci(truth: Sequence[float], pred: Sequence[float], **kw) -> tuple[float, float]:
    rows = [(t, p) for t, p in zip(truth, pred) if _ok(t) and _ok(p)]
    return bootstrap_ci(rows, lambda s: float(np.mean([abs(float(t) - float(p)) for t, p in s])), **kw)


def _ok(x) -> bool:
    if x is None:
        return False
    try:
        return not np.isnan(float(x))
    except (TypeError, ValueError):
        return False
