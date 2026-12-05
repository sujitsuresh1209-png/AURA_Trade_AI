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
