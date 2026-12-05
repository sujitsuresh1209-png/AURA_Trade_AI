"""NIFTY 50 index buy-and-hold reference.

Built from the gateway's index levels (NSE's official NIFTY 50 *price* index: dividends not
included). Timing matches the strategies: nothing is invested on the first session (a
decision at its close fills at the next open), so the reference invests at the second
session's open and is valued at each close. It is a reference, not a tradable strategy: no
costs, no slippage, no tracking error. The NIFTY 50 Total Return Index is not available
(PHASE2_REPORT.md, section 5).
"""
from __future__ import annotations

import pandas as pd

from aura.backtesting import metrics
from aura.backtesting.results import BacktestResult


def index_buy_and_hold(data, initial_capital: float = 100_000.0) -> BacktestResult:
    idx = data.index_levels.reset_index(drop=True)
    if len(idx) < 2:
        raise ValueError("the range needs at least two sessions")
    if pd.isna(idx.loc[1, "open"]):
        raise ValueError(f"no index open on {idx.loc[1, 'trade_date']}")
    units = initial_capital / idx.loc[1, "open"]
    eq = [initial_capital] + [units * c for c in idx["close"].iloc[1:]]
    equity = pd.DataFrame({"trade_date": idx["trade_date"], "cash": [initial_capital] + [0.0] * (len(idx) - 1),
                           "invested": [0.0] + eq[1:], "equity": eq, "positions": [0] + [1] * (len(idx) - 1)})
    empty_f = pd.DataFrame(columns=["traded_value", "brokerage", "fees_total", "slippage_cost"])
    empty_t = pd.DataFrame(columns=["net_pnl", "gross_pnl", "holding_sessions"])
    m = metrics.compute(equity, empty_t, empty_f, initial_capital)
    config = {"strategy": "nifty50_price_index_buy_and_hold", "index": data.index_name, "start": str(data.start),
              "end": str(data.end), "return_type": "price return (no dividends)", "costs_enabled": False,
              "note": "reference only: an index is not directly tradable; no costs or tracking error"}
    return BacktestResult(config["strategy"], data.start, data.end, equity, empty_f,
                          pd.DataFrame(columns=["order_id", "trade_date", "security_id", "symbol", "side", "reason",
                                                "detail"]), empty_t, m, config)
