"""Features (no look-ahead, scale-free) and strategies on SYNTHETIC random-walk data."""
from datetime import date, timedelta

import numpy as np
import pandas as pd
import pytest
from backtest_synthetic import make_data

from aura.backtesting.benchmarks import index_buy_and_hold
from aura.backtesting.engine import Engine, MarketData
from aura.models import features as F
from aura.strategies.equal_weight import EqualWeight
from aura.strategies.rule_based_swing import RuleBasedSwing


def walk(n_sessions=80, n_stocks=6, seed=7):
    rng = np.random.default_rng(seed)
    sessions, d = [], date(2024, 1, 1)
    while len(sessions) < n_sessions:
        if d.weekday() < 5:
            sessions.append(d)
        d += timedelta(days=1)
    bars = {}
    for sid in range(1, n_stocks + 1):
        close = 100 * np.exp(np.cumsum(rng.normal(0.002 * (sid - 3), 0.015, n_sessions)))
        open_ = close * np.exp(rng.normal(0, 0.004, n_sessions))
        high = np.maximum(open_, close) * (1 + rng.uniform(0, 0.01, n_sessions))
        low = np.minimum(open_, close) * (1 - rng.uniform(0, 0.01, n_sessions))
        bars[sid] = list(zip(open_, high, low, close))
    data = make_data(bars, sessions=sessions)
    ix = np.exp(np.cumsum(rng.normal(0.001, 0.01, n_sessions))) * 20000
    data.index_levels["close"] = ix
    data.index_levels["open"] = ix * 0.999
    return data


def _features(data, upto=None):
    mkt = MarketData(data)
    p = {k: v.iloc[:upto] for k, v in mkt.panels.items()}
    return F.compute(p, mkt.index["close"].iloc[:upto])


def test_every_feature_is_unchanged_when_the_future_is_removed():
    data = walk()
    full = _features(data)
    for t in (25, 40, 79):
        cut = _features(data, upto=t + 1)
        for name in F.FEATURES:
            a, b = full[name].iloc[t], cut[name].iloc[t]
            assert np.allclose(a.to_numpy(float), b.to_numpy(float), equal_nan=True), (name, t)


def test_features_do_not_depend_on_the_adjustment_anchor():
    data = walk()
    mkt = MarketData(data)
    scaled = {k: (v * 0.37 if k.startswith("adj_") and k != "adj_volume" else v / 0.37 if k == "adj_volume" else v)
              for k, v in mkt.panels.items()}
    a, b = F.compute(mkt.panels, mkt.index["close"]), F.compute(scaled, mkt.index["close"])
    for name in F.FEATURES:
        assert np.allclose(a[name].to_numpy(float), b[name].to_numpy(float), equal_nan=True), name


def test_warm_up_is_nan_not_padded():
    f = _features(walk())
    assert f["close_sma20"].iloc[:19].isna().all().all() and f["close_sma20"].iloc[19].notna().all()
    assert f["ret_5"].iloc[:5].isna().all().all()
    long = F.long_table(f)
    assert set(long.columns) == {"trade_date", "security_id", *F.FEATURES}


def test_rsi_and_atr_against_hand_values():
    close = pd.DataFrame({1: [10.0, 11, 12, 11, 13]})
    r = F.rsi(close, 2)
    # Wilder smoothing alpha = 1/2: up = [., 1, 1, 0, 2], down = [., 0, 0, 1, 0].
    up = pd.Series([np.nan, 1, 1, 0, 2.0]).ewm(alpha=0.5, adjust=False, min_periods=2).mean()
    down = pd.Series([np.nan, 0, 0, 1, 0.0]).ewm(alpha=0.5, adjust=False, min_periods=2).mean()
    assert r[1].iloc[-1] == pytest.approx(100 - 100 / (1 + up.iloc[-1] / down.iloc[-1]))
    h = pd.DataFrame({1: [11.0, 12, 13]})
    lo = pd.DataFrame({1: [9.0, 10, 10]})
    c = pd.DataFrame({1: [10.0, 11, 12]})
    assert F.atr_pct(h, lo, c, 2)[1].iloc[-1] == pytest.approx(((12 - 10) + (13 - 10)) / 2 / 12)


def test_index_reference_invests_at_the_second_open_and_is_price_return():
    data = walk()
    r = index_buy_and_hold(data)
    ix = data.index_levels
    assert r.equity["equity"].iloc[0] == 100_000
    assert r.equity["equity"].iloc[-1] == pytest.approx(100_000 * ix["close"].iloc[-1] / ix["open"].iloc[1])
    assert "price return" in r.config["return_type"] and r.metrics["fees_total"] == 0


def test_equal_weight_rebalances_monthly_and_respects_its_invested_fraction():
    data = walk(n_sessions=70)
    r = Engine().run(data, EqualWeight(invested_fraction=0.6))
    buys = r.fills[r.fills["side"] == "buy"]
    sessions = sorted(set(data.members["trade_date"]))
    first_of_month = {s for i, s in enumerate(sessions) if i > 0 and s.month != sessions[i - 1].month}
    assert set(buys["trade_date"]) <= first_of_month | {sessions[1]}
    assert r.equity["invested"].iloc[1] / r.equity["equity"].iloc[1] == pytest.approx(0.6, abs=0.03)
    assert r.equity["positions"].iloc[-1] == 0


def test_rule_based_swing_waits_for_warm_up_and_uses_stops_and_limits():
    data = walk(n_sessions=90, n_stocks=8, seed=3)
    r = Engine().run(data, RuleBasedSwing())
    sessions = sorted(set(data.members["trade_date"]))
    assert len(r.fills) > 0 and r.fills["trade_date"].min() >= sessions[21]
    if len(r.fills):
        assert set(r.trades["exit_reason"]) <= {"stop_loss", "below_sma10", "time_exit", "range_end"}
        per_stock = r.fills[r.fills["side"] == "buy"]["traded_value"]
        assert (per_stock <= 0.10 * r.equity["equity"].max() + 1).all()
    a, b = Engine().run(data, RuleBasedSwing()), Engine().run(data, RuleBasedSwing())
    assert a.fingerprint() == b.fingerprint()
