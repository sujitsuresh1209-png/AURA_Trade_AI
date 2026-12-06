"""The PredictionStrategy refactor and the Phase 3 sequence strategy (SYNTHETIC data only).

The Phase 2 XGBoostStrategy was rewritten as a thin PredictionStrategy subclass. These tests
run it and a frozen verbatim copy of the original (tests/legacy_xgboost_strategy.py)
through every engine variant and require identical decisions, fills, equity curves,
accounting columns, trades, rejections and metrics. tests/test_real_phase3.py repeats the
check on a genuine range.
"""
import numpy as np
import pandas as pd
import pytest
from legacy_xgboost_strategy import LegacyXGBoostStrategy
from test_features_strategies import walk

from aura.backtesting.engine import Engine
from aura.backtesting.execution import ExecutionModel
from aura.backtesting.portfolio import PortfolioConstraints
from aura.costs.india_equity import CostModel
from aura.experiments import deep_walk_forward as D
from aura.experiments.walk_forward import dataset
from aura.models import sequences as S
from aura.models.linear_baseline import RidgeWindows
from aura.models.xgboost_model import select_and_fit
from aura.strategies.prediction import SequenceModelStrategy
from aura.strategies.xgboost_strategy import XGBoostStrategy

ENGINES = {
    "net": Engine(PortfolioConstraints(), CostModel("zerodha_retail"), ExecutionModel(10)),
    "gross": Engine(PortfolioConstraints(), CostModel(enabled=False), ExecutionModel(0)),
    "flat20": Engine(PortfolioConstraints(), CostModel("flat20"), ExecutionModel(10)),
}


def assert_identical(a, b):
    pd.testing.assert_frame_equal(a.equity, b.equity, check_exact=True)
    pd.testing.assert_frame_equal(a.fills, b.fills, check_exact=True)
    pd.testing.assert_frame_equal(a.trades, b.trades, check_exact=True)
    pd.testing.assert_frame_equal(a.rejections, b.rejections, check_exact=True)
    assert a.metrics == b.metrics or all(
        (a.metrics[k] == b.metrics[k]) or (np.isnan(a.metrics[k]) and np.isnan(b.metrics[k])) for k in a.metrics)
    assert a.fingerprint() == b.fingerprint() and a.strategy == b.strategy == "xgboost"


@pytest.mark.parametrize("seed, min_prob, top_k", [(12, 0.5, 3), (13, 0.3, 5), (14, 0.55, 1)])
def test_refactored_xgboost_strategy_is_identical_to_the_phase2_original(seed, min_prob, top_k):
    fitted = select_and_fit(dataset(walk(n_sessions=110, n_stocks=8, seed=seed - 1), 5, 0.005), seed=0)
    data = walk(n_sessions=90, n_stocks=8, seed=seed)
    for name, eng in ENGINES.items():
        new, old = XGBoostStrategy(fitted, 5, min_prob, top_k), LegacyXGBoostStrategy(fitted, 5, min_prob, top_k)
        a, b = eng.run(data, new), eng.run(data, old)
        assert_identical(a, b)
        assert new.predictions == old.predictions, name          # identical decisions (scores)
        assert len(a.fills) > 0, name                             # the comparison is not vacuous
        assert {"cash_after", "shares_after", "realised_pnl"} <= set(a.fills.columns)


def _fitted_linear(data, window=20):
    ss = S.samples(S.range_steps(data, 1, horizon=10), window)
    lab = ss.labelled()
    return RidgeWindows(window, 10.0, D.fitted_scaler(lab)).fit(lab.X, lab.target), ss


def test_sequence_strategy_live_scores_equal_precomputed_scores():
    model, _ = _fitted_linear(walk(150, 10, seed=21))
    test_data = walk(120, 10, seed=22)
    ss = S.samples(S.range_steps(test_data, 2, horizon=10), 20)
    pred = ss.keys().assign(score=D.predict_by_date(model, ss))
    strat = SequenceModelStrategy(model, "linear", 10, 0.0, 3)
    res = Engine().run(test_data, strat)
    chk = D.live_check(pd.DataFrame(strat.predictions), pred)
    assert chk["compared"] > 500 and chk["max_abs_diff"] == 0.0 and chk["only_live"] == chk["only_precomputed"] == 0
    assert len(res.fills) > 0
    # The live check raises on any disagreement.
    bad = pred.assign(score=pred["score"] + np.where(pred.index == 100, 1e-3, 0.0))
    with pytest.raises(AssertionError, match="differ"):
        D.live_check(pd.DataFrame(strat.predictions), bad)


class Always:
    """A predictor that wants to buy everything, as much as possible."""
    window = 20

    def predict(self, X):
        return np.full(len(X), 1e9)


def test_a_model_cannot_bypass_the_engine_limits():
    data = walk(120, 12, seed=31)
    c = PortfolioConstraints()
    res = Engine(c).run(data, SequenceModelStrategy(Always(), "greedy", 10, 0.0, top_k=12))
    eq = res.equity
    assert (eq["invested"] <= c.max_invested_fraction * eq["equity"].shift(1).fillna(c.initial_capital) * 1.05).all()
    buys = res.fills[res.fills["side"] == "buy"]
    assert (buys["traded_value"] <= c.max_position_fraction * c.initial_capital * 1.5).all()
    assert (eq["cash"] >= -1e-6).all()
    assert len(res.rejections) > 0      # the engine refused orders beyond the limits


def test_no_scores_before_a_complete_window():
    data = walk(80, 6, seed=41)
    model, _ = _fitted_linear(walk(150, 6, seed=40))
    strat = SequenceModelStrategy(model, "linear", 10, 0.0, 3)
    Engine().run(data, strat)
    sessions = sorted(set(data.members["trade_date"]))
    first = min(p["trade_date"] for p in strat.predictions)
    assert sessions.index(first) == 33 + 19
