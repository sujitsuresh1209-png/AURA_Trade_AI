"""SYNTHETIC market data for engine unit tests. Not NSE data; never evidence of real results.

``make_data`` builds a ``BacktestData`` in memory with hand-chosen bars, so each test can
check the engine's arithmetic exactly. Package code cannot do this: the engine accepts only
``BacktestData``, which package code obtains from ``load_backtest_data``
(tests/test_backtest_gate_architecture.py).
"""
from __future__ import annotations

from datetime import date

import pandas as pd

from aura.backtest_data import BacktestData

# Five sessions including a special Saturday session; 2024-07-02 is a holiday (absent).
SESSIONS = [date(2024, 7, 1), date(2024, 7, 3), date(2024, 7, 4), date(2024, 7, 6), date(2024, 7, 8)]


def make_data(bars: dict, sessions=SESSIONS, members: dict | None = None, factors: dict | None = None,
              symbols: dict | None = None) -> BacktestData:
    """``bars[sid]`` is a list of (open, high, low, close) per session (None: no price that day).
    ``factors[sid]`` is a list of adjustment factors (adj = raw x factor), default 1.
    ``members[date]`` is the set of member security ids, default all ids on every session."""
    rows = []
    for sid, series in bars.items():
        f = (factors or {}).get(sid, [1.0] * len(sessions))
        for d, bar, k in zip(sessions, series, f):
            if bar is None:
                continue
            o, h, low, c = bar
            rows.append({"security_id": sid, "trade_date": d, "symbol": (symbols or {}).get(sid, f"S{sid}"),
                         "open": o, "high": h, "low": low, "close": c, "volume": 1000, "turnover": 1e7,
                         "adj_factor": k, "adj_open": o * k, "adj_high": h * k, "adj_low": low * k,
                         "adj_close": c * k, "adj_volume": 1000 / k})
    prices = pd.DataFrame(rows)
    members = members or {d: set(bars) for d in sessions}
    mrows = [{"trade_date": d, "security_id": s, "symbol": (symbols or {}).get(s, f"S{s}"),
              "tradable": any(r["security_id"] == s and r["trade_date"] == d for r in rows)}
             for d in sessions for s in sorted(members.get(d, ()))]
    idx = pd.DataFrame({"trade_date": sessions, "open": 100.0, "high": 101.0, "low": 99.0,
                        "close": [100.0 + i for i in range(len(sessions))]})
    return BacktestData("NIFTY 50", sessions[0], sessions[-1], "total", prices,
                        pd.DataFrame(mrows, columns=["trade_date", "security_id", "symbol", "tradable"]), [], idx)


def flat(price=100.0, n=None):
    return [(price, price, price, price)] * (n or len(SESSIONS))
