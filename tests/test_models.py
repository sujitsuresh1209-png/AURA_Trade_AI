"""Targets, XGBoost selection, evaluation, experiment config (SYNTHETIC data only)."""
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from test_features_strategies import walk

from aura.backtesting.engine import Engine
from aura.experiments import configuration
from aura.experiments.walk_forward import dataset
from aura.models import evaluation, targets
from aura.models.features import FEATURES
from aura.models.xgboost_model import select_and_fit
from aura.strategies.xgboost_strategy import XGBoostStrategy

ROOT = Path(__file__).resolve().parents[1]


def test_forward_return_is_next_open_to_open_after_horizon_and_stays_in_range():
    a = pd.DataFrame({1: [10.0, 11, 12, 13, 14, 15, 16, 17]})
    f = targets.forward_returns(a, {1: 7}, horizon=3)
    assert f[1].iloc[0] == pytest.approx(14 / 11 - 1)   # decide at 0: in at open 1, out at open 4
    assert f[1].iloc[3] == pytest.approx(17 / 14 - 1)
    assert f[1].iloc[4:].isna().all()                    # exit would be after the range end


def test_forward_return_exits_early_when_membership_ends():
    a = pd.DataFrame({1: [10.0, 11, 12, 13, 14, 15, 16, 17]})
    f = targets.forward_returns(a, {1: 4}, horizon=3)   # last member session: index 4
    assert f[1].iloc[0] == pytest.approx(14 / 11 - 1)
    assert f[1].iloc[2] == pytest.approx(14 / 13 - 1)    # forced exit at the open of session 4
    assert f[1].iloc[3:].isna().all()                    # entry on/after the last session: none
    lab = targets.labels(f, hurdle=0.1)
    assert lab[1].iloc[0] == 1 and lab[1].iloc[2] == 0 and np.isnan(lab[1].iloc[5])


def _rows(n_sessions=120, seed=1):
    rng = np.random.default_rng(seed)
    days = pd.bdate_range("2024-01-01", periods=n_sessions).date
    rows = pd.DataFrame([(d, s) for d in days for s in range(10)], columns=["trade_date", "security_id"])
    for f in FEATURES:
        rows[f] = rng.normal(size=len(rows))
    rows["label"] = (rows["ret_5"] + rng.normal(scale=1.0, size=len(rows)) > 0).astype(float)
    return rows


def test_model_selection_is_deterministic_and_purges_before_validation():
    rows = _rows()
    a, b = select_and_fit(rows, seed=0), select_and_fit(rows, seed=0)
    x = rows.head(50)
    assert np.array_equal(a.predict(x), b.predict(x)) and a.params == b.params
    assert len(a.validation) == 8 and a.train_rows == len(rows)
    sessions = sorted(set(rows["trade_date"]))
    # 6 sessions purged: a label made on the last fitting session ends before validation starts.
    assert sessions.index(a.validation_start) - sessions.index(a.fit_end) == 7
    with pytest.raises(ValueError, match="not enough"):
        select_and_fit(rows[rows["trade_date"] < rows["trade_date"].iloc[0] + pd.Timedelta(days=10)])


def test_prediction_metrics_and_calibration():
    pred = pd.DataFrame({"trade_date": [date(2024, 1, d) for d in (1, 1, 2, 2, 3, 3) for _ in range(1)] * 1,
                         "security_id": [1, 2, 1, 2, 1, 2], "prob": [0.9, 0.2, 0.8, 0.3, 0.4, 0.6],
                         "label": [1, 0, 1, 0, 0, 1]})
    m = evaluation.prediction_metrics(pred)
    assert m["precision"] == 1.0 and m["recall"] == 1.0 and m["roc_auc"] == 1.0
    assert m["base_rate"] == 0.5 and m["brier"] < m["brier_base_rate"]
    cal = evaluation.calibration_table(pred, bins=3)
    assert cal["rows"].sum() == 6


def test_dataset_rows_use_only_members_with_prices_and_labels_within_the_range():
    data = walk(n_sessions=60)
    ds = dataset(data, horizon=5, hurdle=0.005)
    sessions = sorted(set(data.members["trade_date"]))
    assert ds.loc[ds["trade_date"] >= sessions[-6], "label"].isna().all()
    assert ds.loc[ds["trade_date"] < sessions[-6], "label"].notna().all()
    assert set(ds.columns) >= {"trade_date", "security_id", "forward_return", "label", *FEATURES}


def test_xgboost_strategy_live_features_match_the_precomputed_dataset():
    train = dataset(walk(n_sessions=90, seed=11), 5, 0.005)
    fitted = select_and_fit(train, seed=0)
    test_data = walk(n_sessions=60, seed=12)
    strat = XGBoostStrategy(fitted)
    res = Engine().run(test_data, strat)
    pre = dataset(test_data, 5, 0.005)
    pre["prob"] = fitted.predict(pre)
    live = pd.DataFrame(strat.predictions).merge(pre, on=["trade_date", "security_id"], suffixes=("", "_pre"))
    assert len(live) > 0 and (live["prob"] - live["prob_pre"]).abs().max() < 1e-9
    assert set(res.trades["exit_reason"]) <= {"horizon_exit", "stop_loss", "range_end", "leaves_index"}


def test_experiment_config_accepts_only_the_six_ranges_and_a_final_holdout(tmp_path):
    cfg = configuration.load(ROOT / "experiments" / "phase2.toml")
    assert cfg.ranges == list(configuration.ACCEPTED_RANGES) and cfg.holdout == 6
    text = (ROOT / "experiments" / "phase2.toml").read_text()
    bad = tmp_path / "bad.toml"
    bad.write_text(text.replace('["2023-01-02", "2024-01-09"]', '["2023-01-02", "2024-01-10"]'))
    with pytest.raises(ValueError, match="not one of the six"):
        configuration.load(bad)
    bad.write_text(text.replace('index = "NIFTY 50"', 'index = "NIFTY 500"'))
    with pytest.raises(ValueError, match="NIFTY 50"):
        configuration.load(bad)
    bad.write_text(text.replace("holdout_range = 6", "holdout_range = 3"))
    with pytest.raises(ValueError, match="holdout"):
        configuration.load(bad)
