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
DIVIDEND_FIT = 0.10  # ex-dividend price (prev close - dividend) within 10% of the close
RESUMPTION_GAP_DAYS = 30  # calendar days without a trade before a session counts as a resumption
# An unparsed "other" action (capital reduction, scheme...) is not adjusted, so it does not
# explain a drop: the drop stays an error until the action is understood.
SHARE_COUNT_ACTIONS = ("split", "bonus", "consolidation", "rights", "demerger")
_SPLIT_LIKE = ("split", "consolidation", "bonus")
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
    p = df.dropna(subset=["close"])
    if "prev_close" not in p:
        p = p.assign(prev_close=np.nan)
    one = p.sort_values(["symbol", "trade_date"]).drop_duplicates(["symbol", "trade_date"])
    one = one.assign(last_traded_on=one.groupby("symbol")["trade_date"].shift(),
                     last_close=one.groupby("symbol")["close"].shift())
    p = p.drop(columns=[c for c in ("last_traded_on", "last_close") if c in p]).merge(
        one[["symbol", "trade_date", "last_traded_on", "last_close"]], on=["symbol", "trade_date"], how="left")
    # A drop against NSE's PREVCLOSE, or against the last traded close in the data: after a
    # suspension NSE may adjust PREVCLOSE for an action no source records (real case:
    # BESTAGRO, last close 1163.50 on 2023-07-26, PREVCLOSE 667.40 on 2024-04-10).
    limit = 1 - PROBABLE_ACTION_DROP
    vs_prev = (p["prev_close"] > 0) & (p["close"] < limit * p["prev_close"])
    vs_last = (p["last_close"] > 0) & (p["close"] < limit * p["last_close"])
    p = p[vs_prev.fillna(False) | vs_last.fillna(False)]
    p = p[~p["symbol"].str.contains(_ENTITLEMENT)]
    p = p[[first_session.get(s) != d for s, d in zip(p["symbol"], p["trade_date"])]]
    if p.empty:
        return []
    acts = actions[actions["action_type"].isin(SHARE_COUNT_ACTIONS)] if not actions.empty else actions
    if not acts.empty and "price_ratio" in acts:
        # A split/bonus/consolidation without a ratio cannot be applied, so it explains nothing
        # (real case: Bc "FV SPLT FRM RS 299.92 TO" for HDFCNIFIT, 2024-02-02, text cut off).
        unusable = acts["action_type"].isin(_SPLIT_LIKE) & acts["price_ratio"].isna()
        acts = acts[~unusable]
    by_symbol = {s: pd.to_datetime(g["ex_date"]) for s, g in acts.groupby("symbol")} if not acts.empty else {}
    divs = actions[(actions["action_type"] == "dividend") & actions["cash_amount"].notna()
                   & (actions["parse_status"] != "needs_review")] if not actions.empty and "cash_amount" in actions \
        else pd.DataFrame(columns=["symbol", "ex_date", "cash_amount"])
    div_on = {(s, d): float(c) for s, d, c in zip(divs["symbol"], divs["ex_date"], divs["cash_amount"])}
    out = []
    for r in p.itertuples(index=False):
        ex = by_symbol.get(r.symbol)
        if ex is not None and ((ex - pd.Timestamp(r.trade_date)).abs() <= pd.Timedelta(days=ACTION_SEARCH_DAYS)).any():
            continue
        ref = r.prev_close if r.prev_close and not pd.isna(r.prev_close) and r.close < limit * r.prev_close \
            else r.last_close
        cash = div_on.get((r.symbol, r.trade_date))
        if cash and r.prev_close > cash and abs(np.log((r.prev_close - cash) / r.close)) <= np.log(1 + DIVIDEND_FIT):
            # Real case: SETCO 2026-06-02, interim dividend Rs 13: 28.62 - 13 = 15.62, close 15.93;
            # MCAP shows no share-count change. A price fall, correctly kept in split-adjusted
            # prices and removed only in total-return mode.
            out.append(Issue("large_dividend_drop", "info", r.trade_date, r.symbol,
                             f"close {r.close:g} vs previous close {r.prev_close:g}: dividend Rs {cash:g} on the ex-date "
                             f"explains it (ex-dividend price {r.prev_close - cash:g})"))
            continue
        gap = ""
        if r.last_traded_on is not None and not pd.isna(r.last_traded_on) and (r.trade_date - r.last_traded_on).days > RESUMPTION_GAP_DAYS:
            # Not a reason to ignore it: an action (e.g. a capital reduction) can happen while a
            # stock is suspended, and the previous close is then years old.
            gap = (f"; first session after {(r.trade_date - r.last_traded_on).days} days without trading (last traded "
                   f"{r.last_traded_on}): may be price discovery after a suspension, or an action taken meanwhile")
        basis = (f"previous close {r.prev_close:g}" if ref is r.prev_close
                 else f"last traded close {r.last_close:g} (NSE previous close {r.prev_close:g})")
        out.append(Issue("probable_unrecorded_action", "error", r.trade_date, r.symbol,
                         f"close {r.close:g} vs {basis} ({ref / r.close:.3g}x) "
                         f"with no recorded split/bonus/demerger: supply the corporate action{gap}"))
    return out


ISIN_SEARCH_DAYS = 7


def check_isin_changes(df: pd.DataFrame, actions: pd.DataFrame) -> list[Issue]:
    """Warning when a symbol's ISIN changes with no split, consolidation or bonus within a week.

    A new ISIN usually means a face-value change (split/consolidation); it also follows
    partly-paid shares becoming fully paid, schemes of arrangement and some re-listings.
    Before NSE's MCAP file starts (Feb 2024) this is the only official share-count signal
    besides the Bc files, so an unexplained change is kept visible for review."""
    if df.empty or "isin" not in df:
        return []
    p = df.dropna(subset=["isin"]).sort_values(["symbol", "trade_date"])
    p = p.drop_duplicates(["symbol", "trade_date"])
    prev = p.groupby("symbol")["isin"].shift()
    last = p.groupby("symbol")["trade_date"].shift()
    ch = p[prev.notna() & (prev != p["isin"])].assign(prev_isin=prev, last_traded_on=last)
    if ch.empty:
        return []
    acts = actions[actions["action_type"].isin(_SPLIT_LIKE)] if not actions.empty else actions
    if not acts.empty and "price_ratio" in acts:
        acts = acts[acts["price_ratio"].notna()]  # a split with no ratio explains nothing
    by_symbol = {s: pd.to_datetime(g["ex_date"]) for s, g in acts.groupby("symbol")} if not acts.empty else {}
    out = []
    for r in ch.itertuples(index=False):
        ex = by_symbol.get(r.symbol)
        # From a week before the last session with the old ISIN (trading is often suspended
        # around a consolidation: VERTOZ ex 2025-06-25, new ISIN from 2025-07-11).
        lo = pd.Timestamp(r.last_traded_on) - pd.Timedelta(days=ISIN_SEARCH_DAYS)
        hi = pd.Timestamp(r.trade_date) + pd.Timedelta(days=ISIN_SEARCH_DAYS)
        if ex is not None and ((ex >= lo) & (ex <= hi)).any():
            continue
        out.append(Issue("isin_change_unexplained", "warning", r.trade_date, r.symbol,
                         f"ISIN {r.prev_isin} -> {r.isin} with no recorded split/consolidation/bonus within "
                         f"{ISIN_SEARCH_DAYS} days"))
    return out


def check_duplicate_actions(actions: pd.DataFrame) -> list[Issue]:
    """Error when two sources record the same applicable event (same symbol, ex-date, type,
    ratio and amount). The adjuster applies it once, but the sources must be reconciled."""
    if actions.empty or "source" not in actions:
        return []
    from aura.data.adjust import _export_dividends_first

    a = _export_dividends_first(actions)  # as the adjuster: export dividends replace Bc ones
    a = a[a["parse_status"] != "needs_review"].copy()
    a["_r"] = a["price_ratio"].astype(float).round(6)
    a["_c"] = a["cash_amount"].astype(float).round(6)
    out = []
    for (sym, ex, typ, _, _), g in a.groupby(["symbol", "ex_date", "action_type", "_r", "_c"], dropna=False):
        if g["source"].nunique() > 1:
            out.append(Issue("duplicate_action_across_sources", "error", ex, sym,
                             f"{typ} recorded by {sorted(g['source'].unique())}"))
    return out


def check_source_conflicts(actions: pd.DataFrame) -> list[Issue]:
    """Warning for each event that NSE's export and another source record differently and
    that could not be settled (the export row is held as needs_review and not applied).

    The other source's version is the one applied; the warning says so, with both values,
    so a wrong amount or date can be corrected by hand."""
    if actions.empty or "source" not in actions:
        return []
    exp = actions[(actions["source"] == "nse_corporate_actions_export") & (actions["parse_status"] == "needs_review")]
    others = actions[actions["source"] != "nse_corporate_actions_export"]
    out = []
    for _, e in exp.iterrows():
        near = others[(others["symbol"] == e["symbol"]) & (others["action_type"] == e["action_type"])
                      & ((others["ex_date"] - e["ex_date"]).apply(lambda d: abs(d.days)) <= 3)]
        if near.empty:
            continue
        held = "; ".join(f"{r['source']} {r['ex_date']} {r['purpose_raw']!r} "
                         f"({_fmt_value(r)}, {r['parse_status']})" for _, r in near.iterrows())
        out.append(Issue("action_source_conflict", "warning", e["ex_date"], e["symbol"],
                         f"{e['action_type']}: NSE export {e['ex_date']} {e['purpose_raw']!r} ({_fmt_value(e)}) "
                         f"vs {held}; the export version is not applied"))
    return out


def _fmt_value(r) -> str:
    for c in ("price_ratio", "cash_amount"):
        v = r.get(c)
        if v is not None and not pd.isna(v):
            return f"{c.split('_')[0]} {float(v):g}"
    return "no value"


SHARE_CAPITAL_SEVERITY = {
    "mismatch": ("share_capital_mismatch", "error",
                 "recorded action's ratio differs from NSE's issue-size/face-value change"),
    "mcap_only_unconfirmed": ("share_capital_unexplained_face_value_change", "error",
                              "face value changed in NSE's MCAP file, no recorded action, prices do not confirm"),
    "recorded_not_in_mcap": ("action_not_in_share_capital", "warning",
                             "recorded share-count action with no issue-size/face-value change in MCAP"),
    "issue_change_unexplained": ("share_capital_issue_change_unexplained", "info",
                                 ("issue size grew 1.2x or more with no recorded action and no matching price "
                                  "move (QIP, preferential or merger allotment?)")),
    "matched_by_exchange_adjustment": ("share_capital_partial_entitlement", "info",
                                       ("issue size grew less than the recorded ratio, NSE's adjusted previous "
                                        "close confirms the recorded ratio (entitlement partly waived)")),
    "mcap_only_confirmed": ("share_capital_action_supplied", "info",
                            "action missing from Bc files supplied from NSE's MCAP face-value change"),
    "mcap_bonus_inferred": ("share_capital_action_supplied", "info",
                            "bonus missing from Bc files inferred from MCAP issue size and price move"),
}


def share_capital_issues(report: list[dict]) -> list[Issue]:
    out = []
    for r in report:
        if r["status"] not in SHARE_CAPITAL_SEVERITY:
            continue
        check, sev, text = SHARE_CAPITAL_SEVERITY[r["status"]]
        d = r.get("ex_date") if r.get("ex_date") is not None and not pd.isna(r.get("ex_date")) else r.get("trade_date")
        facts = []
        if r.get("fv_before") is not None and not pd.isna(r.get("fv_before")):
            facts.append(f"face value {r['fv_before']:g} -> {r['fv_after']:g}")
        if r.get("issue_ratio") is not None and not pd.isna(r.get("issue_ratio")):
            facts.append(f"issue size x{r['issue_ratio']:.4g}")
        if r.get("recorded"):
            facts.append(f"recorded: {r['recorded']}")
        if r.get("observed_ratio") is not None and not pd.isna(r.get("observed_ratio")):
            facts.append(f"price move {r['observed_ratio']:.3g}x")
        out.append(Issue(check, sev, d, r["symbol"], f"{text}; " + "; ".join(facts)))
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
