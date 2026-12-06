"""Common interface of every Phase 3 model: ``predict(X)`` on raw windows.

``X`` is (n, window, len(INPUT_FEATURES)) as built by ``aura.models.sequences`` (market
channels raw). Each predictor applies its own training-fitted scaler, so the strategy and
the batch evaluation call exactly the same code. Scores are predicted standardised excess
returns: higher means a better expected 10-session return relative to the constituents.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass
class SeedAverage:
    """The pre-registered reported model: the mean score of the same configuration trained
    with several seeds (one model, not an ensemble of different models)."""
    members: list
    name: str

    @property
    def window(self) -> int:
        return self.members[0].window

    def predict(self, X: np.ndarray) -> np.ndarray:
        return np.mean([m.predict(X) for m in self.members], axis=0)
