"""Trading rule for the XGBoost model (fixed in advance, not tuned on any test range).

At each close (data up to that close only), features are computed for the index members
with a price that session; the model gives each a probability that the 5-session forward
return beats the cost hurdle. Members not held, with probability >= ``min_prob``, are ranked
by probability and the best ``top_k`` are bought at the next open.

Sizing and protection are those of the rule-based baseline: stop = close - 2 x ATR(14),
position value = risk budget x equity / stop distance, capped by the engine's limits.
Exit: after ``horizon`` sessions (sold at the open of session entry + horizon, matching
the target), or at the stop, whichever comes first.

Since Phase 3 the rule itself lives in ``PredictionStrategy``; this class only supplies the
scores. tests/test_prediction_strategy.py checks it against a frozen copy of the Phase 2.1
class (identical decisions, fills, equity curves and accounting).
"""
from __future__ import annotations

import pandas as pd

from aura.models import features as F
from aura.strategies.prediction import PredictionStrategy


class XGBoostStrategy(PredictionStrategy):
    name = "xgboost"
    score_column = "prob"
    entry_reason = "xgb_entry"

    def __init__(self, model, horizon: int = 5, min_prob: float = 0.5, top_k: int = 3, atr_multiple: float = 2.0):
        super().__init__(horizon, min_prob, top_k, atr_multiple)
        self.model, self.min_prob = model, min_prob

    def score(self, ctx, panels: dict, feats: dict) -> pd.Series:
        today = pd.DataFrame({name: feats[name].iloc[-1] for name in F.FEATURES})
        today = today.loc[today.index.intersection(sorted(ctx.tradable))]
        if today.empty:
            return pd.Series(dtype=float)
        return pd.Series(self.model.predict(today), index=today.index)
