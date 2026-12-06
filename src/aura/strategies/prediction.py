"""Model-driven trading rule shared by every prediction model (fixed in advance).

At each close (data up to that close only), the model scores the index members with a price
that session. Members not held whose score is >= ``min_score`` are ranked by score and the
best ``top_k`` are bought at the next open.

Sizing and protection are those of the rule-based baseline: stop = close - 2 x ATR(14),
position value = risk budget x equity / stop distance, capped by the engine's limits.
Exit: after ``horizon`` sessions (sold at the open of session entry + horizon, matching
the target), or at the stop, whichever comes first.

The engine applies every portfolio limit, cost and accounting check: a model only supplies
scores, so it cannot bypass them. This rule was extracted unchanged from the Phase 2
``XGBoostStrategy``; tests/test_prediction_strategy.py proves that the refactored
``XGBoostStrategy`` gives identical decisions, fills, equity and accounting to a frozen copy
of the original.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from aura.models import features as F
from aura.models import sequences as S
from aura.strategies.base import Strategy

PANELS = ("adj_open", "adj_high", "adj_low", "adj_close", "adj_volume")


class PredictionStrategy(Strategy):
    name = "prediction"
    score_column = "score"
    entry_reason = "model_entry"

    def __init__(self, horizon: int, min_score: float, top_k: int = 3, atr_multiple: float = 2.0):
        self.horizon, self.min_score, self.top_k, self.atr_multiple = horizon, min_score, top_k, atr_multiple
        self.predictions: list = []

    def reset(self) -> None:
        self.predictions = []

    def score(self, ctx, panels: dict, feats: dict) -> pd.Series:  # pragma: no cover - interface
        """Scores for the members tradable at this close (index: security_id)."""
        raise NotImplementedError

    def on_close(self, ctx) -> None:
        for sid, pos in ctx.positions.items():
            # Entered at the open of session e; exit at the open of e + horizon.
            if ctx.session_index - pos.entry_session >= self.horizon - 1:
                ctx.sell(sid, reason="horizon_exit")
        panels = {k: ctx.panel(k) for k in PANELS}
        feats = F.compute(panels, ctx.index_levels()["close"], ctx.member_panel())
        score = self.score(ctx, panels, feats)
        if score is None or score.empty:
            return
        self.predictions.extend({"trade_date": ctx.date, "security_id": int(s), self.score_column: float(p)}
                                for s, p in score.items())
        atr = feats["atr_pct_14"].iloc[-1]
        close = panels["adj_close"].iloc[-1]
        picks = score[(score >= self.min_score) & ~score.index.isin(list(ctx.positions))]
        for sid in picks.sort_values(ascending=False).index[: self.top_k]:
            a = atr.get(sid)
            if a is None or not a > 0:
                continue
            dist = self.atr_multiple * a
            ctx.buy(int(sid), ctx.constraints.risk_per_trade_fraction * ctx.equity / dist,
                    stop_adj=close[sid] * (1 - dist), reason=self.entry_reason)


class SequenceModelStrategy(PredictionStrategy):
    """Phase 3: scores from a window predictor (``aura.models.predictors``). Inputs are
    rebuilt each day from the truncated view with the same function the batch dataset uses
    (``sequences.step_values``); members without a complete window are not scored."""
    entry_reason = "model_entry"

    def __init__(self, predictor, name: str, horizon: int = 10, min_score: float = 0.0, top_k: int = 3,
                 atr_multiple: float = 2.0):
        super().__init__(horizon, min_score, top_k, atr_multiple)
        self.predictor, self.name = predictor, name

    def score(self, ctx, panels: dict, feats: dict) -> pd.Series:
        L = self.predictor.window
        if ctx.session_index + 1 < L:
            return pd.Series(dtype=float)
        cols = panels["adj_close"].columns
        values = S.step_values(panels, ctx.index_levels()["close"], ctx.member_panel(), feats)
        last = values[-L:]
        sids = [s for s in cols if s in ctx.tradable]
        j = [cols.get_loc(s) for s in sids]
        win = last[:, j, :].transpose(1, 0, 2)
        ok = np.isfinite(win).all(axis=(1, 2))
        if not ok.any():
            return pd.Series(dtype=float)
        X = win[ok].astype("float32")
        return pd.Series(self.predictor.predict(X), index=[s for s, k in zip(sids, ok) if k])
