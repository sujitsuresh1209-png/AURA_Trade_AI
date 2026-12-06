"""Phase 3 sequence inputs: fixed-length windows of per-session features, one per
(security, decision session), built from one accepted range at a time.

Per-session inputs are the existing ``features.FEATURES`` (from ``features.compute``, not
re-implemented) plus ``features.SEQUENCE_FEATURES``. Stock-level inputs are scaled per
session across that session's index members (``scaling.cross_sectional``); the three
market-level inputs are left raw here and scaled by a training-fitted ``RobustScaler``
stored with each model.

Window rule for a sample (security s, decision session T), window length L:

* the L steps are sessions T-L+1 .. T of the *same range* (one range is processed at a
  time, so a window cannot cross a range boundary, where the restricted corporate actions
  sit);
* s is an index member on T and has a price on T (it is tradable on T);
* every input at every step is a finite number: an incomplete window is dropped, never
  padded or forward-filled (warm-up, a missing price, or history before the gateway's first
  price for s);
* steps before s joined the index are used when the gateway supplied in-range prices for
  them (inputs only look backwards; s is only *scored* on member sessions);
* samples are keyed by ``security_id`` (ISIN-based identity), never by symbol.

The same ``step_values`` function serves the batch dataset and the live strategy (which
calls it on data truncated at the current close); ``tests/test_sequences.py`` checks the
two agree and that removing future sessions never changes a window.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from aura.models import features as F
from aura.models import scaling, targets

INPUT_FEATURES = tuple(F.FEATURES) + tuple(F.SEQUENCE_FEATURES)
MARKET_FEATURES = ("mkt_ret_5", "mkt_close_sma20", "breadth_sma20")
MARKET_CHANNELS = tuple(INPUT_FEATURES.index(f) for f in MARKET_FEATURES)
PANEL_KEYS = ("adj_open", "adj_high", "adj_low", "adj_close", "adj_volume")


def step_values(panels: dict, index_close: pd.Series, member_panel: pd.DataFrame,
                feats: dict | None = None) -> np.ndarray:
    """(sessions, securities, len(INPUT_FEATURES)) array: stock features scaled across each
    session's members, market features raw. ``feats`` may pass a precomputed
    ``features.compute`` result for the same panels."""
    feats = feats if feats is not None else F.compute(panels, index_close, member_panel)
    seq = F.compute_sequence(panels)
    cols = panels["adj_close"].columns
    mem = member_panel.reindex(index=panels["adj_close"].index, columns=cols).fillna(False).to_numpy(bool)
    out = np.empty((len(panels["adj_close"]), len(cols), len(INPUT_FEATURES)), dtype=float)
    for j, name in enumerate(INPUT_FEATURES):
        x = (feats[name] if name in feats else seq[name]).reindex(columns=cols).to_numpy(float)
        out[:, :, j] = x if name in MARKET_FEATURES else scaling.cross_sectional(x, mem)
    return out


def complete_windows(values: np.ndarray, window: int) -> np.ndarray:
    """(sessions, securities) booleans: True where the window ending at that session is
    complete (all ``window`` steps exist and are finite)."""
    bad = ~np.isfinite(values).all(axis=2)
    c = np.vstack([np.zeros((1, bad.shape[1]), int), np.cumsum(bad, axis=0)])
    T = values.shape[0]
    ok = np.zeros(bad.shape, bool)
    if T >= window:
        ok[window - 1:] = (c[window:] - c[:-window]) == 0
    return ok


def take_windows(values: np.ndarray, t_idx: np.ndarray, s_idx: np.ndarray, window: int) -> np.ndarray:
    steps = t_idx[:, None] - np.arange(window - 1, -1, -1)[None, :]
    return values[steps, s_idx[:, None], :].astype(np.float32)


@dataclass
class RangeSteps:
    """One range's per-session inputs and targets (before windowing)."""
    range_no: int
    sessions: list
    sids: list
    values: np.ndarray             # (T, S, F)
    tradable: np.ndarray           # (T, S) member with a price
    members: np.ndarray            # (T, S)
    forward_return: np.ndarray     # (T, S)
    excess: np.ndarray             # (T, S) excess over the equal-weight constituent benchmark
    target: np.ndarray             # (T, S) cross-sectionally standardised excess (training target)
    benchmark: np.ndarray          # (T,)


def range_steps(data, range_no: int, horizon: int = targets.PHASE3_HORIZON,
                min_coverage: float = targets.MIN_BENCHMARK_COVERAGE) -> RangeSteps:
    """Inputs and targets for one range of gateway data (``BacktestData``)."""
    from aura.backtesting.engine import MarketData

    mkt = MarketData(data)
    panels = {k: mkt.panels[k] for k in PANEL_KEYS}
    values = step_values(panels, mkt.index["close"], mkt.member_panel)
    pos = {d: i for i, d in enumerate(mkt.sessions)}
    last_idx = {sid: pos[d] for sid, d in mkt.last_member_session.items()}
    fwd = targets.forward_returns(mkt.panels["adj_open"], last_idx, horizon)
    excess, bench = targets.excess_forward_returns(fwd, mkt.member_panel, min_coverage)
    members = mkt.member_panel.reindex(columns=fwd.columns).to_numpy(bool)
    # Same rule as the engine's Context.tradable: a member with a complete bar that session.
    bar = np.ones(members.shape, bool)
    for f in ("adj_open", "adj_high", "adj_low", "adj_close", "open", "close"):
        bar &= mkt.panels[f].reindex(columns=fwd.columns).notna().to_numpy()
    tradable = members & bar
    ex = excess.to_numpy(float)
    return RangeSteps(range_no, list(mkt.sessions), [int(s) for s in fwd.columns], values, tradable, members,
                      fwd.to_numpy(float), ex, scaling.cross_sectional_target(ex, members), bench.to_numpy(float))


@dataclass
class SampleSet:
    X: np.ndarray                  # (N, L, F) float32; market channels raw
    target: np.ndarray             # (N,) standardised excess (NaN: no label)
    excess: np.ndarray
    forward_return: np.ndarray
    dates: np.ndarray              # (N,) datetime.date objects
    sids: np.ndarray
    range_no: np.ndarray
    window: int
    dropped: dict = field(default_factory=dict)

    def __len__(self) -> int:
        return len(self.target)

    def subset(self, mask: np.ndarray) -> SampleSet:
        return SampleSet(self.X[mask], self.target[mask], self.excess[mask], self.forward_return[mask],
                         self.dates[mask], self.sids[mask], self.range_no[mask], self.window)

    def labelled(self) -> SampleSet:
        return self.subset(np.isfinite(self.target))

    def keys(self) -> pd.DataFrame:
        return pd.DataFrame({"trade_date": self.dates, "security_id": self.sids, "range": self.range_no})


def samples(rs: RangeSteps, window: int) -> SampleSet:
    """Every complete window ending on a session where the security is tradable. Unlabelled
    samples (no forward return or benchmark) are kept for prediction; training uses
    ``labelled()``. ``dropped`` counts tradable member-sessions without a complete window."""
    ok = complete_windows(rs.values, window)
    use = rs.tradable & ok
    t_idx, s_idx = np.nonzero(use)
    order = np.lexsort((s_idx, t_idx))
    t_idx, s_idx = t_idx[order], s_idx[order]
    dropped = {"tradable_member_sessions": int(rs.tradable.sum()),
               "incomplete_window": int((rs.tradable & ~ok).sum()),
               "incomplete_window_after_warmup": int((rs.tradable & ~ok)[min(F.MAX_WARMUP + window, len(ok)):].sum())}
    s = SampleSet(take_windows(rs.values, t_idx, s_idx, window), rs.target[t_idx, s_idx], rs.excess[t_idx, s_idx],
                  rs.forward_return[t_idx, s_idx], np.array([rs.sessions[t] for t in t_idx], dtype=object),
                  np.array([rs.sids[s] for s in s_idx], dtype=np.int64), np.full(len(t_idx), rs.range_no), window,
                  dropped)
    return s


def concat(sets: list[SampleSet]) -> SampleSet:
    w = {s.window for s in sets}
    if len(w) != 1:
        raise ValueError("cannot join sample sets with different windows")
    return SampleSet(np.concatenate([s.X for s in sets]), *(np.concatenate([getattr(s, k) for s in sets]) for k in (
        "target", "excess", "forward_return", "dates", "sids", "range_no")), w.pop())


def market_rows(ss: SampleSet) -> np.ndarray:
    """One row of raw market inputs per decision session (last step), for fitting the scaler."""
    last = ss.X[:, -1, :][:, list(MARKET_CHANNELS)]
    _, first = np.unique(ss.dates.astype("datetime64[D]"), return_index=True)
    return last[np.sort(first)]
