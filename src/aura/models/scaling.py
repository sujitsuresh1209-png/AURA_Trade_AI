"""Input scaling for the Phase 3 models. Nothing here ever sees a test period.

Two kinds of scaling, chosen so that no fitted parameter can carry information from the
future:

* **Per-date cross-sectional** (stock-level features): on each session, a feature is
  centred on the median and divided by the scaled median absolute deviation of that
  session's *index members*, then clipped to +-5. It uses only that session's values, so it
  has no fitted parameters at all and is identical whether computed on a whole range or on
  data truncated at that session (the live strategy's view).
* **Training-fitted robust scaler** (market-level features, which are the same for every
  stock on a session and so have no cross-section): median and inter-quartile range fitted
  on training sessions only, stored with the model, then applied unchanged to validation
  and test inputs, clipped to +-5.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

CLIP = 5.0
MIN_CROSS_SECTION = 5
MAD_TO_SD = 1.4826


def cross_sectional(x: np.ndarray, members: np.ndarray, clip: float = CLIP,
                    min_count: int = MIN_CROSS_SECTION) -> np.ndarray:
    """``x``: (sessions, securities) values; ``members``: same-shape booleans. Every security
    with a value (member or not, e.g. history before it joined) is scaled with the members'
    statistics of that session. Sessions with fewer than ``min_count`` member values give NaN."""
    x = np.asarray(x, float)
    ref = np.where(members & np.isfinite(x), x, np.nan)
    count = np.isfinite(ref).sum(axis=1)
    out = np.full_like(x, np.nan)
    ok = count >= min_count
    if not ok.any():
        return out
    r = ref[ok]
    med = np.nanmedian(r, axis=1, keepdims=True)
    scale = MAD_TO_SD * np.nanmedian(np.abs(r - med), axis=1, keepdims=True)
    sd = np.nanstd(r, axis=1, keepdims=True)
    scale = np.where(scale > 0, scale, sd)
    z = np.where(scale > 0, (x[ok] - med) / np.where(scale > 0, scale, 1.0), 0.0)
    z = np.where(np.isfinite(x[ok]), z, np.nan)
    out[ok] = np.clip(z, -clip, clip)
    return out


def cross_sectional_target(y: np.ndarray, members: np.ndarray, clip: float = CLIP) -> np.ndarray:
    """Training target: each session's excess returns divided by their cross-sectional
    standard deviation (mean already ~0 by construction), clipped to +-``clip``."""
    ref = np.where(members & np.isfinite(y), y, np.nan)
    n = np.isfinite(ref).sum(axis=1, keepdims=True)
    filled = np.where(np.isfinite(ref), ref, 0.0)
    mu = filled.sum(axis=1, keepdims=True) / np.maximum(n, 1)
    sd = np.sqrt((np.where(np.isfinite(ref), ref - mu, 0.0) ** 2).sum(axis=1, keepdims=True) / np.maximum(n, 1))
    with np.errstate(invalid="ignore", divide="ignore"):
        z = (y - mu) / np.where((sd > 0) & (n >= 2), sd, np.nan)
    return np.clip(z, -clip, clip)


@dataclass
class RobustScaler:
    """Median / IQR per channel, fitted on training rows only."""
    channels: tuple            # positions of the scaled channels in the feature axis
    median: np.ndarray | None = None
    iqr: np.ndarray | None = None
    clip: float = CLIP

    def fit(self, rows: np.ndarray) -> RobustScaler:
        """``rows``: (n, len(channels)) training values (one row per training session)."""
        rows = np.asarray(rows, float)
        rows = rows[np.isfinite(rows).all(axis=1)]
        if len(rows) < 10:
            raise ValueError("too few training rows to fit the market-feature scaler")
        self.median = np.median(rows, axis=0)
        q75, q25 = np.percentile(rows, [75, 25], axis=0)
        self.iqr = np.where(q75 - q25 > 0, q75 - q25, 1.0)
        return self

    def transform(self, X: np.ndarray) -> np.ndarray:
        """Scale channels of ``X`` (..., features); returns a new array."""
        if self.median is None:
            raise RuntimeError("scaler not fitted")
        out = np.array(X, dtype=np.float32, copy=True)
        ch = list(self.channels)
        out[..., ch] = np.clip((out[..., ch] - self.median) / self.iqr, -self.clip, self.clip)
        return out

    def state(self) -> dict:
        return {"channels": list(self.channels), "median": self.median.tolist(), "iqr": self.iqr.tolist(),
                "clip": self.clip}

    @classmethod
    def from_state(cls, s: dict) -> RobustScaler:
        return cls(tuple(s["channels"]), np.array(s["median"]), np.array(s["iqr"]), s["clip"])
