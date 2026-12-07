"""B3: a learned baseline.

One ridge regression per route, fitted on technician values from the dev
split only. The route with the highest predicted value wins. It answers a
fair question: does the transparent cost model beat a plain statistical
model trained on the same few devices?

Pure numpy, so it runs anywhere the rest of the project runs.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .schema import ROUTES, SCREEN_STATES, Device

FEATURES = (
    ["age_months", "launch_price_inr", "working_used_price_inr", "battery_health_pct", "weight_g"]
    + ["powers_on", "charging_port_ok", "camera_ok", "speaker_mic_ok", "back_panel_damaged", "water_damage"]
    + ["board_fault_yes", "board_fault_unknown"]
    + [f"screen_{s}" for s in SCREEN_STATES]
)


def featurize(d: Device) -> np.ndarray:
    battery = d.battery_health_pct if d.battery_health_pct is not None else 0.0
    return np.array(
        [d.age_months, d.launch_price_inr, d.working_used_price_inr, battery, d.weight_g]
        + [float(d.powers_on), float(d.charging_port_ok), float(d.camera_ok), float(d.speaker_mic_ok),
           float(d.back_panel_damaged), float(d.water_damage)]
        + [float(d.board_fault is True), float(d.board_fault is None)]
        + [float(d.screen == s) for s in SCREEN_STATES],
        dtype=float,
    )


class RidgeRouteModel:
    def __init__(self, alpha: float = 1.0):
        self.alpha = alpha
        self.mean_: np.ndarray | None = None
        self.scale_: np.ndarray | None = None
        self.weights_: dict[str, np.ndarray] = {}

    def fit(self, frame: pd.DataFrame) -> "RidgeRouteModel":
        devices = [Device.from_row(r) for _, r in frame.iterrows()]
        X = np.vstack([featurize(d) for d in devices])
        self.mean_ = X.mean(axis=0)
        self.scale_ = np.where(X.std(axis=0) == 0, 1.0, X.std(axis=0))
        Z = np.hstack([(X - self.mean_) / self.scale_, np.ones((len(X), 1))])
        penalty = self.alpha * np.eye(Z.shape[1])
        penalty[-1, -1] = 0.0  # do not shrink the intercept
        for route in ROUTES:
            y = pd.to_numeric(frame[f"tech_value_{route}_inr"], errors="coerce").to_numpy(dtype=float)
            keep = ~np.isnan(y)
            if keep.sum() < 3:
                continue
            Zk, yk = Z[keep], y[keep]
            self.weights_[route] = np.linalg.solve(Zk.T @ Zk + penalty, Zk.T @ yk)
        if not self.weights_:
            raise ValueError("no technician values to fit on")
        return self

    def predict_values(self, d: Device) -> dict[str, float]:
        if self.mean_ is None:
            raise RuntimeError("model is not fitted")
        z = np.append((featurize(d) - self.mean_) / self.scale_, 1.0)
        return {r: float(z @ w) for r, w in self.weights_.items()}

    def predict_route(self, d: Device) -> str:
        values = self.predict_values(d)
        return max(values, key=values.get)
