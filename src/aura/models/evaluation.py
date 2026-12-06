"""Prediction-quality metrics for out-of-sample predictions.

Accuracy alone is not reported as success: precision, recall and F1 at the decision
threshold, ROC-AUC, the Brier score, a calibration table and prediction stability are
reported together, next to the base rate (the share of label-1 rows), and always alongside
the trading results after costs.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.metrics import (
    brier_score_loss,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)


def prediction_metrics(pred: pd.DataFrame, threshold: float = 0.5) -> dict:
    """``pred``: trade_date, security_id, prob, label (rows with a label)."""
    p = pred.dropna(subset=["label"])
    if p.empty:
        return {"rows": 0}
    y = p["label"].astype(int).to_numpy()
    s = p["prob"].to_numpy()
    yhat = (s >= threshold).astype(int)
    out = {
        "rows": len(p), "sessions": int(p["trade_date"].nunique()), "base_rate": float(y.mean()),
        "predicted_positive_rate": float(yhat.mean()),
        "precision": float(precision_score(y, yhat, zero_division=0)),
        "recall": float(recall_score(y, yhat, zero_division=0)),
        "f1": float(f1_score(y, yhat, zero_division=0)),
        "roc_auc": float(roc_auc_score(y, s)) if len(set(y)) == 2 else float("nan"),
        "brier": float(brier_score_loss(y, s)),
        "brier_base_rate": float(brier_score_loss(y, np.full_like(s, y.mean(), dtype=float))),
    }
    out.update(stability(p))
    return out


def calibration_table(pred: pd.DataFrame, bins: int = 10) -> pd.DataFrame:
    p = pred.dropna(subset=["label"]).copy()
    p["bin"] = pd.qcut(p["prob"].rank(method="first"), q=min(bins, len(p)), labels=False)
    return p.groupby("bin").agg(rows=("prob", "size"), mean_predicted=("prob", "mean"),
                                observed_rate=("label", "mean")).reset_index()


def stability(pred: pd.DataFrame, top: int = 5) -> dict:
    """Day-to-day rank correlation of scores across stocks, and how many of the top picks
    stay in the top the next day."""
    wide = pred.pivot(index="trade_date", columns="security_id", values="prob").sort_index()
    corrs, keep = [], []
    for a, b in zip(wide.index[:-1], wide.index[1:]):
        x, y = wide.loc[a], wide.loc[b]
        both = x.notna() & y.notna()
        if both.sum() >= 5:
            corrs.append(spearmanr(x[both], y[both]).statistic)
            ta, tb = set(x[both].nlargest(top).index), set(y[both].nlargest(top).index)
            keep.append(len(ta & tb) / top)
    return {"rank_corr_day_to_day": float(np.nanmean(corrs)) if corrs else float("nan"),
            "top5_retention_day_to_day": float(np.mean(keep)) if keep else float("nan")}


# Phase 3: regression and ranking metrics --------------------------------------------------
def daily_rank_ic(dates, score, y, min_names: int = 5) -> pd.Series:
    """Spearman correlation between scores and realised values, computed separately on each
    decision date (the cross-section the strategy ranks), indexed by date."""
    df = pd.DataFrame({"d": dates, "s": np.asarray(score, float), "y": np.asarray(y, float)}).dropna()
    if df.empty:
        return pd.Series(dtype=float)
    g = df.groupby("d")
    df["rs"] = g["s"].rank()
    df["ry"] = g["y"].rank()
    df["n"] = g["s"].transform("size")
    df = df[df["n"] >= min_names]
    if df.empty:
        return pd.Series(dtype=float)
    g = df.groupby("d")
    a = df["rs"] - g["rs"].transform("mean")
    b = df["ry"] - g["ry"].transform("mean")
    num = (a * b).groupby(df["d"]).sum()
    den = np.sqrt((a * a).groupby(df["d"]).sum() * (b * b).groupby(df["d"]).sum())
    return (num / den.where(den > 0)).dropna().sort_index()


def block_bootstrap_ci(x, block: int = 10, n_boot: int = 2000, level: float = 0.90, seed: int = 0) -> tuple:
    """Moving-block bootstrap interval for the mean of a serially correlated series (blocks
    of ``block`` consecutive values keep the overlap of 10-session targets together)."""
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    if len(x) < 2 * block:
        return float("nan"), float("nan")
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(len(x) / block))
    starts = rng.integers(0, len(x) - block + 1, size=(n_boot, nb))
    idx = (starts[:, :, None] + np.arange(block)[None, None, :]).reshape(n_boot, -1)[:, : len(x)]
    means = x[idx].mean(axis=1)
    lo, hi = np.percentile(means, [(1 - level) / 2 * 100, (1 + level) / 2 * 100])
    return float(lo), float(hi)


def ranking_metrics(pred: pd.DataFrame, top_k: int = 3, horizon: int = 10) -> dict:
    """``pred``: trade_date, security_id, score, excess (raw excess return), target
    (standardised excess). Rows without a label are ignored."""
    p = pred.dropna(subset=["excess", "score"])
    if p.empty:
        return {"rows": 0}
    ic = daily_rank_ic(p["trade_date"], p["score"], p["excess"])
    dates = list(ic.index)
    non_overlap = ic.iloc[::horizon]       # every h-th date: non-overlapping targets
    lo, hi = block_bootstrap_ci(ic.to_numpy(), block=horizon)
    srt = p.sort_values(["trade_date", "score"], ascending=[True, False])
    top = srt.groupby("trade_date").head(top_k)
    bottom = srt.groupby("trade_date").tail(top_k)
    spread = (top.groupby("trade_date")["excess"].mean() - bottom.groupby("trade_date")["excess"].mean())
    t = p["target"].to_numpy(float)
    s = p["score"].to_numpy(float)
    ok = np.isfinite(t)
    return {
        "rows": len(p), "sessions": len(dates),
        "rank_ic_mean": float(ic.mean()) if len(ic) else float("nan"),
        "rank_ic_sd": float(ic.std(ddof=1)) if len(ic) > 1 else float("nan"),
        "rank_ic_ci90_low": lo, "rank_ic_ci90_high": hi,
        "rank_ic_positive_share": float((ic > 0).mean()) if len(ic) else float("nan"),
        "rank_ic_non_overlapping_mean": float(non_overlap.mean()) if len(non_overlap) else float("nan"),
        "rank_ic_non_overlapping_n": len(non_overlap),
        "top_k_excess_mean": float(top.groupby("trade_date")["excess"].mean().mean()),
        "top_bottom_spread_mean": float(spread.mean()),
        "top_k_hit_rate": float((top["excess"] > 0).mean()),
        "directional_accuracy": float((np.sign(s) == np.sign(p["excess"].to_numpy(float))).mean()),
        "mae_target": float(np.abs(s[ok] - t[ok]).mean()) if ok.any() else float("nan"),
        "rmse_target": float(np.sqrt(((s[ok] - t[ok]) ** 2).mean())) if ok.any() else float("nan"),
        "rmse_zero_forecast": float(np.sqrt((t[ok] ** 2).mean())) if ok.any() else float("nan"),
        "score_sd": float(np.std(s)),
    }
