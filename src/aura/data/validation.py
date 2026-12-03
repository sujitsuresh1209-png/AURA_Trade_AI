"""Data validation: every check returns issues; nothing is silently "fixed".

An issue has a severity:

* ``error``   : the row is wrong and must not be used (e.g. high < low).
* ``warning`` : suspicious and needs a look (e.g. a 35 % move with no corporate action).
* ``info``    : worth knowing (e.g. zero-volume day).
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

import re

import numpy as np
import pandas as pd

KEY = ["trade_date", "symbol", "series"]
EXTREME_MOVE = 0.20  # NSE price bands rarely allow more than 20 % in a session
IMPLIED_ACTION_THRESHOLD = 0.02  # close(t-1)/prev_close(t) off by >2 % => NSE adjusted PREVCLOSE (rare)
TRUNCATED_FILE_RATIO = 0.5  # a day with < 50 % of the median row count is suspect


@dataclass(frozen=True)
class Issue:
    check: str
    severity: str
    trade_date: object
    symbol: str | None
    detail: str

    def to_dict(self) -> dict:
        return asdict(self)


def _issues(df: pd.DataFrame, check: str, severity: str, detail_fn) -> list[Issue]:
    return [
        Issue(check, severity, r.trade_date, getattr(r, "symbol", None), detail_fn(r))
        for r in df.itertuples(index=False)
    ]


def check_duplicates(df: pd.DataFrame) -> list[Issue]:
    dup = df[df.duplicated(KEY, keep=False)].drop_duplicates(KEY)
    return _issues(dup, "duplicate_row", "error", lambda r: f"duplicate {r.series} row")


def check_missing_values(df: pd.DataFrame) -> list[Issue]:
    cols = ["open", "high", "low", "close", "prev_close", "volume"]
    bad = df[df[cols].isna().any(axis=1)]
    return _issues(
        bad, "missing_value", "error",
        lambda r: "missing: " + ", ".join(c for c in cols if pd.isna(getattr(r, c))),
    )


def check_ohlc(df: pd.DataFrame) -> list[Issue]:
    p = df.dropna(subset=["open", "high", "low", "close"])
    nonpos = p[(p[["open", "high", "low", "close"]] <= 0).any(axis=1)]
    out = _issues(nonpos, "non_positive_price", "error", lambda r: f"O/H/L/C {r.open}/{r.high}/{r.low}/{r.close}")
    eps = 1e-9
    bad = p[
        (p["high"] + eps < p[["open", "close", "low"]].max(axis=1))
        | (p["low"] - eps > p[["open", "close", "high"]].min(axis=1))
    ]
    out += _issues(bad, "ohlc_inconsistent", "error", lambda r: f"O/H/L/C {r.open}/{r.high}/{r.low}/{r.close}")
    return out


def check_zero_volume(df: pd.DataFrame) -> list[Issue]:
    z = df[df["volume"].fillna(0) == 0]
    return _issues(z, "zero_volume", "info", lambda r: "no shares traded")


def check_extreme_moves(df: pd.DataFrame, known_action_dates: set[tuple[str, object]] | None = None) -> list[Issue]:
    """Close-to-prev_close moves beyond EXTREME_MOVE.

    NSE normally does not adjust PREVCLOSE for corporate actions, so an unrecorded split,
    bonus or demerger usually shows up here (unless it moves the price by less than
    EXTREME_MOVE, e.g. a 1:5 bonus)."""
    known = known_action_dates or set()
    p = df.dropna(subset=["close", "prev_close"])
    p = p[p["prev_close"] > 0]
    ret = p["close"] / p["prev_close"] - 1
    big = p.assign(ret=ret)[ret.abs() > EXTREME_MOVE]
    big = big[[(s, d) not in known for s, d in zip(big["symbol"], big["trade_date"])]]
    return _issues(big, "extreme_move", "warning", lambda r: f"{r.ret:+.1%} vs previous close")


def check_exchange_adjustments(
    df: pd.DataFrame, known_action_dates: set[tuple[str, object]] | None = None
) -> list[Issue]:
    """Find days where NSE adjusted PREVCLOSE (close(t-1) != prev_close(t)), which signals a
    corporate action. Flags those missing from our actions table. Real NSE data adjusts
    PREVCLOSE only rarely; ``check_extreme_moves`` catches the usual unadjusted case."""
    known = known_action_dates or set()
    out: list[Issue] = []
    days = sorted(df["trade_date"].unique())
    prev_day = dict(zip(days[1:], days[:-1]))
    eq = df.sort_values(["symbol", "series", "trade_date"])
    for (sym, series), g in eq.groupby(["symbol", "series"], sort=False):
        ratio = g["close"].shift(1) / g["prev_close"]
        # Only compare adjacent sessions; across a data gap the ratio means nothing.
        adjacent = g["trade_date"].shift(1) == g["trade_date"].map(prev_day)
        hit = g.assign(ratio=ratio)[adjacent & ((ratio - 1).abs() > IMPLIED_ACTION_THRESHOLD)]
        for r in hit.itertuples(index=False):
            if (sym, r.trade_date) in known:
                continue
            out.append(
                Issue(
                    "unrecorded_corporate_action", "warning", r.trade_date, sym,
                    f"exchange-adjusted prev_close: implied ratio {r.ratio:.4g} with no matching "
                    "corporate action (or a gap in our data)",
                )
            )
    return out


def check_gaps(df: pd.DataFrame, trading_days: list) -> list[Issue]:
    """Trading days missing for a symbol between its first and last appearance."""
    days = pd.Index(sorted(trading_days))
    out: list[Issue] = []
    for sym, g in df.groupby("symbol"):
        present = set(g["trade_date"])
        span = days[(days >= g["trade_date"].min()) & (days <= g["trade_date"].max())]
        missing = [d for d in span if d not in present]
        if missing:
            preview = ", ".join(str(d) for d in missing[:5]) + (" ..." if len(missing) > 5 else "")
            out.append(Issue("missing_days", "warning" if len(missing) <= 5 else "info",
                             missing[0], sym, f"{len(missing)} missing session(s): {preview}"))
    return out


def check_stale_prices(df: pd.DataFrame, run_length: int = 5) -> list[Issue]:
    """Same close for ``run_length``+ consecutive sessions with no volume: likely stale data."""
    out: list[Issue] = []
    for sym, g in df.sort_values("trade_date").groupby("symbol"):
        flat = (g["close"].diff() == 0) & (g["volume"].fillna(0) == 0)
        run = flat.groupby((~flat).cumsum()).cumsum()
        hits = g[run == run_length]
        out += _issues(hits, "stale_price", "warning", lambda r: f"close unchanged with no volume for {run_length}+ sessions")
    return out


PROBABLE_ACTION_DROP = 0.40  # a fall this large is beyond NSE price bands in normal trading
ACTION_SEARCH_DAYS = 7
SHARE_COUNT_ACTIONS = ("split", "bonus", "consolidation", "rights", "demerger", "other")
_ENTITLEMENT = re.compile(r"-RE\d*$")  # rights entitlements, which decay to zero by design


def check_unexplained_price_jumps(
    df: pd.DataFrame, actions: pd.DataFrame, first_session: dict[str, object]
) -> list[Issue]:
    """Error for a close more than 40 % below the previous close with no recorded share-count
    action within a week, unless it is the symbol's first session (a new listing, e.g. a
    demerged company, whose base price is set from the parent).

    Phase 1 verification found such jumps for real splits missing from NSE's book-closure
    files (e.g. SHRIRAMFIN, 5x on 2025-01-10). Left unrecorded they corrupt every adjusted
    series, so they block the quality run until the action is supplied."""
    p = df.dropna(subset=["close", "prev_close"])
    p = p[(p["prev_close"] > 0) & (p["close"] < (1 - PROBABLE_ACTION_DROP) * p["prev_close"])]
    p = p[~p["symbol"].str.contains(_ENTITLEMENT)]
    p = p[[first_session.get(s) != d for s, d in zip(p["symbol"], p["trade_date"])]]
    if p.empty:
        return []
    acts = actions[actions["action_type"].isin(SHARE_COUNT_ACTIONS)] if not actions.empty else actions
    by_symbol = {s: pd.to_datetime(g["ex_date"]) for s, g in acts.groupby("symbol")} if not acts.empty else {}
    out = []
    for r in p.itertuples(index=False):
        ex = by_symbol.get(r.symbol)
        if ex is not None and ((ex - pd.Timestamp(r.trade_date)).abs() <= pd.Timedelta(days=ACTION_SEARCH_DAYS)).any():
            continue
        out.append(Issue("probable_unrecorded_action", "error", r.trade_date, r.symbol,
                         f"close {r.close:g} vs previous close {r.prev_close:g} ({r.prev_close / r.close:.3g}x) "
                         "with no recorded split/bonus/demerger: supply the corporate action"))
    return out


def check_daily_row_counts(df: pd.DataFrame) -> list[Issue]:
    counts = df.groupby("trade_date").size()
    if counts.empty:
        return []
    median = float(np.median(counts))
    low = counts[counts < TRUNCATED_FILE_RATIO * median]
    return [
        Issue("truncated_day", "error", d, None, f"{n} rows vs median {median:.0f}: file may be truncated")
        for d, n in low.items()
    ]


def validate_prices(
    df: pd.DataFrame,
    trading_days: list | None = None,
    known_action_dates: set[tuple[str, object]] | None = None,
) -> list[Issue]:
    """Run every price check. ``df`` uses the canonical bhavcopy columns."""
    issues = (
        check_duplicates(df)
        + check_missing_values(df)
        + check_ohlc(df)
        + check_daily_row_counts(df)
        + check_extreme_moves(df, known_action_dates)
        + check_exchange_adjustments(df, known_action_dates)
        + check_stale_prices(df)
        + check_zero_volume(df)
    )
    if trading_days:
        issues += check_gaps(df, trading_days)
    return issues


def issues_frame(issues: list[Issue]) -> pd.DataFrame:
    return pd.DataFrame([i.to_dict() for i in issues], columns=list(Issue.__dataclass_fields__))
