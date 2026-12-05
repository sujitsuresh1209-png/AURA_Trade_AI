"""Rule-based swing-trading baseline (transparent rules, fixed in advance, not optimised).

Entry, decided at a session's close and filled at the next open, for an index member with
a price that session and not already held, when ALL hold:
  1. close above its 20-session average, and 10-session average above the 20-session one;
  2. 14-session RSI between 50 and 70 (momentum, not overbought);
  3. 5-session return positive;
  4. market filter: NIFTY 50 close above its 20-session average.
Candidates are ranked by 20-session return; the best are bought while the limits allow.

Sizing: stop = close - 2 x ATR(14) on the adjusted scale. Position value = risk budget x
equity / stop distance, where stop distance = 2 x ATR(14) / close; the engine then caps it
at 10% of equity per stock and 60% in total. A gap through the stop fills at the open, so
the realised loss can exceed the risk budget (reported in the trades).

Exit: the stop (checked every session by the engine); close below the 10-session average;
or 10 sessions held. All exits fill at the next open (stops: within the bar).

Warm-up: the rules need 20 sessions of the range, so the first 20 sessions trade nothing.
"""
from __future__ import annotations

from aura.models import features as F
from aura.strategies.base import Strategy


class RuleBasedSwing(Strategy):
    name = "rule_based_swing"

    def __init__(self, atr_multiple: float = 2.0, max_hold: int = 10, rsi_low: float = 50, rsi_high: float = 70):
        self.atr_multiple, self.max_hold, self.rsi_low, self.rsi_high = atr_multiple, max_hold, rsi_low, rsi_high

    def on_close(self, ctx) -> None:
        c = ctx.panel("adj_close")
        if len(c) < 21:
            return
        s10, s20 = F.sma(c, 10).iloc[-1], F.sma(c, 20).iloc[-1]
        last = c.iloc[-1]
        # Exits.
        for sid, pos in ctx.positions.items():
            if ctx.session_index - pos.entry_session >= self.max_hold:
                ctx.sell(sid, reason="time_exit")
            elif sid in last.index and last[sid] < s10[sid]:
                ctx.sell(sid, reason="below_sma10")
        ix = ctx.index_levels()["close"]
        if not ix.iloc[-1] > ix.iloc[-20:].mean():
            return
        rsi = F.rsi(c, 14).iloc[-1]
        ret5 = (c.iloc[-1] / c.iloc[-6] - 1)
        ret20 = (c.iloc[-1] / c.iloc[-21] - 1)
        atr = F.atr_pct(ctx.panel("adj_high"), ctx.panel("adj_low"), c, 14).iloc[-1]
        ok = [sid for sid in ctx.tradable if sid not in ctx.positions
              and last[sid] > s20[sid] and s10[sid] > s20[sid]
              and self.rsi_low <= rsi[sid] <= self.rsi_high and ret5[sid] > 0 and atr[sid] > 0]
        for sid in sorted(ok, key=lambda s: -ret20[s]):
            dist = self.atr_multiple * atr[sid]
            value = ctx.constraints.risk_per_trade_fraction * ctx.equity / dist
            ctx.buy(sid, value, stop_adj=last[sid] * (1 - dist), reason="swing_entry")
