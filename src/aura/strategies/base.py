"""Strategy interface.

A strategy sees one ``aura.backtesting.engine.Context`` per session: data up to that
session's close, the portfolio, and the index members. It places orders with ``ctx.buy`` and
``ctx.sell``; they fill at the next session's open. It holds no data of its own beyond what
it derives from the contexts it has been given, so it cannot use the future.
"""
from __future__ import annotations


class Strategy:
    name = "strategy"

    def reset(self) -> None:
        """Called once before each run (each range starts fresh)."""

    def on_close(self, ctx) -> None:  # pragma: no cover - interface
        raise NotImplementedError


class CashOnly(Strategy):
    """Holds the initial capital in cash. No interest is credited (no verified rate is used)."""

    name = "cash"

    def on_close(self, ctx) -> None:
        return None
