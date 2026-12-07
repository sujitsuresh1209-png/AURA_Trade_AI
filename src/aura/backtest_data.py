"""The one entry point for backtest data.

``load_backtest_data`` is how any backtest gets prices for an index universe. It:

1. runs the backtest gate (``aura.pipeline.check_universe``) for the whole range. That
   checks verified point-in-time membership, a price for every listed member on every
   session, no member crossing a listed price discontinuity, and no member's adjusted
   prices spanning an unverified or unresolved corporate action. If any check fails it
   raises, and no data is returned;
2. fetches each member's adjusted prices through the same restricted path as
   ``get_prices``, with no diagnostic override, from the range start to the member's last
   date of membership in the range, anchored at that date. A corporate action after it is
   never applied;
3. returns the index's daily levels (NSE's official index file, a *price* index) for every
   session of the range, and refuses the range if any session has none;
4. returns, for every session, which securities were members and which of them were
   tradable. A member is tradable on a session only if it has a price that day, so a
   demerged company that NSE Indices carries at a fixed price before it lists is never
   tradable.

Raw prices are refused (``adjust`` must be "split" or "total"): a backtest on unadjusted
prices would cross every split as a price crash. The function has no override parameters.
``tests/test_backtest_gate_architecture.py`` fails if package code reads prices another
way or passes a diagnostic override outside the listed diagnostic functions.

This module contains no strategy, cost or simulation logic (Phase 2).
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from pathlib import Path

import pandas as pd
import psycopg

from aura.db import repository as repo
from aura.pipeline import (
    DEFAULT_SIZE_EXCEPTIONS,
    _prices_for_security,
    check_universe,
    load_membership_object,
    member_spans,
)

BACKTEST_ADJUST_MODES = ("split", "total")


class IndexLevelCoverageError(ValueError):
    """A session of the range has no index level (or the index file has a date that is not
    a session)."""


@dataclass(frozen=True)
class BacktestData:
    index_name: str
    start: date
    end: date
    adjust: str
    # One row per (security, session) with a price, from ``start`` to the security's last
    # date of membership in the range: raw OHLCV plus adj_* columns and adj_factor.
    prices: pd.DataFrame
    # One row per (session, member): security_id, symbol, tradable.
    members: pd.DataFrame
    # The membership size periods the gate verified.
    periods: list
    # The index's daily open/high/low/close (price index, from NSE's ind_close_all files).
    index_levels: pd.DataFrame

    def tradable_on(self, d: date) -> set:
        m = self.members
        return set(m.loc[(m["trade_date"] == d) & m["tradable"], "security_id"])


def load_backtest_data(
    conn: psycopg.Connection, start: date, end: date, index_name: str = "NIFTY 50", adjust: str = "total",
    expected_size: int = 50, exceptions_path: Path = DEFAULT_SIZE_EXCEPTIONS,
) -> BacktestData:
    """Gate-checked, point-in-time prices and membership for a backtest over ``start..end``.

    Raises the gate's error (MembershipError, PriceCoverageError, PriceDiscontinuityError
    or UnverifiedAdjustmentError) if the range is not accepted; nothing is returned then.
    """
    from aura.sealed import guard_price_access

    guard_price_access(conn, start, end)  # sealed holdouts: refused without an approved protocol
    if adjust not in BACKTEST_ADJUST_MODES:
        raise ValueError(f"backtests need adjusted prices: adjust must be one of {BACKTEST_ADJUST_MODES}")
    periods = check_universe(conn, index_name, start, end, expected_size, exceptions_path, adjust)

    membership = load_membership_object(conn, index_name)
    master = repo.load_security_master(conn)
    sessions = [d for d in repo.load_calendar(conn) if start <= d <= end]
    frames = []
    priced: dict = {}
    for sid, last in sorted(member_spans(membership, start, end).items()):
        listings = master[master["security_id"] == sid]
        label = listings.sort_values("last_date")["symbol"].iloc[-1] if not listings.empty else str(sid)
        df = _prices_for_security(conn, master, sid, label, start, last, adjust,
                                  allow_discontinuities=False, discontinuities_path=None, allow_unverified=False)
        priced[sid] = set(df["trade_date"])
        if not df.empty:
            frames.append(df)
    prices = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()

    from aura.data.securities import SymbolResolver

    resolver = SymbolResolver(master)
    rows = []
    for d in sessions:
        for sid in sorted(membership.members_on(d)):
            rows.append({"trade_date": d, "security_id": sid, "symbol": resolver.symbol_on(sid, d),
                         "tradable": d in priced.get(sid, set())})
    members = pd.DataFrame(rows, columns=["trade_date", "security_id", "symbol", "tradable"])

    from aura.data.index_levels import FILE_NAMES

    idx = repo.load_index_levels(conn, FILE_NAMES.get(index_name, index_name), start, end)
    missing = sorted(set(sessions) - set(idx["trade_date"]))
    extra = sorted(set(idx["trade_date"]) - set(sessions))
    if missing or extra:
        raise IndexLevelCoverageError(
            f"{index_name} levels in {start}..{end}: {len(missing)} session(s) without a level "
            f"{[str(d) for d in missing[:10]]}, {len(extra)} date(s) that are not sessions {[str(d) for d in extra[:10]]}")
    idx = idx[["trade_date", "open", "high", "low", "close"]].reset_index(drop=True)
    return BacktestData(index_name, start, end, adjust, prices, members, periods, idx)
