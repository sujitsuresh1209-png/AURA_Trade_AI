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

The *exchange-implied ratio* on an ex-date is close(t-1) / prev_close(t). NSE adjusts
PREVCLOSE for share-count events, so this ratio reveals them independently of our
corporate-actions table. It is used to cross-check parsed ratios and as the fallback for
rights issues and demergers.
"""

from __future__ import annotations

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
    method: str  # "parsed" | "exchange_implied" | "rights_terp"
    implied_ratio: float | None
    agrees_with_exchange: bool | None


def implied_ratios(prices: pd.DataFrame) -> pd.Series:
    """close(t-1)/prev_close(t), indexed by trade_date. ``prices`` is one security, sorted."""
    p = prices.sort_values("trade_date")
    ratio = p["close"].shift(1) / p["prev_close"]
    return pd.Series(ratio.to_numpy(), index=p["trade_date"].to_numpy())


def _ratio_for_action(action: pd.Series, implied: float | None, prev_close: float | None) -> tuple[float | None, str]:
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
    return None, "unresolved"


def share_count_adjustments(prices: pd.DataFrame, actions: pd.DataFrame) -> list[AppliedAdjustment]:
    """Resolve a price ratio for each share-count action of one security."""
    if actions.empty:
        return []
    p = prices.sort_values("trade_date").reset_index(drop=True)
    implied = implied_ratios(p)
    by_date = p.set_index("trade_date")
    out: list[AppliedAdjustment] = []
    for _, act in actions[actions["action_type"].isin(SHARE_COUNT_TYPES)].iterrows():
        ex = act["ex_date"]
        if ex not in by_date.index:
            # Ex-date not a trading day in our data: use the next available session.
            later = p.loc[p["trade_date"] >= ex, "trade_date"]
            if later.empty:
                continue
            ex = later.iloc[0]
        imp = implied.get(ex)
        imp = None if imp is None or pd.isna(imp) else float(imp)
        prev_rows = p.loc[p["trade_date"] < ex, "close"]
        prev_close = float(prev_rows.iloc[-1]) if not prev_rows.empty else None
        ratio, method = _ratio_for_action(act, imp, prev_close)
        if ratio is None:
            log.warning("unresolved %s for %s on %s", act["action_type"], act.get("symbol"), ex)
            continue
        agrees = None if imp is None else abs(ratio / imp - 1) <= RATIO_TOLERANCE
        out.append(AppliedAdjustment(ex, act["action_type"], ratio, method, imp, agrees))
    # One adjustment per ex-date: if a split and bonus share a date, multiply them.
    merged: dict = {}
    for a in out:
        if a.ex_date in merged:
            prev = merged[a.ex_date]
            merged[a.ex_date] = AppliedAdjustment(
                a.ex_date,
                f"{prev.action_type}+{a.action_type}",
                prev.price_ratio * a.price_ratio,
                f"{prev.method}+{a.method}",
                a.implied_ratio,
                None if a.implied_ratio is None
                else abs(prev.price_ratio * a.price_ratio / a.implied_ratio - 1) <= RATIO_TOLERANCE,
            )
        else:
            merged[a.ex_date] = a
    return sorted(merged.values(), key=lambda a: a.ex_date)


def assert_unadjusted(prices: pd.DataFrame, adjustments: list[AppliedAdjustment]) -> None:
    """Raise if the series shows no price jump at a material share-count event."""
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
            raise AlreadyAdjustedError(
                f"no price jump at {adj.action_type} on {adj.ex_date} (expected ~{adj.price_ratio:.3g}x, "
                f"saw {observed:.3g}x): input looks already adjusted"
            )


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
        adjustments = share_count_adjustments(p, actions)
        if check_unadjusted:
            assert_unadjusted(p, adjustments)
        for adj in adjustments:
            mask = dates < adj.ex_date
            factor[mask] /= adj.price_ratio
            vol_factor[mask] *= adj.price_ratio

        if mode == "total":
            divs = actions[(actions["action_type"] == "dividend") & actions["cash_amount"].notna()]
            for _, d in divs.iterrows():
                before = p.index[dates < d["ex_date"]]
                if len(before) == 0:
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
