"""Security master: a stable ID for each company across symbol and ISIN changes.

Neither identifier is stable on its own in Indian markets:

* the **symbol** changes on renames (e.g. a company rebranding), and
* the **ISIN** usually changes on a face-value split.

We build listing spans of (symbol, ISIN) from the bhavcopy itself and link spans that
share an ISIN, or that share a symbol with no long gap between them (a long gap suggests
the symbol was reused by a different company). Linked spans get one ``security_id``.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

import pandas as pd

SYMBOL_REUSE_GAP = timedelta(days=90)


class _UnionFind:
    def __init__(self, n: int):
        self.parent = list(range(n))

    def find(self, x: int) -> int:
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a: int, b: int) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[max(ra, rb)] = min(ra, rb)


@dataclass(frozen=True)
class Listing:
    security_id: int
    symbol: str
    isin: str
    first_date: date
    last_date: date


def listing_spans(prices: pd.DataFrame) -> pd.DataFrame:
    """Collapse daily rows to (symbol, isin, first_date, last_date) spans."""
    g = prices.groupby(["symbol", "isin"], as_index=False)["trade_date"].agg(["min", "max"])
    g = g.rename(columns={"min": "first_date", "max": "last_date"})
    return g.sort_values(["first_date", "symbol"]).reset_index(drop=True)


def build_security_master(prices: pd.DataFrame, reuse_gap: timedelta = SYMBOL_REUSE_GAP) -> pd.DataFrame:
    """Assign ``security_id`` to every (symbol, isin) span. Returns one row per span."""
    return build_security_master_from_spans(listing_spans(prices), reuse_gap)


def build_security_master_from_spans(spans: pd.DataFrame, reuse_gap: timedelta = SYMBOL_REUSE_GAP) -> pd.DataFrame:
    """Same as ``build_security_master`` for precomputed (symbol, isin, first_date, last_date) spans."""
    spans = spans.sort_values(["first_date", "symbol"]).reset_index(drop=True)
    if spans.empty:
        return spans.assign(security_id=pd.Series(dtype="int64"))
    uf = _UnionFind(len(spans))

    for _, idx in spans.groupby("isin").groups.items():
        idx = list(idx)
        for j in idx[1:]:
            uf.union(idx[0], j)

    for _, grp in spans.groupby("symbol"):
        grp = grp.sort_values("first_date")
        rows = list(grp.itertuples())
        for prev, cur in zip(rows, rows[1:]):
            if cur.first_date - prev.last_date <= reuse_gap:
                uf.union(prev.Index, cur.Index)

    roots = [uf.find(i) for i in range(len(spans))]
    # Number securities by first appearance so IDs are deterministic for the same input.
    order: dict[int, int] = {}
    for i in spans.sort_values(["first_date", "symbol", "isin"]).index:
        order.setdefault(roots[i], len(order) + 1)
    spans["security_id"] = [order[r] for r in roots]
    return spans[["security_id", "symbol", "isin", "first_date", "last_date"]]


class SymbolResolver:
    """Map a symbol as it was written on some date to a ``security_id``."""

    def __init__(self, master: pd.DataFrame):
        self._by_symbol = {s: g.sort_values("first_date") for s, g in master.groupby("symbol")}
        self._master = master

    def resolve(self, symbol: str, on: date) -> int | None:
        spans = self._by_symbol.get(symbol)
        if spans is None:
            return None
        live = spans[(spans["first_date"] <= on) & (spans["last_date"] >= on)]
        if not live.empty:
            return int(live.iloc[0]["security_id"])
        # Symbol not trading that exact day (suspension, holiday): choose the nearest span.
        dist = spans.apply(
            lambda r: min(abs((r["first_date"] - on).days), abs((r["last_date"] - on).days)), axis=1
        )
        return int(spans.loc[dist.idxmin(), "security_id"])

    def symbol_on(self, security_id: int, on: date) -> str | None:
        spans = self._master[self._master["security_id"] == security_id].sort_values("first_date")
        if spans.empty:
            return None
        live = spans[(spans["first_date"] <= on) & (spans["last_date"] >= on)]
        if not live.empty:
            return str(live.iloc[0]["symbol"])
        before = spans[spans["first_date"] <= on]
        return str((before if not before.empty else spans).iloc[-1 if not before.empty else 0]["symbol"])
