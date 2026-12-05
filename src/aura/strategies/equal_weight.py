"""Equal-weight NIFTY 50 benchmark, rebalanced monthly.

Schedule: at the close of the first session of the range, and at the close of the last
session of each calendar month, the target for every index member with a price that
session is ``invested_fraction`` x equity / number of such members. Orders fill at the next
session's open (the first session of the month). Holdings more than ``band`` away from
target are traded back to it; securities no longer members are sold. Positions are whole
shares, so with small capital an expensive stock may get none (rejected: below_one_share).
Total-adjusted prices: a total-return benchmark. Same costs and timing as every strategy.
"""
from __future__ import annotations

from aura.strategies.base import Strategy


class EqualWeight(Strategy):
    def __init__(self, invested_fraction: float = 1.0, band: float = 0.20, name: str | None = None):
        if not 0 < invested_fraction <= 1:
            raise ValueError("invested_fraction must be in (0, 1]")
        self.invested_fraction, self.band = invested_fraction, band
        self.name = name or f"equal_weight_{round(invested_fraction * 100)}pct"
        self._started = False

    def reset(self) -> None:
        self._started = False

    def _rebalance_due(self, ctx) -> bool:
        if not self._started:
            return True
        nxt = ctx._market.sessions[ctx.session_index + 1]
        return nxt.month != ctx.date.month

    def on_close(self, ctx) -> None:
        if not self._rebalance_due(ctx):
            return
        self._started = True
        targets = sorted(ctx.tradable)
        if not targets:
            return
        target = self.invested_fraction * ctx.equity / len(targets)
        for sid, pos in ctx.positions.items():
            if sid not in ctx.members:
                ctx.sell(sid, 1.0, reason="rebalance_not_member")
            elif pos.value > target * (1 + self.band):
                ctx.sell(sid, (pos.value - target) / pos.value, reason="rebalance_trim")
        for sid in targets:
            held = ctx.positions.get(sid)
            value = held.value if held else 0.0
            if value < target * (1 - self.band):
                ctx.buy(sid, target - value, reason="rebalance_add", allow_add=True)
