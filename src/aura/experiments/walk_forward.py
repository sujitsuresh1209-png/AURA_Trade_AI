"""Run the Phase 2 experiment: every strategy on every accepted range, separately.

Data: each range is loaded with ``load_backtest_data`` (the gate); nothing else is read.

XGBoost walk-forward: the model for range k is trained only on labelled rows of ranges
1..k-1 (labels never cross a range end; hyperparameters chosen on a purged chronological
split of that training data). Range 1 has no earlier data, so no model is evaluated on it.
The final range is the untouched holdout: it is excluded unless ``include_holdout`` is set,
which is done once, after the method is frozen.

Every strategy is run net (configured broker costs and slippage) and gross (no costs, no
slippage), plus the configured cost-sensitivity variants. Ranges are never joined.
"""
from __future__ import annotations

import hashlib
import json
import logging
from dataclasses import replace
from pathlib import Path

import pandas as pd

from aura.backtest_data import load_backtest_data
from aura.backtesting.benchmarks import index_buy_and_hold
from aura.backtesting.engine import Engine, MarketData
from aura.backtesting.execution import ExecutionModel
from aura.backtesting.portfolio import PortfolioConstraints
from aura.costs.india_equity import CostModel
from aura.models import evaluation, targets
from aura.models import features as F
from aura.models.xgboost_model import select_and_fit
from aura.strategies.base import CashOnly
from aura.strategies.equal_weight import EqualWeight
from aura.strategies.rule_based_swing import RuleBasedSwing
from aura.strategies.xgboost_strategy import XGBoostStrategy

log = logging.getLogger(__name__)


def data_fingerprint(data) -> str:
    h = hashlib.sha256()
    for df in (data.prices, data.members, data.index_levels):
        h.update(df.to_csv(index=False).encode())
    return h.hexdigest()


def dataset(data, horizon: int, hurdle: float) -> pd.DataFrame:
    """Rows (trade_date, security_id, features, forward_return, label) for every session on
    which the security is a member with a price. Features use data up to that session only;
    the label uses the next ``horizon`` sessions of the same range."""
    mkt = MarketData(data)
    feats = F.compute(mkt.panels, mkt.index["close"], mkt.member_panel)
    pos = {d: i for i, d in enumerate(mkt.sessions)}
    last_idx = {sid: pos[d] for sid, d in mkt.last_member_session.items()}
    fwd = targets.forward_returns(mkt.panels["adj_open"], last_idx, horizon)
    lab = targets.labels(fwd, hurdle)
    rows = F.long_table(feats)
    rows = rows.merge(fwd.stack(future_stack=True).rename("forward_return").reset_index()
                      .rename(columns={"level_0": "trade_date", "index": "trade_date"}),
                      on=["trade_date", "security_id"], how="left")
    rows = rows.merge(lab.stack(future_stack=True).rename("label").reset_index()
                      .rename(columns={"level_0": "trade_date", "index": "trade_date"}),
                      on=["trade_date", "security_id"], how="left")
    member = mkt.member_panel.stack().rename("member").reset_index().rename(columns={"level_0": "trade_date",
                                                                                      "index": "trade_date"})
    priced = mkt.panels["adj_close"].notna().stack().rename("priced").reset_index().rename(
        columns={"level_0": "trade_date", "index": "trade_date"})
    rows = rows.merge(member, on=["trade_date", "security_id"]).merge(priced, on=["trade_date", "security_id"])
    return rows[rows["member"] & rows["priced"]].drop(columns=["member", "priced"]).reset_index(drop=True)


class Runner:
    def __init__(self, cfg, out_dir: Path):
        self.cfg, self.out = cfg, out_dir
        p = cfg["portfolio"]
        self.constraints = PortfolioConstraints(float(p["initial_capital"]), float(p["max_position_fraction"]),
                                                float(p["max_invested_fraction"]), float(p["risk_per_trade_fraction"]))
        self.rows: list[dict] = []

    def engines(self, constraints=None):
        c = constraints or self.constraints
        cc = self.cfg["costs"]
        out = {"net": Engine(c, CostModel(cc["broker"]), ExecutionModel(float(cc["slippage_bps"]))),
               "gross": Engine(c, CostModel(enabled=False), ExecutionModel(0.0))}
        for s in self.cfg.raw.get("sensitivity", []):
            out[f"net_{s['broker']}_{s['slippage_bps']}bp"] = Engine(
                c, CostModel(s["broker"]), ExecutionModel(float(s["slippage_bps"])))
        return out

    def record(self, k, data, result, variant, extra=None) -> None:
        d = self.out / f"range{k}" / f"{result.strategy}__{variant}"
        result.write(d)
        self.rows.append({"range": k, "start": str(data.start), "end": str(data.end), "strategy": result.strategy,
                          "variant": variant, **result.metrics, **(extra or {})})

    def run_strategy(self, k, data, factory, constraints=None, variants=None):
        for variant, eng in self.engines(constraints).items():
            if variants is not None and variant not in variants:
                continue
            strat = factory()
            res = eng.run(data, strat)
            self.record(k, data, res, variant)
            yield variant, strat, res


def run(conn, cfg, out_dir: Path, include_holdout: bool = False) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    r = Runner(cfg, out_dir)
    m = cfg["model"]
    sw = cfg["strategies"]["rule_based_swing"]
    ew = cfg["strategies"]["equal_weight"]
    manifest = {"config": cfg.raw, "config_sha256": cfg.sha256, "include_holdout": include_holdout, "ranges": {}}
    datasets: dict[int, pd.DataFrame] = {}
    for k, (start, end) in enumerate(cfg.ranges, start=1):
        if k == cfg.holdout and not include_holdout:
            manifest["ranges"][k] = {"start": str(start), "end": str(end), "status": "holdout: not evaluated"}
            continue
        data = load_backtest_data(conn, start, end, cfg["index"], cfg["adjust"])
        manifest["ranges"][k] = {"start": str(start), "end": str(end), "sessions": int(data.members["trade_date"].nunique()),
                                 "data_sha256": data_fingerprint(data)}
        log.info("range %d %s..%s", k, start, end)
        r.record(k, data, index_buy_and_hold(data, r.constraints.initial_capital), "reference")
        list(r.run_strategy(k, data, CashOnly, variants={"net"}))
        for frac in ew["invested_fractions"]:
            c = replace(r.constraints, max_invested_fraction=max(frac, r.constraints.max_invested_fraction)) \
                if frac > r.constraints.max_invested_fraction else r.constraints
            list(r.run_strategy(k, data, lambda f=frac: EqualWeight(f, float(ew["band"])), constraints=c))
        list(r.run_strategy(k, data, lambda: RuleBasedSwing(sw["atr_multiple"], sw["max_hold"], sw["rsi_low"],
                                                            sw["rsi_high"])))
        datasets[k] = dataset(data, int(m["horizon"]), float(m["hurdle"]))
        datasets[k].to_csv(out_dir / f"range{k}" / "dataset.csv", index=False)
        earlier = [datasets[j] for j in sorted(datasets) if j < k]
        if not earlier:
            manifest["ranges"][k]["xgboost"] = "not evaluated: no earlier range to train on"
            continue
        train = pd.concat(earlier, ignore_index=True)
        fitted = select_and_fit(train, int(m["seed"]), float(m["validation_fraction"]), int(m["purge_sessions"]))
        test = datasets[k]
        pred = test[["trade_date", "security_id", "label", "forward_return"]].assign(prob=fitted.predict(test))
        pred.to_csv(out_dir / f"range{k}" / "predictions.csv", index=False)
        pm = evaluation.prediction_metrics(pred, float(m["min_prob"]))
        evaluation.calibration_table(pred).to_csv(out_dir / f"range{k}" / "calibration.csv", index=False)
        manifest["ranges"][k]["xgboost"] = {
            "train_ranges": sorted(j for j in datasets if j < k), "train_rows": fitted.train_rows,
            "train_sessions": [str(s) for s in fitted.train_sessions], "params": fitted.params,
            "validation": [[p, s] for p, s in fitted.validation], "train_base_rate": fitted.base_rate,
            "feature_importance": fitted.importance(), "prediction_metrics": pm}
        for _variant, strat, _res in r.run_strategy(
                k, data, lambda fm=fitted: XGBoostStrategy(fm, int(m["horizon"]), float(m["min_prob"]), int(m["top_k"]),
                                                 float(m["atr_multiple"]))):
            pass
        # The strategy computed features from its sliced view each day; they must give the same
        # probabilities as the precomputed dataset (no look-ahead in either path).
        live = pd.DataFrame(strat.predictions)
        if len(live):
            chk = live.merge(pred, on=["trade_date", "security_id"], suffixes=("_live", "_pre"))
            manifest["ranges"][k]["xgboost"]["live_vs_precomputed_max_abs_diff"] = float(
                (chk["prob_live"] - chk["prob_pre"]).abs().max())
    summary = pd.DataFrame(r.rows)
    summary.to_csv(out_dir / "summary.csv", index=False)
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2, default=str))
    return {"summary": summary, "manifest": manifest}
