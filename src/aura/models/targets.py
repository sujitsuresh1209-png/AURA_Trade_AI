"""Prediction target: forward swing return, as the strategy would trade it.

For a decision at the close of session T (entry at the open of T+1, exit at the open of
T+1+h, h = ``horizon`` sessions held):

    forward_return(T) = adj_open[T+1+h] / adj_open[T+1] - 1

If the security's index membership (and so its data in this range) ends before T+1+h, the
exit is at the open of its last member session, as the engine's forced exit does. Rows are
not dropped for leaving the index (that would bias the labels towards survivors). A row has
no target when T+1 is not a session of the range, when there is no price at T+1, or when
the exit would fall after the range end: no label ever uses data from another range.

    label(T) = 1 if forward_return(T) > hurdle else 0

``hurdle`` is a fixed estimate of the round-trip cost (fees both sides plus slippage), so
label 1 means "would have covered its costs". It is fixed in advance, not tuned.
Labels for consecutive sessions overlap (they share h-1 days); walk_forward purges
``horizon + 1`` sessions between a training and a validation period.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

DEFAULT_HORIZON = 5
# 0.1% STT each side + 0.015% stamp duty + exchange/SEBI/GST (~0.01%) + 10 bp slippage each
# side ~= 0.43%; rounded up.
DEFAULT_HURDLE = 0.005


def forward_returns(adj_open: pd.DataFrame, last_member_index: dict, horizon: int = DEFAULT_HORIZON) -> pd.DataFrame:
    """Wide frame (session x security) of forward returns. ``last_member_index[sid]`` is the
    position (0-based, in ``adj_open``'s index) of the security's last member session."""
    n = len(adj_open)
    out = pd.DataFrame(np.nan, index=adj_open.index, columns=adj_open.columns)
    a = adj_open.to_numpy(float)
    for j, sid in enumerate(adj_open.columns):
        last = min(last_member_index.get(sid, n - 1), n - 1)
        leaves_early = last < n - 1           # membership ends before the range does
        for t in range(n - 1):
            entry = t + 1
            if entry > last:
                break
            if entry + horizon <= last:
                exit_ = entry + horizon       # the full holding period
            elif leaves_early:
                exit_ = last                  # forced exit before leaving the index
            else:
                continue                      # would run past the range end: no label
            if exit_ == entry or np.isnan(a[entry, j]) or np.isnan(a[exit_, j]):
                continue
            out.iat[t, j] = a[exit_, j] / a[entry, j] - 1
    return out


def labels(fwd: pd.DataFrame, hurdle: float = DEFAULT_HURDLE) -> pd.DataFrame:
    return (fwd > hurdle).astype(float).where(fwd.notna())


# Phase 3 primary target ------------------------------------------------------------------
PHASE3_HORIZON = 10
MIN_BENCHMARK_COVERAGE = 0.8


def excess_forward_returns(fwd: pd.DataFrame, members: pd.DataFrame,
                           min_coverage: float = MIN_BENCHMARK_COVERAGE) -> tuple[pd.DataFrame, pd.Series]:
    """Forward return in excess of the equal-weight constituent benchmark.

    ``fwd`` comes from ``forward_returns`` (entry at the open of T+1, exit at the open of
    T+1+h, or the forced exit of a security leaving the index). The benchmark for decision
    date T is the equal-weight average of ``fwd`` over the securities that are index
    members on T and have a forward return: an equal-weight portfolio of T's constituents
    bought at the open of T+1, whose leavers are sold at their forced exit and held as cash
    (no interest) for the rest of the window. Securities that join after T are not in it:
    they were not candidates on T.

    A date's benchmark (and so every excess return on it) is NaN when fewer than
    ``min_coverage`` of T's members have a forward return: near the range end only the
    early leavers have one, and an average of leavers alone is not the constituent
    benchmark. Returns (excess frame, benchmark series)."""
    m = members.reindex(index=fwd.index, columns=fwd.columns).fillna(False).astype(bool)
    f = fwd.where(m)
    n_members = m.sum(axis=1)
    n_valid = f.notna().sum(axis=1)
    ok = (n_members > 0) & (n_valid >= min_coverage * n_members)
    bench = f.mean(axis=1, skipna=True).where(ok)
    return f.sub(bench, axis=0), bench
