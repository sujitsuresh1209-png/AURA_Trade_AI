"""Point-in-time index membership (e.g. which stocks were in NIFTY 50 on a given date).

Inputs, both taken from official NSE / NSE Indices publications:

1. A **constituent snapshot**: the index members on an ``as_of`` date
   (e.g. ``ind_nifty50list.csv`` downloaded from niftyindices.com).
2. **Change events**: each inclusion/exclusion with its effective date, from NSE Indices
   press releases. ``effective_date`` is the first session with the new composition.

We walk backwards from the snapshot, undoing each change, which yields membership
intervals ``[start_date, end_date)``. Membership is only known back to
``coverage_start`` (the date from which your change list is complete) and up to the
snapshot's ``as_of`` date. Queries outside that window are refused instead of silently
returning a different date's members (survivorship bias).
"""

from __future__ import annotations

import io
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import pandas as pd

Resolver = Callable[[str, date], object]


class MembershipError(ValueError):
    pass


@dataclass(frozen=True)
class ChangeEvent:
    index_name: str
    effective_date: date
    symbol: str
    change: str  # "ADD" | "REMOVE"
    source: str = ""


@dataclass(frozen=True)
class Interval:
    index_name: str
    key: object  # security_id when a resolver is used, else the symbol
    symbol: str  # symbol as written in the source nearest this interval
    start_date: date  # inclusive (coverage_start if membership predates coverage)
    end_date: date | None  # exclusive; None = still a member at as_of


def read_change_events(source: Path | str) -> list[ChangeEvent]:
    """CSV columns: index_name, effective_date (YYYY-MM-DD), symbol, change (ADD/REMOVE), source."""
    text = source.read_text(encoding="utf-8-sig") if isinstance(source, Path) else source
    df = pd.read_csv(io.StringIO(text), dtype=str, keep_default_na=False, comment="#")
    df.columns = [c.strip().lower() for c in df.columns]
    events = []
    for r in df.itertuples():
        change = r.change.strip().upper()
        if change not in {"ADD", "REMOVE"}:
            raise MembershipError(f"bad change {r.change!r} on line {r.Index + 2}")
        events.append(
            ChangeEvent(
                index_name=r.index_name.strip(),
                effective_date=date.fromisoformat(r.effective_date.strip()),
                symbol=r.symbol.strip().upper(),
                change=change,
                source=getattr(r, "source", "") or "",
            )
        )
    return events


def read_constituent_snapshot(source: Path | str) -> list[str]:
    """Read symbols from an NSE Indices constituent list (has a 'Symbol' column)."""
    text = source.read_text(encoding="utf-8-sig") if isinstance(source, Path) else source
    df = pd.read_csv(io.StringIO(text), dtype=str, keep_default_na=False)
    cols = {c.strip().lower(): c for c in df.columns}
    if "symbol" not in cols:
        raise MembershipError(f"no Symbol column in constituent list: {list(df.columns)}")
    return sorted({s.strip().upper() for s in df[cols["symbol"]] if s.strip()})


def reconstruct(
    index_name: str,
    snapshot_symbols: Iterable[str],
    as_of: date,
    events: Iterable[ChangeEvent],
    coverage_start: date,
    resolver: Resolver | None = None,
    expected_size: int | None = None,
) -> tuple[list[Interval], list[str]]:
    """Rebuild membership intervals. Returns (intervals, warnings).

    Raises ``MembershipError`` on contradictions (adding a stock that is already a member,
    removing one that is not), which mean the change list is wrong or incomplete.
    """
    resolve = resolver or (lambda s, d: s)
    evs = sorted(
        (e for e in events if e.index_name == index_name), key=lambda e: e.effective_date, reverse=True
    )
    if any(e.effective_date > as_of for e in evs):
        raise MembershipError("change events after the snapshot date; use a later snapshot")
    if any(e.effective_date < coverage_start for e in evs):
        raise MembershipError("change events before coverage_start; move coverage_start earlier")

    warnings: list[str] = []
    members: dict[object, str] = {}
    for s in snapshot_symbols:
        k = resolve(s, as_of)
        if k is None:
            raise MembershipError(f"cannot resolve snapshot symbol {s} on {as_of}")
        members[k] = s
    if expected_size and len(members) != expected_size:
        warnings.append(f"{as_of}: snapshot has {len(members)} members, expected {expected_size}")

    # end_date for keys currently open (walking backwards, "open" = member after the cursor)
    open_end: dict[object, date | None] = {k: None for k in members}
    intervals: list[Interval] = []

    by_date: dict[date, list[ChangeEvent]] = {}
    for e in evs:
        by_date.setdefault(e.effective_date, []).append(e)

    for d in sorted(by_date, reverse=True):
        for e in by_date[d]:
            k = resolve(e.symbol, d)
            if k is None:
                raise MembershipError(f"cannot resolve {e.symbol} on {d}")
            if e.change == "ADD":
                # Before d it was not a member: close its interval at d.
                if k not in members:
                    raise MembershipError(f"{d}: ADD {e.symbol} but it is not a member after that date")
                intervals.append(Interval(index_name, k, members.pop(k), d, open_end.pop(k)))
            else:
                if k in members:
                    raise MembershipError(f"{d}: REMOVE {e.symbol} but it is still a member after that date")
                members[k] = e.symbol
                open_end[k] = d
        if expected_size and len(members) != expected_size:
            warnings.append(f"before {d}: {len(members)} members, expected {expected_size}")

    for k, sym in members.items():
        intervals.append(Interval(index_name, k, sym, coverage_start, open_end[k]))
    intervals.sort(key=lambda i: (i.start_date, str(i.symbol)))
    return intervals, warnings


class Membership:
    """Query reconstructed intervals."""

    def __init__(self, intervals: list[Interval], coverage_start: date, as_of: date):
        self.intervals = intervals
        self.coverage_start = coverage_start
        self.as_of = as_of

    def _check(self, on: date) -> None:
        if on < self.coverage_start:
            raise MembershipError(
                f"membership unknown before {self.coverage_start} (asked for {on}); "
                "extend the change-event list to cover earlier dates"
            )
        if on > self.as_of:
            raise MembershipError(
                f"membership unknown after {self.as_of}, the date of the latest constituent snapshot "
                f"(asked for {on}); load a newer snapshot and any changes since"
            )

    def members_on(self, on: date) -> set:
        self._check(on)
        return {
            i.key
            for i in self.intervals
            if i.start_date <= on and (i.end_date is None or on < i.end_date)
        }

    def was_member(self, key: object, on: date) -> bool:
        return key in self.members_on(on)
