"""Markdown tables of an experiment's measured results, one block per range (never combined)."""
from __future__ import annotations

import math

import pandas as pd

COLUMNS = [("total_return", "Total return", "pct"), ("cagr", "CAGR", "pct"), ("annual_volatility", "Ann. vol", "pct"),
           ("sharpe", "Sharpe", "num"), ("sortino", "Sortino", "num"), ("max_drawdown", "Max DD", "pct"),
           ("calmar", "Calmar", "num"), ("trades", "Trades", "int"), ("win_rate", "Win rate", "pct"),
           ("avg_win", "Avg win ₹", "rs"), ("avg_loss", "Avg loss ₹", "rs"), ("profit_factor", "Profit factor", "num"),
           ("avg_holding_sessions", "Avg hold", "num"), ("turnover", "Turnover", "num"),
           ("brokerage", "Brokerage ₹", "rs"), ("costs_total", "Costs+slip ₹", "rs"), ("exposure", "Exposure", "pct"),
           ("time_in_market", "Time in mkt", "pct")]


def _fmt(v, kind) -> str:
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return "n/a"
    if isinstance(v, float) and math.isinf(v):
        return "inf"
    return {"pct": f"{v:+.2%}" if kind == "pct" else "", "num": f"{v:.2f}", "int": f"{int(v)}",
            "rs": f"{v:,.0f}"}[kind] if kind != "pct" else f"{v * 100:+.2f}%"


def range_tables(summary: pd.DataFrame, variants=("reference", "net", "gross")) -> str:
    out = []
    for k, g in summary.groupby("range"):
        g = g[g["variant"].isin(variants)]
        start, end = g["start"].iloc[0], g["end"].iloc[0]
        sessions = int(g["sessions"].iloc[0])
        out.append(f"#### Range {k}: {start} to {end} ({sessions} sessions)\n")
        out.append("| Strategy | Variant | " + " | ".join(c[1] for c in COLUMNS) + " |")
        out.append("|---|---|" + "---|" * len(COLUMNS))
        for _, r in g.iterrows():
            out.append(f"| {r['strategy']} | {r['variant']} | " + " | ".join(_fmt(r[c], kind) for c, _, kind in COLUMNS)
                       + " |")
        out.append("")
    return "\n".join(out)


def sensitivity_table(summary: pd.DataFrame) -> str:
    s = summary[summary["variant"].str.startswith("net")]
    p = s.pivot_table(index=["range", "strategy"], columns="variant", values="total_return")
    lines = ["| Range | Strategy | " + " | ".join(p.columns) + " |", "|---|---|" + "---|" * len(p.columns)]
    for (k, strat), row in p.iterrows():
        lines.append(f"| {k} | {strat} | " + " | ".join(_fmt(v, "pct") for v in row) + " |")
    return "\n".join(lines)
