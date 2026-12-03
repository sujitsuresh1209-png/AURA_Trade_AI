"""Tell genuine non-trading days apart from missing data, using the exchange's own prices.

A missing bhavcopy file (HTTP 404) is ambiguous: the exchange was closed, or the file is
missing/unavailable. NSE's PREVCLOSE resolves it. On session ``d1``, prev_close is the
close of the session before it. Compare it with our close on the last session we
*have* (``d0``):

* most stocks match   -> no session happened between d0 and d1 (holiday verified)
* most do not match   -> a session happened that we do not have (data missing)

This also catches sessions we never tried to download (e.g. a special Saturday session).
Corporate-action days change prev_close for a few stocks only, so we look at the share of
matching stocks, not at every stock.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

import pandas as pd

PRICE_TOLERANCE = 0.001  # 0.1 % relative difference still counts as a match
MATCH_THRESHOLD = 0.90  # share of stocks that must match for "no session in between"
MIN_COMPARED = 20  # below this, too few stocks to judge


@dataclass(frozen=True)
class Continuity:
    prev_date: date
    trade_date: date
    compared: int
    matched: int

    @property
    def match_rate(self) -> float:
        return self.matched / self.compared if self.compared else 0.0

    @property
    def judgeable(self) -> bool:
        return self.compared >= MIN_COMPARED

    @property
    def continuous(self) -> bool:
        return self.judgeable and self.match_rate >= MATCH_THRESHOLD


def compute_continuity(prices: pd.DataFrame, tolerance: float = PRICE_TOLERANCE) -> list[Continuity]:
    """Continuity between each pair of consecutive dates present in ``prices`` (EQ series)."""
    eq = prices[prices["series"] == "EQ"][["trade_date", "symbol", "close", "prev_close"]]
    dates = sorted(eq["trade_date"].unique())
    by_date = {d: g.set_index("symbol") for d, g in eq.groupby("trade_date")}
    out = []
    for d0, d1 in zip(dates, dates[1:]):
        m = by_date[d1][["prev_close"]].join(by_date[d0][["close"]], how="inner").dropna()
        m = m[m["close"] > 0]
        matched = int(((m["prev_close"] / m["close"] - 1).abs() <= tolerance).sum())
        out.append(Continuity(d0, d1, len(m), matched))
    return out


def classify_days(attempts: dict[date, str], continuity: list[Continuity]) -> dict[date, str]:
    """Classify each attempted date from its download status and price continuity.

    ``attempts`` maps date -> "ok" | "not_found". Returns date -> classification.
    """
    loaded = sorted(d for d, s in attempts.items() if s == "ok")
    by_next = {c.trade_date: c for c in continuity}
    out: dict[date, str] = {}
    import bisect

    for d, status in attempts.items():
        if status == "ok":
            out[d] = "trading"
            continue
        i = bisect.bisect_left(loaded, d)
        if i == 0 or i == len(loaded):
            out[d] = "unverified"  # nothing on one side to compare against
            continue
        c = by_next.get(loaded[i])
        if c is None or c.prev_date != loaded[i - 1] or not c.judgeable:
            out[d] = "unverified"
        elif c.continuous:
            out[d] = "holiday_verified"
        else:
            out[d] = "missing_suspected"
    return out
