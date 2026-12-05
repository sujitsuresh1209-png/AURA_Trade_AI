"""Price adjustment for corporate actions.

Principles (Phase 1 refinement C):

* Raw exchange prices are stored untouched. Adjusted series are *computed on read* from
  raw prices plus the corporate-actions table, so nothing is ever adjusted twice.
* ``assert_unadjusted`` refuses input that already looks adjusted (for example a
  third-party "adjusted close" series), which is the usual way double adjustment sneaks in.
* Two adjusted views:
    - ``split``  : share-count events only (split, bonus, consolidation, rights, demerger).
                   Use for technical indicators and price levels.
    - ``total``  : ``split`` plus dividends reinvested. Use for return calculations.

Independent checks of a parsed ratio (Phase 1 real-data verification, 2023-2026):

* NSE's bhavcopy PREVCLOSE is normally NOT adjusted for corporate actions: at ~98 % of
  share-count ex-dates it equals the previous raw close. The *observed ratio*
  prev close / close(t) (or / open(t) when an intraday move hides the event) is therefore the
  usual cross-check (``agrees_with_prices``).
* In the rare cases where NSE does adjust PREVCLOSE, the *exchange-implied ratio*
  close(t-1) / prev_close(t) is also compared (``agrees_with_exchange``) and, for an action
  without a parsed ratio, used as the ratio.
* Rights use TERP from the issue price; demergers use the Special Pre-Open Session price
  (the ex-date open), as NSE Indices do.
"""

from __future__ import annotations

import bisect
import logging
from dataclasses import dataclass

import numpy as np
import pandas as pd

log = logging.getLogger(__name__)

SHARE_COUNT_TYPES = {"split", "bonus", "consolidation", "rights", "demerger"}
RATIO_TOLERANCE = 0.02  # 2 % agreement required between parsed and exchange-implied ratios


class AlreadyAdjustedError(ValueError):
    """Input prices show no jump at a known share-count event: they are already adjusted."""


@dataclass(frozen=True)
class AppliedAdjustment:
    ex_date: object
    action_type: str
    price_ratio: float
    method: str  # "parsed" | "exchange_implied" | "rights_terp" | "demerger_spos"
    implied_ratio: float | None
    agrees_with_exchange: bool | None
    # Raw close(t-1)/close(t). Real NSE bhavcopies do NOT adjust PREVCLOSE for corporate
    # actions (Phase 1 verification: ~98 % of 2023-2026 ex-dates), so this raw move is the
    # usual independent check of a parsed ratio. None for ratios too small to tell apart
    # from a normal day's move.
    observed_ratio: float | None = None
    agrees_with_prices: bool | None = None


def implied_ratios(prices: pd.DataFrame) -> pd.Series:
    """close(t-1)/prev_close(t), indexed by trade_date. ``prices`` is one security, sorted."""
    p = prices.sort_values("trade_date")
    ratio = p["close"].shift(1) / p["prev_close"]
    return pd.Series(ratio.to_numpy(), index=p["trade_date"].to_numpy())


MIN_CHECKABLE_RATIO = 1.2  # |log ratio| below log(1.2) cannot be told apart from a normal day's move


def _agrees_with_move(ratio: float, observed: float | None) -> bool | None:
    """True if the raw price move is closer to ``ratio`` than to no change, with margin."""
    if observed is None or not np.isfinite(observed) or observed <= 0:
        return None
    if abs(np.log(ratio)) < np.log(MIN_CHECKABLE_RATIO):
        return None
    return bool(abs(np.log(observed / ratio)) <= abs(np.log(ratio)) / 2)


def _ratio_for_action(
    action: pd.Series, implied: float | None, prev_close: float | None, ex_open: float | None = None,
) -> tuple[float | None, str]:
    t = action["action_type"]
    parsed = action.get("price_ratio")
    parsed = None if parsed is None or pd.isna(parsed) else float(parsed)
    if t in {"split", "bonus", "consolidation"} and parsed is not None:
        return parsed, "parsed"
    if t == "rights":
        a, b, issue = action.get("ratio_num"), action.get("ratio_den"), action.get("cash_amount")
        if all(v is not None and not pd.isna(v) for v in (a, b, issue)) and prev_close:
            terp = (prev_close * b + issue * a) / (a + b)
            if terp > 0 and issue < prev_close:
                return prev_close / terp, "rights_terp"
    if implied is not None and np.isfinite(implied) and abs(implied - 1) > 0.005:
        return implied, "exchange_implied"
    if t == "demerger" and prev_close and ex_open and 0 < ex_open < prev_close:
        # NSE runs a Special Pre-Open Session on a demerger's ex-date; the discovered price is
        # the day's open, and NSE Indices value the spun-off entity at prev close - that price.
        return prev_close / ex_open, "demerger_spos"
    return None, "unresolved"


@dataclass(frozen=True)
class EventDecision:
    """What the engine did with one share-count action of a security, applied or not."""
    symbol: object
    action_type: str
    ex_date: object  # the action's ex-date as recorded
    session: object  # first trading session on or after it (None: no prices from then on)
    applied: bool
    reason: str  # "applied", "no_session", "unresolved" or "unconfirmed_needs_review"
    price_ratio: float | None
    method: str
    parse_status: object
    source: object
    prev_close: float | None
    ex_open: float | None
    implied_ratio: float | None
    agrees_with_exchange: bool | None
    observed_ratio: float | None
    agrees_with_prices: bool | None


def share_count_decisions(prices: pd.DataFrame, actions: pd.DataFrame) -> list[EventDecision]:
    """Resolve each share-count action of one security, recording the ones not applied."""
    if actions.empty:
        return []
    p = prices.sort_values("trade_date").reset_index(drop=True)
    implied = implied_ratios(p)
    by_date = p.set_index("trade_date")
    out: list[EventDecision] = []
    for _, act in actions[actions["action_type"].isin(SHARE_COUNT_TYPES)].iterrows():
        base = {"symbol": act.get("symbol"), "action_type": act["action_type"], "ex_date": act["ex_date"],
                "parse_status": act.get("parse_status"), "source": act.get("source")}
        ex = act["ex_date"]
        if ex not in by_date.index:
            # Ex-date not a trading day in our data: use the next available session.
            later = p.loc[p["trade_date"] >= ex, "trade_date"]
            if later.empty:
                out.append(EventDecision(**base, session=None, applied=False, reason="no_session",
                                         price_ratio=None, method="none", prev_close=None, ex_open=None,
                                         implied_ratio=None, agrees_with_exchange=None, observed_ratio=None,
                                         agrees_with_prices=None))
                continue
            ex = later.iloc[0]
        imp = implied.get(ex)
        imp = None if imp is None or pd.isna(imp) else float(imp)
        prev_rows = p.loc[p["trade_date"] < ex, "close"]
        prev_close = float(prev_rows.iloc[-1]) if not prev_rows.empty else None
        ex_open = float(by_date.loc[ex, "open"]) if "open" in by_date and pd.notna(by_date.loc[ex, "open"]) else None
        ratio, method = _ratio_for_action(act, imp, prev_close, ex_open)
        if ratio is None:
            log.warning("unresolved %s for %s on %s", act["action_type"], act.get("symbol"), ex)
            out.append(EventDecision(**base, session=ex, applied=False, reason="unresolved", price_ratio=None,
                                     method=method, prev_close=prev_close, ex_open=ex_open, implied_ratio=imp,
                                     agrees_with_exchange=None, observed_ratio=None, agrees_with_prices=None))
            continue
        agrees = None if imp is None or abs(imp - 1) <= 0.005 else bool(abs(ratio / imp - 1) <= RATIO_TOLERANCE)
        ex_close = by_date.loc[ex, "close"]
        observed = prev_close / float(ex_close) if prev_close and pd.notna(ex_close) and ex_close > 0 else None
        by_prices = _agrees_with_move(ratio, observed)
        if not by_prices and prev_close and ex_open and ex_open > 0:
            # The open is closest to the event; a large intraday move can hide it in the close
            # (real case: GOLDIAM bonus 1:3 on 2026-07-10, open 321.50 after 420.50, close 378).
            by_open = _agrees_with_move(ratio, prev_close / ex_open)
            if by_open:
                by_prices, observed = True, prev_close / ex_open
        applied, reason = True, "applied"
        if act.get("parse_status") == "needs_review" and method in ("parsed", "rights_terp") \
                and not (agrees or by_prices):
            # An unconfirmed action (e.g. withdrawn by NSE before its date, or a rights issue
            # whose price conflicts between sources) is not applied unless the prices show it.
            log.warning("skipping unconfirmed %s for %s on %s", act["action_type"], act.get("symbol"), ex)
            applied, reason = False, "unconfirmed_needs_review"
        out.append(EventDecision(**base, session=ex, applied=applied, reason=reason, price_ratio=ratio,
                                 method=method, prev_close=prev_close, ex_open=ex_open, implied_ratio=imp,
                                 agrees_with_exchange=agrees, observed_ratio=observed, agrees_with_prices=by_prices))
    return out


def share_count_adjustments(prices: pd.DataFrame, actions: pd.DataFrame) -> list[AppliedAdjustment]:
    """Resolve a price ratio for each share-count action of one security."""
    out = [AppliedAdjustment(d.session, d.action_type, d.price_ratio, d.method, d.implied_ratio,
                             d.agrees_with_exchange, d.observed_ratio, d.agrees_with_prices)
           for d in share_count_decisions(prices, actions) if d.applied]
    # One adjustment per ex-date: if a split and bonus share a date, multiply them.
    merged: dict = {}
    for a in out:
        if a.ex_date in merged:
            prev = merged[a.ex_date]
            r = prev.price_ratio * a.price_ratio
            merged[a.ex_date] = AppliedAdjustment(
                a.ex_date,
                f"{prev.action_type}+{a.action_type}",
                r,
                f"{prev.method}+{a.method}",
                a.implied_ratio,
                None if a.implied_ratio is None or abs(a.implied_ratio - 1) <= 0.005
                else bool(abs(r / a.implied_ratio - 1) <= RATIO_TOLERANCE),
                a.observed_ratio,
                _agrees_with_move(r, a.observed_ratio),
            )
        else:
            merged[a.ex_date] = a
    return sorted(merged.values(), key=lambda a: a.ex_date)


def assert_unadjusted(prices: pd.DataFrame, adjustments: list[AppliedAdjustment]) -> None:
    """Raise if the series shows no price jump at a material split, bonus or consolidation."""
    p = prices.sort_values("trade_date").set_index("trade_date")["close"]
    for adj in adjustments:
        if adj.price_ratio < 1.2 and adj.price_ratio > 1 / 1.2:
            continue  # too small to distinguish from a normal day's move
        before = p[p.index < adj.ex_date]
        after = p[p.index >= adj.ex_date]
        if before.empty or after.empty:
            continue
        observed = before.iloc[-1] / after.iloc[0]
        # Unadjusted data should jump by ~price_ratio; adjusted data moves ~1x.
        if abs(np.log(observed)) < abs(np.log(adj.price_ratio)) / 3:
            if not set(adj.action_type.split("+")) <= {"split", "bonus", "consolidation"}:
                # Rights and demergers are valued by method (TERP, Special Pre-Open price); the
                # market need not move by that factor (real case: GANGAFORGE rights 3:2 at 1.63,
                # ex 2026-07-02, TERP 1.26x, close moved 1.05x while MCAP shows the shares
                # issued). That is not evidence that the input was adjusted.
                log.warning("%s on %s: price moved %.3gx, method gives %.3gx", adj.action_type, adj.ex_date,
                            observed, adj.price_ratio)
                continue
            raise AlreadyAdjustedError(
                f"no price jump at {adj.action_type} on {adj.ex_date} (expected ~{adj.price_ratio:.3g}x, "
                f"saw {observed:.3g}x): input looks already adjusted"
            )


SOURCE_PRIORITY = {"nse_bc": 0, "nse_corporate_actions_export": 1, "nse_announcement": 2, "nse_mcap": 3}


EXPORT_SOURCE = "nse_corporate_actions_export"


def _first_session(sessions, d):
    """First trading date on or after ``d`` (``d`` itself without sessions or past the end)."""
    if not sessions:
        return d
    i = bisect.bisect_left(sessions, d)
    return sessions[i] if i < len(sessions) else d


def _export_dividends_first(actions: pd.DataFrame) -> pd.DataFrame:
    """On an ex-date where the NSE export supplies confirmed dividend rows, those rows replace
    every other source's dividends for that date.

    Export dividend rows are stored only where the export adds to or corrects the Bc file
    (``reconcile_export``): the Bc amount was unreadable, or the Bc file listed one dividend
    twice, once restated after a split or bonus (INDIAGLYCO 2025-09-23, KOTYARK 2026-08-14).
    Conflicts the export cannot settle are stored as needs_review and replace nothing."""
    if "parse_status" not in actions:
        return actions
    div = actions["action_type"] == "dividend"
    exp = div & (actions["source"] == EXPORT_SOURCE) & (actions["parse_status"] != "needs_review") \
        & actions["cash_amount"].notna()
    sym = actions["symbol"] if "symbol" in actions else pd.Series("", index=actions.index)
    keys = set(zip(sym[exp], actions.loc[exp, "ex_date"]))
    if not keys:
        return actions
    on_key = pd.Series([k in keys for k in zip(sym, actions["ex_date"])], index=actions.index)
    drop = div & ~exp & on_key & (actions["source"] != EXPORT_SOURCE)
    for _, r in actions[drop].iterrows():
        log.info("dividend %s on %s from %s replaced by the NSE export", r.get("purpose_raw"), r["ex_date"],
                 r["source"])
    return actions[~drop]


def dedupe_across_sources(actions: pd.DataFrame, sessions=None) -> pd.DataFrame:
    """Apply each event once when several sources record it.

    The same event can be held from several sources (Bc files, the NSE export, MCAP,
    announcements).

    * Share-count events (split, bonus, consolidation, rights, demerger): on one ex-date,
      one source supplies each action type. With ``sessions`` (the security's trading dates,
      sorted), ex-dates falling before the same first session count as one date: an official
      ex-date inside a trading suspension and a date inferred from the first session after it
      are one event (real: DOLPHIN split, 2024-01-25 and 2024-01-29). Its rows are kept and the other sources' rows
      dropped, whatever their values: a conflicting second version of a split must never be
      applied on top of the first. The source chosen has a usable value (ratio or issue
      price) and is confirmed (not needs_review) if any is, then the higher priority.
    * Dividends: rows with the same ex-date and amount from different sources are one
      payment. Identical rows within one source are kept: an interim and a special dividend
      of the same amount on one day are two payments.
    """
    if actions.empty or "source" not in actions:
        return actions
    actions = _export_dividends_first(actions)
    a = actions.copy()
    a["_k_ratio"] = a["price_ratio"].astype(float).round(6) if "price_ratio" in a else np.nan
    a["_k_cash"] = a["cash_amount"].astype(float).round(6) if "cash_amount" in a else np.nan
    a["_prio"] = a["source"].map(SOURCE_PRIORITY).fillna(9)
    a["_review"] = (a["parse_status"] == "needs_review") if "parse_status" in a else False
    rights = a["action_type"] == "rights"
    a["_novalue"] = np.where(rights, a["_k_cash"].isna(), a["_k_ratio"].isna())
    a = a.sort_values(["_novalue", "_review", "_prio"], kind="stable")
    keep = []
    seen: dict[tuple, str] = {}
    chosen: dict[tuple, str] = {}
    for idx, r in a.iterrows():
        if r["action_type"] in SHARE_COUNT_TYPES:
            k = (_first_session(sessions, r["ex_date"]), r["action_type"])
            src = chosen.setdefault(k, r["source"])
            if src != r["source"]:
                log.warning("%s on %s held from %s and %s: applied once, from %s", r["action_type"],
                            r["ex_date"], src, r["source"], src)
                continue
            keep.append(idx)
            continue
        k = tuple(None if pd.isna(r[c]) else r[c] for c in ["ex_date", "action_type", "_k_ratio", "_k_cash"])
        if k in seen and seen[k] != r["source"]:
            log.warning("duplicate %s on %s from %s and %s: applied once", r["action_type"], r["ex_date"],
                        seen[k], r["source"])
            continue
        seen.setdefault(k, r["source"])
        keep.append(idx)
    return actions.loc[sorted(keep)]


def adjust_prices(
    prices: pd.DataFrame,
    actions: pd.DataFrame,
    mode: str = "split",
    check_unadjusted: bool = True,
) -> pd.DataFrame:
    """Return ``prices`` (one security, raw) with adjusted columns added.

    Adds ``adj_factor`` and ``adj_open/high/low/close/prev_close`` and ``adj_volume``.
    Factors are backward-looking: the latest prices are unchanged, earlier ones are scaled.
    """
    if mode not in {"none", "split", "total"}:
        raise ValueError("mode must be 'none', 'split' or 'total'")
    p = prices.sort_values("trade_date").reset_index(drop=True).copy()
    factor = np.ones(len(p))
    vol_factor = np.ones(len(p))
    dates = p["trade_date"].to_numpy()

    if mode != "none" and not actions.empty:
        actions = dedupe_across_sources(actions, sessions=sorted(p["trade_date"]))
        adjustments = share_count_adjustments(p, actions)
        if check_unadjusted:
            assert_unadjusted(p, adjustments)
        for adj in adjustments:
            mask = dates < adj.ex_date
            factor[mask] /= adj.price_ratio
            vol_factor[mask] *= adj.price_ratio

        if mode == "total":
            divs = actions[(actions["action_type"] == "dividend") & actions["cash_amount"].notna()]
            if len(dates):
                divs = divs[divs["ex_date"] <= dates.max()]  # no session on/after: changes nothing
            if "parse_status" in divs:
                # A dividend is too small to confirm from prices, so one needing review (withdrawn
                # by NSE, or an ambiguous amount such as "RS 2,50") is never applied.
                review = divs["parse_status"] == "needs_review"
                for _, d in divs[review].iterrows():
                    log.warning("not applying dividend needing review: %s on %s", d.get("purpose_raw"), d["ex_date"])
                divs = divs[~review]
            last = dates.max() if len(dates) else None
            for _, d in divs.iterrows():
                before = p.index[dates < d["ex_date"]]
                if len(before) == 0:
                    continue
                if d["ex_date"] > last:
                    # No session on or after the ex-date: the dividend changes no price in
                    # this series (it used to scale every row, e.g. a dividend announced
                    # for a date after the latest file, or after a delisting).
                    continue
                # Dividend is quoted on the share count at the time: scale it into
                # the same units as the raw close before the ex-date.
                prev_close = p.loc[before[-1], "close"]
                f = 1 - float(d["cash_amount"]) / prev_close
                if 0 < f < 1:
                    factor[dates < d["ex_date"]] *= f
                else:
                    log.warning("ignoring implausible dividend %s on %s", d["cash_amount"], d["ex_date"])

    p["adj_factor"] = factor
    for col in ("open", "high", "low", "close", "prev_close"):
        if col in p:
            p[f"adj_{col}"] = p[col] * factor
    if "volume" in p:
        p["adj_volume"] = (p["volume"].astype("float64") * vol_factor)
    return p
