"""Same-target XGBoost research baseline (Phase 3; separate from the Phase 2 classifier).

Phase 2's ``xgboost_model`` (classifier on the 5-session hurdle label) and its results are
not touched. This baseline uses the Phase 3 target (10-session excess return, standardised
per session) and the Phase 3 inputs at the decision session only (the last step of the
window: XGBoost has no sequence structure), with the Phase 2 hyperparameter grid and a
pseudo-Huber objective matching the networks' Huber loss. One thread and a fixed seed:
deterministic.
"""
from __future__ import annotations

import itertools
from dataclasses import dataclass

import numpy as np
from xgboost import XGBRegressor

from aura.models.scaling import RobustScaler
from aura.models.xgboost_model import GRID

BASE_PARAMS = {"objective": "reg:pseudohubererror", "huber_slope": 1.0, "tree_method": "hist", "n_jobs": 1,
               "subsample": 0.8, "colsample_bytree": 0.8}


def grid() -> list[dict]:
    keys = sorted(GRID)
    return [dict(zip(keys, vals)) for vals in itertools.product(*(GRID[k] for k in keys))]


@dataclass
class XGBLastStep:
    window: int
    params: dict
    scaler: RobustScaler
    seed: int = 0
    model: XGBRegressor | None = None
    name: str = "xgboost_excess"

    def fit(self, X: np.ndarray, y: np.ndarray) -> XGBLastStep:
        self.model = XGBRegressor(**BASE_PARAMS, **self.params, random_state=self.seed)
        self.model.fit(self.scaler.transform(X)[:, -1, :], y)
        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        return self.model.predict(self.scaler.transform(X)[:, -1, :]).astype(float)
