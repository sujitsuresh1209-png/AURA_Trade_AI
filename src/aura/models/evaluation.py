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
