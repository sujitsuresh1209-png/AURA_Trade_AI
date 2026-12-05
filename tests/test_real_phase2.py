"""Phase 2 integration tests on the genuine NSE database (marker ``realdata``, read-only).

    AURA_REAL_DATABASE_URL=postgresql://.../aura_real pytest -m realdata tests/test_real_phase2.py
"""
import os
from datetime import date

import pytest

from aura.backtest_data import load_backtest_data
from aura.backtesting.benchmarks import index_buy_and_hold
from aura.backtesting.engine import Engine
from aura.data.index_levels import points_change_breaks, read_change_exceptions
from aura.db import repository as repo
from aura.db.connection import connect
from aura.experiments.configuration import ACCEPTED_RANGES
from aura.strategies.equal_weight import EqualWeight
from aura.strategies.rule_based_swing import RuleBasedSwing

pytestmark = pytest.mark.realdata


@pytest.fixture(scope="module")
def conn():
    url = os.environ.get("AURA_REAL_DATABASE_URL")
    if not url:
        pytest.skip("AURA_REAL_DATABASE_URL not set (genuine NSE database)")
    with connect(url) as c:
        c.read_only = True
        yield c


@pytest.mark.parametrize("start, end", ACCEPTED_RANGES)
def test_every_accepted_range_has_official_index_levels_through_the_gateway(conn, start, end):
    b = load_backtest_data(conn, start, end)
    assert b.index_levels["close"].notna().all() and len(b.index_levels) == b.members["trade_date"].nunique()
    full = repo.load_index_levels(conn, "Nifty 50", start, end)
    br = points_change_breaks(full, explained=read_change_exceptions())
    assert (br["explained"] != "").all()  # only documented NSE change-field errors


def test_strategies_run_end_to_end_on_a_real_range_with_restrictions_active(conn):
    start, end = ACCEPTED_RANGES[3]  # 2025-10-14..2025-11-14: TMCV not yet listed for 19 sessions
    data = load_backtest_data(conn, start, end)
    ew = Engine().run(data, EqualWeight(1.0))
    tmcv = data.members.loc[data.members["symbol"] == "TMCV", "security_id"].iloc[0]
    untradable_days = set(data.members.loc[(data.members["security_id"] == tmcv) & ~data.members["tradable"],
                                           "trade_date"])
    assert not set(ew.fills.loc[ew.fills["security_id"] == tmcv, "trade_date"]) & untradable_days
    rej = ew.rejections[ew.rejections["security_id"] == tmcv]
    assert len(rej) == 0 or set(rej["reason"]) <= {"not_tradable"}
    assert ew.equity["positions"].iloc[-1] == 0
    ref = index_buy_and_hold(data)
    assert ref.equity["equity"].iloc[0] == 100_000
    sw = Engine().run(data, RuleBasedSwing())
    assert sw.metrics["trades"] >= 0 and sw.equity["trade_date"].tolist() == sorted(set(data.members["trade_date"]))


def test_a_range_crossing_a_restriction_cannot_reach_the_engine(conn):
    from aura.data.event_verification import UnverifiedAdjustmentError

    with pytest.raises(UnverifiedAdjustmentError, match="ITC demerger"):
        load_backtest_data(conn, date(2024, 10, 1), date(2025, 3, 31))


def test_real_bonus_and_same_day_split_plus_bonus_conserve_shares_and_value(conn):
    """HDFCBANK 1:1 bonus (ex 2025-08-26) and BAJFINANCE split 2:1 + bonus 4:1 on the same ex-date
    (2025-06-16), both inside range 3: bought on the second session, held to the range end."""
    from test_backtest_engine import Script

    start, end = ACCEPTED_RANGES[2]
    data = load_backtest_data(conn, start, end)
    sid = {s: data.members.loc[data.members["symbol"] == s, "security_id"].iloc[0] for s in ("HDFCBANK", "BAJFINANCE")}
    first = min(data.members["trade_date"])
    res = Engine().run(data, Script({first: [("buy", sid["HDFCBANK"], 9000), ("buy", sid["BAJFINANCE"], 9000)]}))
    for sym, mult in (("HDFCBANK", 2), ("BAJFINANCE", 10)):
        f = res.fills[res.fills["security_id"] == sid[sym]]
        bought = f.loc[f["side"] == "buy", "quantity"].sum()
        sold = f.loc[f["side"] == "sell", "quantity"].sum()
        # Corporate action multiplies the shares; reinvested dividends add a little (under 6%).
        assert mult * bought <= sold <= mult * bought * 1.06, (sym, bought, sold)
    assert res.equity["positions"].iloc[-1] == 0


@pytest.mark.parametrize("k", range(6))
def test_accounting_invariants_hold_for_every_strategy_on_every_real_range(conn, k):
    """The engine reconciles cash, holdings and P&L every session (AccountingError otherwise)."""
    from aura.strategies.base import CashOnly

    data = load_backtest_data(conn, *ACCEPTED_RANGES[k])
    for strat in (CashOnly(), EqualWeight(1.0), EqualWeight(0.6), RuleBasedSwing()):
        r = Engine().run(data, strat)
        e = r.equity.iloc[-1]
        if r.fills.empty:
            assert e["equity"] == 100_000
            continue
        assert e["equity"] - 100_000 == pytest.approx(r.fills["realised_pnl"].sum(), abs=1e-4)
        sells = r.fills[r.fills["side"] == "sell"]
        part = sells[sells["requested"].astype(float) < 1]
        assert all(abs(q - round(q)) < 1e-9 for q in part["quantity"])  # partial sales: whole shares
