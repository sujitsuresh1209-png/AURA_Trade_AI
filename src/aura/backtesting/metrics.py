"""Performance statistics of one backtest run (one range).

Conventions (PHASE2_REPORT.md, section 8):
* daily returns from the equity curve; the first is against the initial capital;
* annualisation by 252 sessions; risk-free rate 0 for Sharpe and Sortino (stated, not hidden);
* CAGR is reported for every range, with ``cagr_meaningful`` False for ranges under one
  year (252 sessions), where annualising a short return mostly reflects noise;
* drawdown includes the starting capital as the first peak;
* trade statistics are over realisations (each sell of a position or part of one), net of
  costs and slippage on both sides.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

SESSIONS_PER_YEAR = 252


def daily_returns(equity: pd.Series, initial: float) -> pd.Series:
    prev = equity.shift(1)
    prev.iloc[0] = initial
    return equity / prev - 1


def max_drawdown(equity: pd.Series, initial: float) -> float:
    path = pd.concat([pd.Series([initial]), equity.reset_index(drop=True)], ignore_index=True)
    return float((path / path.cummax() - 1).min())


def compute(equity: pd.DataFrame, trades: pd.DataFrame, fills: pd.DataFrame, initial: float) -> dict:
    eq = equity["equity"].astype(float)
    n = len(eq)
    r = daily_returns(eq, initial)
    total = float(eq.iloc[-1] / initial - 1)
    years = n / SESSIONS_PER_YEAR
    cagr = (1 + total) ** (1 / years) - 1 if total > -1 else -1.0
    sd = float(r.std(ddof=1)) if n > 1 else float("nan")
    downside = math.sqrt(float((np.minimum(r, 0) ** 2).mean()))
    mdd = max_drawdown(eq, initial)
    out = {
        "sessions": n, "start_equity": initial, "end_equity": float(eq.iloc[-1]), "total_return": total,
        "cagr": cagr, "cagr_meaningful": n >= SESSIONS_PER_YEAR,
        "annual_volatility": sd * math.sqrt(SESSIONS_PER_YEAR) if n > 1 else float("nan"),
        "sharpe": float(r.mean()) / sd * math.sqrt(SESSIONS_PER_YEAR) if sd and sd > 0 else float("nan"),
        "sortino": float(r.mean()) / downside * math.sqrt(SESSIONS_PER_YEAR) if downside > 0 else float("nan"),
        "max_drawdown": mdd,
        "calmar": cagr / abs(mdd) if mdd < 0 else float("nan"),
    }
    t = trades
    if len(t):
        net = t["net_pnl"]
        wins, losses = net[net > 0], net[net <= 0]
        out.update({
            "trades": len(t), "win_rate": float((net > 0).mean()),
            "avg_win": float(wins.mean()) if len(wins) else float("nan"),
            "avg_loss": float(losses.mean()) if len(losses) else float("nan"),
            "profit_factor": float(wins.sum() / -losses.sum()) if losses.sum() < 0 else float("inf"),
            "avg_holding_sessions": float(t["holding_sessions"].mean()),
            "gross_pnl": float(t["gross_pnl"].sum()), "net_pnl": float(net.sum()),
        })
    else:
        out.update({"trades": 0, "win_rate": float("nan"), "avg_win": float("nan"), "avg_loss": float("nan"),
                    "profit_factor": float("nan"), "avg_holding_sessions": float("nan"), "gross_pnl": 0.0,
                    "net_pnl": 0.0})
    traded = float(fills["traded_value"].sum()) if len(fills) else 0.0
    avg_equity = float(eq.mean())
    out.update({
        "traded_value": traded,
        "turnover": traded / 2 / avg_equity,                      # one-way, over the range
        "brokerage": float(fills["brokerage"].sum()) if len(fills) else 0.0,
        "fees_total": float(fills["fees_total"].sum()) if len(fills) else 0.0,
        "slippage_total": float(fills["slippage_cost"].sum()) if len(fills) else 0.0,
        "exposure": float((equity["invested"] / equity["equity"]).mean()),
        "time_in_market": float((equity["positions"] > 0).mean()),
        "avg_cash_fraction": float((equity["cash"] / equity["equity"]).mean()),
    })
    out["costs_total"] = out["fees_total"] + out["slippage_total"]
    return out
