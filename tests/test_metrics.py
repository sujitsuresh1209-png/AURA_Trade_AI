"""Performance metrics on hand-made equity curves and trades (synthetic numbers)."""
import math

import pandas as pd
import pytest

from aura.backtesting import metrics


def _eq(values, invested=None, positions=None):
    n = len(values)
    inv = invested or [0.0] * n
    return pd.DataFrame({"equity": values, "invested": inv, "cash": [v - i for v, i in zip(values, inv)],
                         "positions": positions or [0] * n})


def test_returns_drawdown_and_ratios():
    eq = _eq([101.0, 99.0, 102.0, 100.0])
    fills = pd.DataFrame({"traded_value": [50.0, 50.0], "brokerage": [0.0, 0.0], "fees_total": [0.1, 0.1],
                          "slippage_cost": [0.05, 0.05]})
    trades = pd.DataFrame({"net_pnl": [3.0, -1.0, 2.0], "gross_pnl": [3.2, -0.8, 2.2],
                           "holding_sessions": [2, 4, 6]})
    m = metrics.compute(eq, trades, fills, 100.0)
    r = pd.Series([0.01, 99 / 101 - 1, 102 / 99 - 1, 100 / 102 - 1])
    assert m["total_return"] == pytest.approx(0.0)
    assert m["max_drawdown"] == pytest.approx(99 / 101 - 1)
    assert m["sharpe"] == pytest.approx(r.mean() / r.std(ddof=1) * math.sqrt(252))
    downside = math.sqrt((r.clip(upper=0) ** 2).mean())
    assert m["sortino"] == pytest.approx(r.mean() / downside * math.sqrt(252))
    assert not m["cagr_meaningful"]
    assert (m["trades"], m["win_rate"], m["avg_win"], m["avg_loss"]) == (3, pytest.approx(2 / 3), 2.5, -1.0)
    assert m["profit_factor"] == pytest.approx(5.0) and m["avg_holding_sessions"] == 4
    assert m["turnover"] == pytest.approx(50 / eq["equity"].mean())
    assert m["costs_total"] == pytest.approx(0.3)


def test_drawdown_counts_the_starting_capital_as_a_peak():
    assert metrics.max_drawdown(pd.Series([95.0, 97.0]), 100.0) == pytest.approx(-0.05)


def test_no_trades_and_a_full_year():
    eq = _eq([100.0 * 1.0004 ** i for i in range(1, 253)])
    m = metrics.compute(eq, pd.DataFrame(columns=["net_pnl", "gross_pnl", "holding_sessions"]),
                        pd.DataFrame(columns=["traded_value", "brokerage", "fees_total", "slippage_cost"]), 100.0)
    assert m["trades"] == 0 and m["cagr_meaningful"] and m["cagr"] == pytest.approx(1.0004 ** 252 - 1)
    assert m["exposure"] == 0 and m["time_in_market"] == 0
