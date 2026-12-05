"""XGBoost classifier for the swing target, with chronological model selection.

Determinism: one thread, fixed seed, histogram trees; the same data and parameters give
the same model (tests/test_models.py).

Model selection never looks at the test range. Given training rows (from earlier ranges
only), ``select_and_fit``:
  1. splits the training *sessions* chronologically: the last ``validation_fraction`` are
     validation, the earlier ones fitting data;
  2. purges ``purge_sessions`` sessions before the validation start (their labels overlap
     the validation period);
  3. fits every parameter set in the small fixed grid on the fitting rows and scores it by
     validation log-loss;
  4. refits the best parameter set on all training rows.
"""
from __future__ import annotations

import itertools
from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from sklearn.metrics import log_loss
from xgboost import XGBClassifier

from aura.models.features import FEATURES

BASE_PARAMS = {"objective": "binary:logistic", "tree_method": "hist", "n_jobs": 1, "subsample": 0.8,
               "colsample_bytree": 0.8, "eval_metric": "logloss"}
GRID = {"max_depth": [2, 3], "n_estimators": [100, 300], "learning_rate": [0.05], "min_child_weight": [5, 20]}


@dataclass
class FittedModel:
    model: XGBClassifier
    params: dict
    validation: list = field(default_factory=list)   # (params, validation log-loss) per grid point
    train_rows: int = 0
    train_sessions: tuple = ()
    base_rate: float = float("nan")
    fit_end: object = None          # last session of the fitting rows (model selection)
    validation_start: object = None  # first session of the validation rows

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        return self.model.predict_proba(X[FEATURES].astype(float))[:, 1]

    def importance(self) -> dict:
        return dict(zip(FEATURES, (float(v) for v in self.model.feature_importances_)))


def _fit(X: pd.DataFrame, y: pd.Series, params: dict, seed: int) -> XGBClassifier:
    m = XGBClassifier(**BASE_PARAMS, **params, random_state=seed)
    m.fit(X[FEATURES].astype(float), y.astype(int))
    return m


def grid():
    keys = sorted(GRID)
    return [dict(zip(keys, vals)) for vals in itertools.product(*(GRID[k] for k in keys))]


def select_and_fit(rows: pd.DataFrame, seed: int = 0, validation_fraction: float = 0.25,
                   purge_sessions: int = 6) -> FittedModel:
    """``rows``: trade_date, security_id, FEATURES..., label. Earlier ranges only."""
    rows = rows.dropna(subset=["label"]).sort_values(["trade_date", "security_id"]).reset_index(drop=True)
    sessions = sorted(set(rows["trade_date"]))
    if len(sessions) < 20 or rows["label"].nunique() < 2:
        raise ValueError(f"not enough training data ({len(sessions)} sessions, {len(rows)} rows)")
    cut = int(len(sessions) * (1 - validation_fraction))
    val_start = sessions[cut]
    fit_end = sessions[max(cut - purge_sessions, 1) - 1]
    fit = rows[rows["trade_date"] <= fit_end]
    val = rows[rows["trade_date"] >= val_start]
    scores = []
    for p in grid():
        m = _fit(fit, fit["label"], p, seed)
        prob = np.clip(m.predict_proba(val[FEATURES].astype(float))[:, 1], 1e-6, 1 - 1e-6)
        scores.append((p, float(log_loss(val["label"].astype(int), prob, labels=[0, 1]))))
    best = min(scores, key=lambda s: (s[1], str(s[0])))[0]
    model = _fit(rows, rows["label"], best, seed)
    return FittedModel(model, best, scores, len(rows), (sessions[0], sessions[-1]), float(rows["label"].mean()),
                       fit_end, val_start)
