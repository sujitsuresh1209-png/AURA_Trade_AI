"""Technical features from the gateway's adjusted price panels.

Rules every feature follows (tests/test_features.py checks them):

* **Backward-looking only.** A value on session T uses data from sessions up to and including
  T: rolling windows ending at T, or recursive smoothing from the range start. Recomputing
  on data truncated at T gives the same value at T.
* **Scale-free.** Every feature is a ratio or a return, so it does not depend on where the
  gateway anchors the price adjustment (the range end): no rupee price level is used.
* **Within one range.** Inputs are one range's panels; windows never reach across a range
  boundary. A window longer than the data so far gives NaN (warm-up), never a padded value.

Inputs are wide frames (session x security_id) of adjusted open/high/low/close and volume,
plus the index close series. Outputs are wide frames with the same shape.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

FEATURES = [
    "ret_1", "ret_5", "ret_10", "ret_20", "close_sma10", "close_sma20", "sma10_sma20", "rsi_14",
    "macd_hist", "atr_pct_14", "bb_pctb_20", "bb_width_20", "vol_10", "vol_20", "volume_ratio_20",
    "volume_chg_5", "rel_strength_10", "mkt_ret_5", "mkt_close_sma20", "breadth_sma20",
]
# Longest lookback among the features (MACD 26 + 9 signal); most need 20 sessions.
MAX_WARMUP = 35


def sma(x: pd.DataFrame, n: int) -> pd.DataFrame:
    return x.rolling(n, min_periods=n).mean()


def rsi(close: pd.DataFrame, n: int = 14) -> pd.DataFrame:
    d = close.diff()
    up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    down = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    rs = up / down
    return 100 - 100 / (1 + rs)


def atr_pct(high: pd.DataFrame, low: pd.DataFrame, close: pd.DataFrame, n: int = 14) -> pd.DataFrame:
    prev = close.shift(1)
    tr = np.maximum(high - low, np.maximum((high - prev).abs(), (low - prev).abs()))
    tr = tr.where(prev.notna())  # the first session has no previous close
    return tr.rolling(n, min_periods=n).mean() / close


def compute(panels: dict, index_close: pd.Series, members: pd.DataFrame | None = None) -> dict:
    """Feature frames from ``panels`` (keys adj_open/adj_high/adj_low/adj_close/adj_volume).
    ``members`` (optional, session x security_id booleans) limits the breadth calculation to
    index members on each session."""
    c, h, lo, v = panels["adj_close"], panels["adj_high"], panels["adj_low"], panels["adj_volume"]
    f: dict = {}
    for k in (1, 5, 10, 20):
        f[f"ret_{k}"] = c / c.shift(k) - 1
    s10, s20 = sma(c, 10), sma(c, 20)
    f["close_sma10"] = c / s10 - 1
    f["close_sma20"] = c / s20 - 1
    f["sma10_sma20"] = s10 / s20 - 1
    f["rsi_14"] = rsi(c, 14)
    ema12 = c.ewm(span=12, adjust=False, min_periods=12).mean()
    ema26 = c.ewm(span=26, adjust=False, min_periods=26).mean()
    macd = ema12 - ema26
    sig = macd.ewm(span=9, adjust=False, min_periods=9).mean()
    f["macd_hist"] = (macd - sig) / c
    f["atr_pct_14"] = atr_pct(h, lo, c, 14)
    sd20 = c.rolling(20, min_periods=20).std(ddof=0)
    f["bb_pctb_20"] = (c - (s20 - 2 * sd20)) / (4 * sd20)
    f["bb_width_20"] = 4 * sd20 / s20
    r1 = f["ret_1"]
    f["vol_10"] = r1.rolling(10, min_periods=10).std(ddof=1) * np.sqrt(252)
    f["vol_20"] = r1.rolling(20, min_periods=20).std(ddof=1) * np.sqrt(252)
    f["volume_ratio_20"] = v / sma(v, 20)
    f["volume_chg_5"] = sma(v, 5) / sma(v, 5).shift(5) - 1
    ix = index_close.astype(float)
    mret10 = ix / ix.shift(10) - 1
    f["rel_strength_10"] = f["ret_10"].sub(mret10, axis=0)
    mret5 = ix / ix.shift(5) - 1
    mtrend = ix / ix.rolling(20, min_periods=20).mean() - 1
    above = (c > s20).astype(float).where(s20.notna())
    if members is not None:
        above = above.where(members.reindex_like(above).fillna(False).astype(bool))
    breadth = above.mean(axis=1, skipna=True).where(above.notna().sum(axis=1) > 0)
    for name, series in (("mkt_ret_5", mret5), ("mkt_close_sma20", mtrend), ("breadth_sma20", breadth)):
        f[name] = pd.DataFrame(np.repeat(series.to_numpy()[:, None], c.shape[1], axis=1), index=c.index,
                               columns=c.columns)
    return f


def long_table(features: dict) -> pd.DataFrame:
    """Stack feature frames into rows of (trade_date, security_id, feature columns)."""
    parts = [features[name].stack(future_stack=True).rename(name) for name in FEATURES]
    out = pd.concat(parts, axis=1)
    out.index.names = ["trade_date", "security_id"]
    return out.reset_index()


# Phase 3: four bar-shape features with a one-session warm-up, used as extra per-step inputs
# of the sequence models (``FEATURES`` and ``compute`` are unchanged, so the Phase 2 XGBoost
# inputs are unaffected). Same rules: backward-looking, scale-free, within one range.
SEQUENCE_FEATURES = ["gap_1", "oc_ret", "range_pct", "close_loc"]


def compute_sequence(panels: dict) -> dict:
    """gap_1: open / previous close - 1 (overnight move); oc_ret: close / open - 1 (the day's
    move); range_pct: (high - low) / close; close_loc: where the close sits in the day's range
    (0 = low, 1 = high; 0.5 when high == low)."""
    o, c, h, lo = panels["adj_open"], panels["adj_close"], panels["adj_high"], panels["adj_low"]
    width = h - lo
    loc = ((c - lo) / width.where(width > 0)).where(width > 0, 0.5).where(c.notna() & width.notna())
    return {"gap_1": o / c.shift(1) - 1, "oc_ret": c / o - 1, "range_pct": width / c, "close_loc": loc}
