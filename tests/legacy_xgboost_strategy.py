"""FROZEN verbatim copy of src/aura/strategies/xgboost_strategy.py at commit e46cfcb (Phase 2.1).

Kept only so tests can prove the refactored XGBoostStrategy (now a PredictionStrategy) makes
identical decisions, fills, equity curves and accounting. Never edit this file.
"""
from __future__ import annotations

import pandas as pd

from aura.models import features as F
from aura.strategies.base import Strategy


class LegacyXGBoostStrategy(Strategy):
    name = "xgboost"

    def __init__(self, model, horizon: int = 5, min_prob: float = 0.5, top_k: int = 3, atr_multiple: float = 2.0):
        self.model, self.horizon, self.min_prob, self.top_k = model, horizon, min_prob, top_k
        self.atr_multiple = atr_multiple
        self.predictions: list = []

    def reset(self) -> None:
        self.predictions = []

    def on_close(self, ctx) -> None:
        for sid, pos in ctx.positions.items():
            # Entered at the open of session e; exit at the open of e + horizon.
            if ctx.session_index - pos.entry_session >= self.horizon - 1:
                ctx.sell(sid, reason="horizon_exit")
        panels = {k: ctx.panel(k) for k in ("adj_open", "adj_high", "adj_low", "adj_close", "adj_volume")}
        feats = F.compute(panels, ctx.index_levels()["close"], ctx.member_panel())
        today = pd.DataFrame({name: feats[name].iloc[-1] for name in F.FEATURES})
        today = today.loc[today.index.intersection(sorted(ctx.tradable))]
        if today.empty:
            return
        prob = pd.Series(self.model.predict(today), index=today.index)
        self.predictions.extend({"trade_date": ctx.date, "security_id": int(s), "prob": float(p)}
                                for s, p in prob.items())
        atr = feats["atr_pct_14"].iloc[-1]
        close = panels["adj_close"].iloc[-1]
        picks = prob[(prob >= self.min_prob) & ~prob.index.isin(list(ctx.positions))]
        for sid in picks.sort_values(ascending=False).index[: self.top_k]:
            a = atr.get(sid)
            if a is None or not a > 0:
                continue
            dist = self.atr_multiple * a
            ctx.buy(int(sid), ctx.constraints.risk_per_trade_fraction * ctx.equity / dist,
                    stop_adj=close[sid] * (1 - dist), reason="xgb_entry")
