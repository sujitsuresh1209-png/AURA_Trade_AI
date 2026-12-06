"""Phase 3 data pipeline: excess target, sequence windows, scaling, configuration, metrics.

All market data here is SYNTHETIC (tests/backtest_synthetic.py); never evidence of results.
"""
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from backtest_synthetic import make_data
from test_features_strategies import walk

from aura.backtesting.engine import MarketData
from aura.experiments import configuration
from aura.experiments import deep_walk_forward as D
from aura.models import evaluation, scaling, targets
from aura.models import features as F
from aura.models import sequences as S

ROOT = Path(__file__).resolve().parents[1]


# --- excess-return target -------------------------------------------------------------------
def test_excess_return_is_relative_to_the_equal_weight_members_of_the_decision_date():
    fwd = pd.DataFrame({1: [0.10, 0.02], 2: [0.00, 0.04], 3: [0.05, np.nan], 4: [0.30, 0.30]})
    mem = pd.DataFrame({1: [True, True], 2: [True, True], 3: [True, True], 4: [False, True]})
    ex, bench = targets.excess_forward_returns(fwd, mem, min_coverage=0.5)
    # Date 0: security 4 is not a member (joins later): benchmark = mean(0.10, 0.00, 0.05).
    assert bench.iloc[0] == pytest.approx(0.05)
    assert ex.iloc[0].tolist()[:3] == pytest.approx([0.05, -0.05, 0.0]) and np.isnan(ex.iat[0, 3])
    # Date 1: security 3 has no forward return (e.g. no price at T+1): left out of the average.
    assert bench.iloc[1] == pytest.approx((0.02 + 0.04 + 0.30) / 3)
    assert np.isnan(ex.iat[1, 2])


def test_benchmark_is_missing_when_too_few_members_have_a_forward_return():
    fwd = pd.DataFrame({1: [0.1], 2: [np.nan], 3: [np.nan], 4: [np.nan], 5: [0.2]})
    mem = pd.DataFrame({k: [True] for k in fwd})
    _, bench = targets.excess_forward_returns(fwd, mem, min_coverage=0.8)
    assert bench.isna().all()      # only 2 of 5 members: not the constituent benchmark


def test_early_exit_of_a_leaver_enters_both_its_target_and_the_benchmark():
    # 3 securities, 8 sessions, horizon 3; security 2 leaves the index after session 4.
    a = pd.DataFrame({1: [10.0] * 8, 2: [10.0, 10, 11, 12, 13, np.nan, np.nan, np.nan], 3: [10.0] * 8})
    fwd = targets.forward_returns(a, {1: 7, 2: 4, 3: 7}, horizon=3)
    mem = pd.DataFrame({1: [True] * 8, 2: [True] * 5 + [False] * 3, 3: [True] * 8})
    ex, bench = targets.excess_forward_returns(fwd, mem, min_coverage=0.6)
    # Decide at 2: security 2 enters at the open of 3 (12) and is forced out at the open of 4 (13).
    assert fwd.at[2, 2] == pytest.approx(13 / 12 - 1)
    assert bench.iloc[2] == pytest.approx((13 / 12 - 1) / 3)
    assert ex.at[2, 2] == pytest.approx((13 / 12 - 1) * 2 / 3)
    # After it leaves, it is in neither the benchmark nor the targets.
    assert ex[2].iloc[4:].isna().all()


# --- sequence features and windows ------------------------------------------------------------
def _steps(data, upto=None):
    mkt = MarketData(data)
    p = {k: mkt.panels[k].iloc[:upto] for k in S.PANEL_KEYS}
    return S.step_values(p, mkt.index["close"].iloc[:upto], mkt.member_panel.iloc[:upto])


def test_sequence_features_are_backward_looking_and_scale_free():
    data = walk(60, 5)
    mkt = MarketData(data)
    full = F.compute_sequence({k: mkt.panels[k] for k in S.PANEL_KEYS})
    part = F.compute_sequence({k: mkt.panels[k].iloc[:30] for k in S.PANEL_KEYS})
    scaled = F.compute_sequence({k: mkt.panels[k] * (3.0 if k != "adj_volume" else 1) for k in S.PANEL_KEYS})
    for name in F.SEQUENCE_FEATURES:
        pd.testing.assert_frame_equal(full[name].iloc[:30], part[name])
        pd.testing.assert_frame_equal(full[name], scaled[name], atol=1e-12)
    assert ((full["close_loc"].dropna() >= 0) & (full["close_loc"].dropna() <= 1)).all().all()


def test_step_inputs_never_change_when_future_sessions_are_removed():
    data = walk(90, 8, seed=11)
    full = _steps(data)
    for t in (40, 60, 89):
        part = _steps(data, t + 1)
        np.testing.assert_array_equal(np.isnan(full[: t + 1]), np.isnan(part))
        np.testing.assert_allclose(full[: t + 1], part, equal_nan=True, rtol=0, atol=0)


def test_a_planted_future_input_would_be_caught_by_the_truncation_check():
    data = walk(70, 6)
    mkt = MarketData(data)

    def leaky(upto):   # uses tomorrow's close where it exists
        p = {k: v.iloc[:upto] for k, v in mkt.panels.items() if k in S.PANEL_KEYS}
        p["adj_close"] = p["adj_close"].shift(-1).fillna(p["adj_close"])
        return S.step_values(p, mkt.index["close"].iloc[:upto], mkt.member_panel.iloc[:upto])

    assert not np.allclose(leaky(None)[:50], leaky(50), equal_nan=True)


def test_windows_are_complete_and_never_padded():
    rs = S.range_steps(walk(120, 8), 1, horizon=10)
    for L in (20, 40):
        ss = S.samples(rs, L)
        assert ss.X.shape[1:] == (L, len(S.INPUT_FEATURES)) and np.isfinite(ss.X).all()
        first = rs.sessions.index(ss.dates.min())
        # First complete window: features complete from index MAX_WARMUP - 2 (MACD), plus L - 1 steps.
        assert first == F.MAX_WARMUP - 2 + L - 1
        assert ss.dropped["incomplete_window_after_warmup"] == 0


def test_window_steps_are_the_preceding_sessions_of_the_same_security():
    rs = S.range_steps(walk(100, 6), 1, horizon=10)
    ss = S.samples(rs, 20)
    i = 37
    t, s = rs.sessions.index(ss.dates[i]), rs.sids.index(ss.sids[i])
    np.testing.assert_array_equal(ss.X[i], rs.values[t - 19: t + 1, s, :].astype(np.float32))


def _custom(n=100, k=6, seed=5, missing=None, members=None, symbols=None):
    """walk() with optional missing bars and membership changes."""
    base = walk(n, k, seed=seed)
    sessions = sorted(set(base.members["trade_date"]))
    bars = {}
    for sid, g in base.prices.groupby("security_id"):
        g = g.set_index("trade_date")
        bars[sid] = [None if (missing and (sid, i) in missing) else
                     (g.at[d, "open"], g.at[d, "high"], g.at[d, "low"], g.at[d, "close"]) for i, d in enumerate(sessions)]
    mem = None
    if members:
        mem = {d: {s for s in bars if members(s, i)} for i, d in enumerate(sessions)}
    data = make_data(bars, sessions=sessions, members=mem, symbols=symbols)
    data.index_levels["close"] = base.index_levels["close"].to_numpy()
    return data


def test_a_missing_observation_drops_every_window_that_contains_it():
    data = _custom(missing={(2, 70)})
    rs = S.range_steps(data, 1, horizon=10)
    ss = S.samples(rs, 20)
    d = rs.sessions
    have = {dd for dd, s in zip(ss.dates, ss.sids) if s == 2}
    # The gap (no price on session 70) breaks every window through it; no forward fill bridges it.
    assert not (have & {d[i] for i in range(70, 90)})
    assert have & set(d[60:70]) == set(d[60:70])
    # Other securities are unaffected on the same sessions.
    assert {dd for dd, s in zip(ss.dates, ss.sids) if s == 3} >= set(d[70:90])


def test_constituent_changes_joiner_scored_only_as_member_and_leaver_never_after_leaving():
    # Security 5 joins at session 75 (prices exist before, as the gateway supplies); 6 leaves after 80.
    def members(s, i):
        return (s != 5 or i >= 75) and (s != 6 or i <= 80)
    data = _custom(members=members)
    rs = S.range_steps(data, 1, horizon=10)
    ss = S.samples(rs, 20)
    d = rs.sessions
    j5 = sorted(dd for dd, s in zip(ss.dates, ss.sids) if s == 5)
    assert j5[0] == d[75]                  # first sample on its first member session...
    t = d.index(j5[0])
    assert np.isfinite(rs.values[t - 19: t + 1, rs.sids.index(5)]).all()   # ...using pre-join history
    j6 = sorted(dd for dd, s in zip(ss.dates, ss.sids) if s == 6)
    assert j6[-1] <= d[80]
    # Not in the benchmark before joining / after leaving.
    assert np.isnan(rs.excess[74, rs.sids.index(5)]) and np.isnan(rs.excess[81, rs.sids.index(6)])


def test_samples_are_keyed_by_security_id_and_a_relisting_starts_a_fresh_window():
    # Security 7 is a relisting under the same symbol as security 1: its own prices start at
    # session 60 and it becomes a member there.
    base = walk(140, 6, seed=5)
    sessions = sorted(set(base.members["trade_date"]))
    g = base.prices[base.prices["security_id"] == 1].set_index("trade_date")
    bars = {sid: [tuple(r) for r in gg.set_index("trade_date").loc[sessions, ["open", "high", "low", "close"]].to_numpy()]
            for sid, gg in base.prices.groupby("security_id")}
    bars[7] = [None if i < 60 else tuple(g.loc[d, ["open", "high", "low", "close"]] * 1.5)
               for i, d in enumerate(sessions)]
    mem = {d: set(range(1, 7)) | ({7} if i >= 60 else set()) for i, d in enumerate(sessions)}
    data = make_data(bars, sessions=sessions, members=mem, symbols={1: "SAME", 7: "SAME"})
    data.index_levels["close"] = base.index_levels["close"].to_numpy()
    ss = S.samples(S.range_steps(data, 1, horizon=10), 20)
    first7 = min(dd for dd, s in zip(ss.dates, ss.sids) if s == 7)
    # Its own history starts at session 60: the first complete window needs warm-up again,
    # and security 1's history (same symbol) is never used for it.
    assert sessions.index(first7) == 60 + F.MAX_WARMUP - 2 + 19
    assert {1, 7} <= set(ss.sids)


def test_windows_do_not_cross_ranges():
    a = S.range_steps(walk(90, 5, seed=1), 1, horizon=10)
    b = S.range_steps(walk(90, 5, seed=2), 2, horizon=10)
    ss = S.concat([S.samples(a, 20), S.samples(b, 20)])
    first_b = min(d for d, r in zip(ss.dates, ss.range_no) if r == 2)
    # Range 2 needs its own warm-up: nothing from range 1 is carried into its windows.
    assert first_b == b.sessions[F.MAX_WARMUP - 2 + 19]
    with pytest.raises(ValueError):
        S.concat([S.samples(a, 20), S.samples(b, 40)])


def test_no_label_reaches_past_the_range_end():
    rs = S.range_steps(walk(100, 6), 1, horizon=10)
    assert np.isnan(rs.excess[-11:]).all() and np.isnan(rs.target[-11:]).all()


# --- scaling ---------------------------------------------------------------------------------
def test_cross_sectional_scaling_uses_only_the_same_session_and_members():
    rng = np.random.default_rng(0)
    x = rng.normal(size=(6, 10))
    mem = np.ones_like(x, bool)
    mem[:, 9] = False
    z = scaling.cross_sectional(x, mem)
    x2 = x.copy()
    x2[3] = 1e6                         # another session changes
    x2[:, 9] = -1e9                     # a non-member changes
    z2 = scaling.cross_sectional(x2, mem)
    np.testing.assert_array_equal(z[[0, 1, 2, 4, 5], :9], z2[[0, 1, 2, 4, 5], :9])
    assert np.abs(z).max() <= scaling.CLIP and z2[0, 9] == -scaling.CLIP


def test_market_scaler_parameters_come_from_training_rows_only():
    rng = np.random.default_rng(1)
    train = rng.normal(size=(200, 3))
    sc = scaling.RobustScaler((0, 1, 2)).fit(train)
    med, iqr = sc.median.copy(), sc.iqr.copy()
    X = rng.normal(size=(5, 4, 3)).astype(np.float32)
    X_extreme = X.copy()
    X_extreme[0] = 1e9                  # a test-period extreme: transformed, never refitted
    out = sc.transform(X_extreme)
    np.testing.assert_array_equal(sc.median, med) and np.testing.assert_array_equal(sc.iqr, iqr)
    assert out.max() == scaling.CLIP and X_extreme[0, 0, 0] == 1e9   # input not modified
    assert scaling.RobustScaler.from_state(sc.state()).transform(X).tolist() == sc.transform(X).tolist()


def test_market_rows_has_one_row_per_decision_session():
    ss = S.samples(S.range_steps(walk(100, 6), 1, horizon=10), 20)
    rows = S.market_rows(ss)
    assert len(rows) == len(set(ss.dates)) and rows.shape[1] == len(S.MARKET_FEATURES)


# --- validation helpers ----------------------------------------------------------------------
def test_inner_split_is_chronological_with_purge_and_embargo_gap():
    ss = S.samples(S.range_steps(walk(200, 6), 1, horizon=10), 20).labelled()
    fit, val, info = D.inner_split(ss, 0.2, 11, 5)
    sessions = sorted(set(ss.dates))
    last_fit, first_val = max(ss.dates[fit]), min(ss.dates[val])
    assert sessions.index(first_val) - sessions.index(last_fit) - 1 == 16
    assert not (fit & val).any() and info["gap_sessions"] == 16


def test_label_shuffle_keeps_each_session_s_targets_and_breaks_the_pairing():
    ss = S.samples(S.range_steps(walk(150, 10), 1, horizon=10), 20).labelled()
    sh = D.shuffled_within_dates(ss, seed=1)
    for d in set(ss.dates):
        m = ss.dates == d
        assert sorted(ss.target[m]) == sorted(sh.target[m])
    assert not np.array_equal(ss.target, sh.target)
    np.testing.assert_array_equal(ss.X, sh.X)


def test_rank_metrics():
    d = np.repeat(np.arange(30), 8)
    y = np.random.default_rng(2).normal(size=len(d))
    ic = evaluation.daily_rank_ic(d, y, y)
    assert len(ic) == 30 and np.allclose(ic, 1.0)
    assert np.allclose(evaluation.daily_rank_ic(d, -y, y), -1.0)
    lo, hi = evaluation.block_bootstrap_ci(np.random.default_rng(3).normal(0.1, 1, 400), block=10)
    assert lo < 0.1 < hi
    pred = pd.DataFrame({"trade_date": d, "security_id": np.tile(np.arange(8), 30), "score": y, "excess": y,
                         "target": y})
    m = evaluation.ranking_metrics(pred, top_k=3, horizon=10)
    assert m["rank_ic_mean"] == pytest.approx(1.0) and m["top_bottom_spread_mean"] > 0
    assert m["rank_ic_non_overlapping_n"] == 3


# --- configuration ---------------------------------------------------------------------------
def test_phase3_configuration_is_exploratory_and_has_no_holdout(tmp_path):
    cfg = configuration.load_phase3(ROOT / "experiments" / "phase3.toml")
    assert cfg["validation_status"] == "exploratory" and [f["test"] for f in cfg["folds"]] == [2, 3, 6]
    assert cfg["target"]["horizon"] == 10
    text = (ROOT / "experiments" / "phase3.toml").read_text()

    def bad(t):
        p = tmp_path / "x.toml"
        p.write_text(t)
        with pytest.raises(ValueError):
            configuration.load_phase3(p)

    bad(text.replace('validation_status = "exploratory"', 'validation_status = "validated"'))
    bad(text.replace('validation_status = "exploratory"', 'validation_status = "exploratory"\nholdout_range = 6'))
    bad(text.replace('["2025-12-05", "2026-12-03"]', '["2025-12-05", "2026-12-04"]'))
    bad(text.replace("train = [1, 2, 3]\ntest = 6", "train = [6]\ntest = 3"))
    bad(text + "\n[models.tft]\nwindows = [20]\n")
    bad(text + "\n[models.transformer]\nwindows = [20]\n")
    assert configuration.ACCEPTED_RANGES[5] == (date(2025, 12, 5), date(2026, 12, 3))
