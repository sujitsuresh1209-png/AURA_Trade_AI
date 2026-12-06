"""Phase 3 integration tests on the genuine NSE database (marker ``realdata``, read-only).

    AURA_REAL_DATABASE_URL=postgresql://.../aura_real pytest -m realdata tests/test_real_phase3.py
"""
import os
from datetime import date

import numpy as np
import pandas as pd
import pytest
from legacy_xgboost_strategy import LegacyXGBoostStrategy

from aura.backtest_data import load_backtest_data
from aura.backtesting.engine import Engine
from aura.db.connection import connect
from aura.experiments import deep_walk_forward as D
from aura.experiments.configuration import ACCEPTED_RANGES
from aura.experiments.walk_forward import dataset
from aura.models import sequences as S
from aura.models.linear_baseline import RidgeWindows
from aura.models.xgboost_model import select_and_fit
from aura.strategies.prediction import SequenceModelStrategy
from aura.strategies.xgboost_strategy import XGBoostStrategy

pytestmark = pytest.mark.realdata


@pytest.fixture(scope="module")
def conn():
    url = os.environ.get("AURA_REAL_DATABASE_URL")
    if not url:
        pytest.skip("AURA_REAL_DATABASE_URL not set (genuine NSE database)")
    with connect(url) as c:
        c.read_only = True
        yield c


@pytest.fixture(scope="module")
def steps(conn):
    return {k: S.range_steps(load_backtest_data(conn, a, b), k, 10) for k, (a, b) in enumerate(ACCEPTED_RANGES, 1)
            if k in (1, 2, 4, 5)}


def test_sample_counts_follow_the_warmup_window_and_horizon(steps):
    for k, rs in steps.items():
        n = len(rs.sessions)
        for L in (20, 40):
            ss = S.samples(rs, L)
            decisions = len(set(ss.dates))
            assert decisions == max(n - 33 - (L - 1), 0), (k, L)
            assert len(set(ss.labelled().dates)) == max(decisions - 11, 0), (k, L)
            assert np.isfinite(ss.X).all()
    # Ranges 4 and 5 (22 and 14 sessions) are shorter than warm-up plus window: no samples.
    assert len(S.samples(steps[4], 20)) == len(S.samples(steps[5], 20)) == 0


def test_excess_returns_average_zero_over_each_session_s_constituents(steps):
    for rs in steps.values():
        ex = np.where(rs.members, rs.excess, np.nan)
        ok = np.isfinite(rs.benchmark)
        if ok.any():
            assert np.nanmax(np.abs(np.nanmean(ex[ok], axis=1))) < 1e-12
        assert np.isnan(rs.excess[~ok]).all()


def test_a_real_leaver_has_an_early_exit_target_inside_the_benchmark(conn):
    a, b = ACCEPTED_RANGES[2]
    data = load_backtest_data(conn, a, b)
    rs = S.range_steps(data, 3, 10)
    last = data.members.groupby("security_id")["trade_date"].max()
    leavers = last[last < max(rs.sessions)]
    assert len(leavers) > 0
    for sid, d in leavers.items():
        j, t = rs.sids.index(int(sid)), rs.sessions.index(d)
        # Decided 5 sessions before its last member session: forced exit, still labelled.
        if np.isfinite(rs.benchmark[t - 5]):
            assert np.isfinite(rs.forward_return[t - 5, j]) and np.isfinite(rs.excess[t - 5, j])
        assert not rs.tradable[t + 1:, j].any() if t + 1 < len(rs.sessions) else True


def test_a_range_crossing_a_restriction_never_reaches_the_sequence_builder(conn):
    from aura.data.event_verification import UnverifiedAdjustmentError

    with pytest.raises(UnverifiedAdjustmentError, match="ITC demerger"):
        S.range_steps(load_backtest_data(conn, date(2024, 10, 1), date(2025, 3, 31)), 0, 10)


def test_refactored_xgboost_strategy_is_identical_to_the_original_on_a_real_range(conn):
    fitted = select_and_fit(dataset(load_backtest_data(conn, *ACCEPTED_RANGES[0]), 5, 0.005), 0, 0.25, 6)
    data = load_backtest_data(conn, *ACCEPTED_RANGES[1])
    new, old = XGBoostStrategy(fitted, 5, 0.5, 3), LegacyXGBoostStrategy(fitted, 5, 0.5, 3)
    a, b = Engine().run(data, new), Engine().run(data, old)
    pd.testing.assert_frame_equal(a.equity, b.equity, check_exact=True)
    pd.testing.assert_frame_equal(a.fills, b.fills, check_exact=True)
    pd.testing.assert_frame_equal(a.trades, b.trades, check_exact=True)
    pd.testing.assert_frame_equal(a.rejections, b.rejections, check_exact=True)
    assert new.predictions == old.predictions and len(a.fills) > 0


def test_linear_control_fold_end_to_end_with_live_check_and_invariants(conn, steps):
    train = S.samples(steps[1], 20).labelled()
    model = RidgeWindows(20, 100.0, D.fitted_scaler(train)).fit(train.X, train.target)
    data = load_backtest_data(conn, *ACCEPTED_RANGES[1])
    test = S.samples(steps[2], 20)
    pred = test.keys().assign(score=D.predict_by_date(model, test))
    strat = SequenceModelStrategy(model, "linear", 10, 0.0, 3)
    res = Engine().run(data, strat)      # raises AccountingError if any invariant fails
    chk = D.live_check(pd.DataFrame(strat.predictions), pred)
    assert chk["compared"] > 9000 and chk["max_abs_diff"] <= D.LIVE_TOLERANCE
    assert res.equity["positions"].iloc[-1] == 0 and len(res.fills) > 0
