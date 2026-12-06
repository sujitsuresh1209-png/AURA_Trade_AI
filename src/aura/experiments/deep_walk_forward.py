"""Phase 3 driver: exploratory chronological walk-forward for the sequence models and controls.

For each fold (training ranges -> one later test range):

1. Data comes only from ``load_backtest_data`` on accepted ranges; windows never cross a
   range (``aura.models.sequences``).
2. Model selection uses the fold's training sessions only: the last ``fraction`` of them
   are validation, separated from the fitting sessions by ``purge + embargo`` sessions.
   Each configuration of the small fixed grid is scored by mean daily rank IC on
   validation (networks also stop early on it). The test range is never used to choose
   anything.
3. The selected configuration is refitted on all training samples (networks for the epoch
   count chosen on validation) with each seed; the reported model is the mean of the
   seeds' scores (``SeedAverage``). Scalers are fitted on the samples being fitted only.
4. Test predictions are computed in batch and, independently, by the strategy inside the
   engine from truncated data each day; the two must agree (``live_vs_precomputed``).
5. A label-shuffle control retrains the selected configuration on targets shuffled within
   each training session; its test rank IC should be near zero.
6. Every model trades through the same ``SequenceModelStrategy`` rule in the unchanged
   Phase 2.1 engine, costs and limits, net, gross and the sensitivity variants, next to the
   benchmarks rerun on the same range.

Everything here is EXPLORATORY: all accepted ranges were examined in Phase 2.
Checkpoints go to ``model_dir`` and outputs to ``out_dir`` (both outside Git).
"""
from __future__ import annotations

import json
import logging
import pickle
import platform
import time
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd

from aura.backtest_data import load_backtest_data
from aura.backtesting.benchmarks import index_buy_and_hold
from aura.experiments.walk_forward import Runner, data_fingerprint
from aura.models import evaluation
from aura.models import sequences as S
from aura.models.linear_baseline import RidgeWindows
from aura.models.predictors import SeedAverage
from aura.models.scaling import RobustScaler
from aura.models.xgboost_regressor import XGBLastStep
from aura.models.xgboost_regressor import grid as xgb_grid
from aura.strategies.base import CashOnly
from aura.strategies.equal_weight import EqualWeight
from aura.strategies.prediction import SequenceModelStrategy
from aura.strategies.rule_based_swing import RuleBasedSwing

log = logging.getLogger(__name__)
LIVE_TOLERANCE = 1e-6


# -------------------------------------------------------------------------------------------
def inner_split(ss: S.SampleSet, fraction: float, purge: int, embargo: int) -> tuple[np.ndarray, np.ndarray, dict]:
    """Chronological fit / validation masks over the training sessions, with a gap of
    ``purge + embargo`` sessions between the last fitting and the first validation session."""
    sessions = sorted(set(ss.dates))
    cut = int(len(sessions) * (1 - fraction))
    gap = purge + embargo
    if cut - gap < 20:
        raise ValueError(f"not enough training sessions ({len(sessions)}) for the inner split")
    val_start, fit_end = sessions[cut], sessions[cut - gap - 1]
    fit = np.array([d <= fit_end for d in ss.dates])
    val = np.array([d >= val_start for d in ss.dates])
    return fit, val, {"fit_end": str(fit_end), "validation_start": str(val_start), "gap_sessions": gap,
                      "fit_sessions": cut - gap, "validation_sessions": len(sessions) - cut}


def fitted_scaler(ss: S.SampleSet) -> RobustScaler:
    return RobustScaler(S.MARKET_CHANNELS).fit(S.market_rows(ss))


def val_ic(pred: np.ndarray, ss: S.SampleSet) -> float:
    ic = evaluation.daily_rank_ic(ss.dates, pred, ss.target)
    return float(ic.mean()) if len(ic) else float("nan")


def shuffled_within_dates(ss: S.SampleSet, seed: int) -> S.SampleSet:
    rng = np.random.default_rng(seed)
    y = ss.target.copy()
    for d in np.unique(ss.dates.astype("datetime64[D]")):
        idx = np.nonzero(ss.dates.astype("datetime64[D]") == d)[0]
        y[idx] = y[rng.permutation(idx)]
    out = ss.subset(np.ones(len(ss), bool))
    out.target = y
    return out


def predict_by_date(predictor, ss: S.SampleSet) -> np.ndarray:
    """Batch predictions computed one decision date at a time, in the same row order and
    batch composition the live strategy uses."""
    out = np.empty(len(ss))
    d64 = ss.dates.astype("datetime64[D]")
    for d in np.unique(d64):
        m = d64 == d
        out[m] = predictor.predict(ss.X[m])
    return out


# -------------------------------------------------------------------------------------------
class ModelFitter:
    """Selection and final fit for one model kind on one fold's training data."""

    def __init__(self, cfg, model_dir: Path):
        self.cfg, self.model_dir = cfg, model_dir
        v, t = cfg["validation"], cfg["training"]
        self.fraction, self.purge, self.embargo = float(v["fraction"]), int(v["purge_sessions"]), int(
            v["embargo_sessions"])
        self.seeds = [int(s) for s in t["seeds"]]
        self.t = t

    def train_cfg(self):
        from aura.models.deep.base import TrainConfig

        t = self.t
        return TrainConfig(max_epochs=int(t["max_epochs"]), patience=int(t["patience"]),
                           batch_size=int(t["batch_size"]), lr=float(t["lr"]), weight_decay=float(t["weight_decay"]),
                           threads=int(t["threads"]))

    # One model kind: returns (predictor, info, refit(train_set, seed) for the shuffle control).
    def fit(self, kind: str, train: dict[int, S.SampleSet], fold: str):
        spec = self.cfg["models"][kind]
        configs = self._configs(kind, spec)
        results = []
        splits = {}
        for c in configs:
            ss = train[c["window"]]
            if c["window"] not in splits:
                splits[c["window"]] = inner_split(ss, self.fraction, self.purge, self.embargo)
            fit, val, info = splits[c["window"]]
            f, v = ss.subset(fit), ss.subset(val)
            sc = fitted_scaler(f)
            t0 = time.time()
            score, extra = self._select_one(kind, c, f, v, sc)
            results.append({**c, "validation_rank_ic": score, **extra, "seconds": round(time.time() - t0, 1)})
            log.info("fold %s %s %s: validation rank IC %.4f", fold, kind, c, score)
        best = max(results, key=lambda r: (np.nan_to_num(r["validation_rank_ic"], nan=-9), -self._size(r)))
        chosen = {k: best[k] for k in configs[0]}
        ss = train[chosen["window"]]
        sc = fitted_scaler(ss)
        members, ckpts = [], []
        seeds = [0] if kind == "linear" else self.seeds
        for seed in seeds:
            m = self._final(kind, chosen, best, ss, sc, seed)
            members.append(m)
            ckpts.append(self._save(m, kind, fold, seed))
        info = {"grid": results, "selected": chosen, "split": splits[chosen["window"]][2],
                "train_samples": len(ss), "train_sessions": len(set(ss.dates)), "seeds": seeds,
                "checkpoints": ckpts}
        if "best_epoch" in best:
            info["refit_epochs"] = best["best_epoch"]

        def refit(other: S.SampleSet, seed: int = 0):
            return self._final(kind, chosen, best, other, fitted_scaler(other), seed)

        return SeedAverage(members, kind), info, refit

    @staticmethod
    def _configs(kind, spec):
        w = [int(x) for x in spec["windows"]]
        if kind == "linear":
            return [{"window": a, "alpha": float(b)} for a in w for b in spec["alpha"]]
        if kind == "xgboost_excess":
            return [{"window": a, **p} for a in w for p in xgb_grid()]
        if kind == "mlp":
            return [{"window": a, "hidden": int(h)} for a in w for h in spec["hidden"]]
        return [{"window": a, "hidden": int(h), "layers": int(n)} for a in w for h in spec["hidden"]
                for n in spec["layers"]]

    @staticmethod
    def _size(r):  # tie-break towards the smaller model
        return r["window"] * r.get("hidden", 1) * r.get("layers", 1) * r.get("n_estimators", 1) / r.get("alpha", 1)

    def _arch(self, kind, c):
        a = {"kind": kind, "n_features": len(S.INPUT_FEATURES), "window": c["window"], "hidden": c["hidden"],
             "dropout": float(self.t["dropout"])}
        if kind in ("gru", "lstm"):
            a["layers"] = c["layers"]
        return a

    def _select_one(self, kind, c, f, v, sc):
        if kind == "linear":
            m = RidgeWindows(c["window"], c["alpha"], sc).fit(f.X, f.target)
            return val_ic(m.predict(v.X), v), {}
        if kind == "xgboost_excess":
            p = {k: c[k] for k in c if k != "window"}
            m = XGBLastStep(c["window"], p, sc, 0).fit(f.X, f.target)
            return val_ic(m.predict(v.X), v), {}
        from aura.models.deep import base, networks

        tc = self.train_cfg()
        base.seed_everything(0, tc.threads)
        net = networks.build(self._arch(kind, c))
        h = base.train(net, sc.transform(f.X), f.target, tc, 0, sc.transform(v.X), v.target, v.dates)
        return h.best_val_ic, {"best_epoch": h.best_epoch, "epochs_run": len(h.epochs),
                               "parameters": networks.n_parameters(net)}

    def _final(self, kind, c, best, ss, sc, seed):
        if kind == "linear":
            return RidgeWindows(c["window"], c["alpha"], sc).fit(ss.X, ss.target)
        if kind == "xgboost_excess":
            p = {k: c[k] for k in c if k != "window"}
            return XGBLastStep(c["window"], p, sc, seed).fit(ss.X, ss.target)
        from aura.models.deep import base, networks

        tc = self.train_cfg()
        base.seed_everything(seed, tc.threads)
        arch = self._arch(kind, c)
        net = networks.build(arch)
        h = base.train(net, sc.transform(ss.X), ss.target, tc, seed, epochs=max(int(best["best_epoch"]), 1))
        net.eval()
        return base.TorchPredictor(net, sc, c["window"], arch, kind, seed, h)

    def _save(self, m, kind, fold, seed) -> dict:
        import hashlib

        d = self.model_dir / f"fold{fold}"
        d.mkdir(parents=True, exist_ok=True)
        if hasattr(m, "save"):
            p = d / f"{kind}_seed{seed}.pt"
            return {"path": str(p), "file_sha256": m.save(p), "weights_sha256": m.weights_sha256()}
        p = d / f"{kind}_seed{seed}.pkl"
        data = pickle.dumps(m)
        p.write_bytes(data)
        return {"path": str(p), "file_sha256": hashlib.sha256(data).hexdigest()}


# -------------------------------------------------------------------------------------------
def environment() -> dict:
    import sklearn
    import xgboost

    env = {"python": platform.python_version(), "platform": platform.platform(), "numpy": np.__version__,
           "pandas": pd.__version__, "sklearn": sklearn.__version__, "xgboost": xgboost.__version__}
    try:
        from importlib.metadata import version

        env.update({"torch": version("torch"), "device": "cpu (threads: config training.threads)"})
    except ImportError:  # pragma: no cover - torch is optional for the non-network models
        env["torch"] = None
    return env


def dataset_summary(steps: dict[int, S.RangeSteps], windows: list[int], horizon: int) -> list[dict]:
    rows = []
    for k, rs in steps.items():
        for w in windows:
            ss = S.samples(rs, w)
            lab = ss.labelled()
            rows.append({"range": k, "start": str(rs.sessions[0]), "end": str(rs.sessions[-1]),
                         "sessions": len(rs.sessions), "securities": len(rs.sids), "window": w, "horizon": horizon,
                         "samples": len(ss), "labelled_samples": len(lab),
                         "decision_sessions": len(set(ss.dates)), "labelled_sessions": len(set(lab.dates)),
                         **ss.dropped,
                         "benchmark_sessions": int(np.isfinite(rs.benchmark).sum())})
    return rows


def post_warmup_return(equity: pd.DataFrame, start) -> float:
    """Return from the close of ``start`` to the end of the range (common evaluation window)."""
    e = equity.set_index("trade_date")["equity"]
    e = e[e.index >= start]
    return float(e.iloc[-1] / e.iloc[0] - 1) if len(e) else float("nan")


def run(conn, cfg, out_dir: Path, model_dir: Path, models: list[str], commit: str = "") -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    r = Runner(cfg, out_dir)
    horizon = int(cfg["target"]["horizon"])
    coverage = float(cfg["target"]["min_benchmark_coverage"])
    tr = cfg["trading"]
    sw, ew = cfg["strategies"]["rule_based_swing"], cfg["strategies"]["equal_weight"]
    manifest = {"validation_status": "EXPLORATORY: every accepted range was examined in Phase 2; not independent "
                                     "out-of-sample evidence",
                "config": cfg.raw, "config_sha256": cfg.sha256, "code_commit": commit, "models": models,
                "environment": environment(), "ranges": {}, "folds": {}}
    needed = sorted({k for f in cfg["folds"] for k in [*f["train"], f["test"]]})
    datas, steps = {}, {}
    for k in needed:
        start, end = cfg.ranges[k - 1]
        datas[k] = load_backtest_data(conn, start, end, cfg["index"], cfg["adjust"])
        steps[k] = S.range_steps(datas[k], k, horizon, coverage)
        manifest["ranges"][k] = {"start": str(start), "end": str(end), "sessions": len(steps[k].sessions),
                                 "data_sha256": data_fingerprint(datas[k])}
    windows = sorted({int(w) for m in models for w in cfg["models"][m]["windows"]})
    pd.DataFrame(dataset_summary(steps, windows, horizon)).to_csv(out_dir / "dataset_summary.csv", index=False)
    fitter = ModelFitter(cfg, model_dir)
    pred_rows = []
    for f in cfg["folds"]:
        name, k = f["name"], int(f["test"])
        data = datas[k]
        log.info("fold %s: train %s -> test range %d", name, f["train"], k)
        fold_info = {"train_ranges": list(f["train"]), "test_range": k, "models": {}}
        # Benchmarks on the test range.
        r.record(k, data, index_buy_and_hold(data, r.constraints.initial_capital), "reference")
        list(r.run_strategy(k, data, CashOnly, variants={"net"}))
        for frac in ew["invested_fractions"]:
            c = replace(r.constraints, max_invested_fraction=max(frac, r.constraints.max_invested_fraction)) \
                if frac > r.constraints.max_invested_fraction else r.constraints
            list(r.run_strategy(k, data, lambda fr=frac: EqualWeight(fr, float(ew["band"])), constraints=c))
        list(r.run_strategy(k, data, lambda: RuleBasedSwing(sw["atr_multiple"], sw["max_hold"], sw["rsi_low"],
                                                            sw["rsi_high"])))
        train = {w: S.concat([S.samples(steps[j], w).labelled() for j in f["train"]]) for w in windows}
        tests = {w: S.samples(steps[k], w) for w in windows}
        for kind in models:
            t0 = time.time()
            predictor, info, refit = fitter.fit(kind, {w: train[w] for w in train}, name)
            w = predictor.window
            test = tests[w]
            score = predict_by_date(predictor, test)
            pred = test.keys().assign(score=score, excess=test.excess, target=test.target,
                                      forward_return=test.forward_return, fold=name, model=kind)
            pred_rows.append(pred)
            info["test_metrics"] = evaluation.ranking_metrics(pred, int(tr["top_k"]), horizon)
            info["fit_seconds"] = round(time.time() - t0, 1)
            if kind in cfg.raw.get("controls", {}).get("label_shuffle", []):
                ctl = refit(shuffled_within_dates(train[w], seed=12345), 0)
                cp = test.keys().assign(score=predict_by_date(ctl, test), excess=test.excess, target=test.target)
                info["label_shuffle_test_metrics"] = evaluation.ranking_metrics(cp, int(tr["top_k"]), horizon)
            strat = None
            for _v, strat, _res in r.run_strategy(k, data, lambda p=predictor, kd=kind: SequenceModelStrategy(
                    p, kd, horizon, float(tr["min_score"]), int(tr["top_k"]), float(tr["atr_multiple"]))):
                pass
            info["live_vs_precomputed"] = live_check(pd.DataFrame(strat.predictions), pred)
            fold_info["models"][kind] = info
            log.info("fold %s %s: test rank IC %.4f (%.0fs)", name, kind, info["test_metrics"].get("rank_ic_mean"),
                     time.time() - t0)
        manifest["folds"][name] = fold_info
    summary = pd.DataFrame(r.rows)
    preds = pd.concat(pred_rows, ignore_index=True) if pred_rows else pd.DataFrame()
    if len(preds):
        preds.to_csv(out_dir / "predictions.csv", index=False)
        summary = add_post_warmup(summary, out_dir, preds)
    summary.to_csv(out_dir / "summary.csv", index=False)
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2, default=str))
    return {"summary": summary, "manifest": manifest, "predictions": preds}


def live_check(live: pd.DataFrame, pred: pd.DataFrame) -> dict:
    """The strategy's in-engine scores (truncated data, one day at a time) against the batch
    scores on the precomputed windows. Raises if they differ: that would mean the two paths
    see different data (a look-ahead or a bug)."""
    if live.empty:
        return {"compared": 0}
    dates = set(live["trade_date"])
    pre = pred[pred["trade_date"].isin(dates)]
    a = set(zip(live["trade_date"], live["security_id"]))
    b = set(zip(pre["trade_date"], pre["security_id"]))
    chk = live.merge(pre, on=["trade_date", "security_id"], suffixes=("_live", "_pre"))
    diff = float((chk["score_live"] - chk["score_pre"]).abs().max())
    out = {"compared": len(chk), "max_abs_diff": diff, "only_live": len(a - b), "only_precomputed": len(b - a),
           "precomputed_dates_not_scored_live": int(pred["trade_date"].nunique() - len(dates))}
    if a != b or not diff <= LIVE_TOLERANCE:
        raise AssertionError(f"live and precomputed predictions differ: {out}")
    return out


def add_post_warmup(summary: pd.DataFrame, out_dir: Path, preds: pd.DataFrame) -> pd.DataFrame:
    """Return of every strategy from a common start: the close of the latest first-scored
    date among the models in that fold (before it a model cannot trade: feature warm-up plus
    window), so benchmarks and models are also compared over the same sessions."""
    starts = preds.groupby(["fold", "model"])["trade_date"].min().groupby("fold").max()
    rng_of_fold = preds.groupby("fold")["range"].first()
    vals = []
    for _, row in summary.iterrows():
        fold = [f for f, k in rng_of_fold.items() if k == row["range"]]
        if not fold:
            vals.append(np.nan)
            continue
        start = starts[fold[0]]
        eq = pd.read_csv(out_dir / f"range{row['range']}" / f"{row['strategy']}__{row['variant']}" / "equity.csv",
                         parse_dates=["trade_date"])
        eq["trade_date"] = eq["trade_date"].dt.date
        vals.append(post_warmup_return(eq, start))
    return summary.assign(common_start=summary["range"].map(
        {k: str(starts[f]) for f, k in rng_of_fold.items()}), return_from_common_start=vals)
