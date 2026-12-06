"""Linear control: ridge regression on flattened, scaled windows.

If a sequence network cannot beat this on identical inputs, target and folds, its extra
complexity is not earning anything. Deterministic (closed-form solver).
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from sklearn.linear_model import Ridge

from aura.models.scaling import RobustScaler


@dataclass
class RidgeWindows:
    window: int
    alpha: float
    scaler: RobustScaler
    model: Ridge | None = None
    name: str = "linear"

    def fit(self, X: np.ndarray, y: np.ndarray) -> RidgeWindows:
        Z = self.scaler.transform(X).reshape(len(X), -1).astype(float)
        self.model = Ridge(alpha=self.alpha, solver="cholesky").fit(Z, y)
        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        Z = self.scaler.transform(X).reshape(len(X), -1).astype(float)
        return self.model.predict(Z)
