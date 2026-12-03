"""Indian market time and trading-calendar helpers.

Design choice: the authoritative list of NSE trading days is *derived from data*: a day is
a trading day if and only if NSE published a bhavcopy for it. This handles unscheduled
closures and special sessions (for example Budget-day Saturdays or Muhurat sessions)
without hard-coding holiday lists that go stale.
"""

from __future__ import annotations

from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

IST = ZoneInfo("Asia/Kolkata")

MARKET_OPEN = time(9, 15)
MARKET_CLOSE = time(15, 30)
# Default point-in-time assumption: end-of-day bhavcopy data is treated as known only
# from this time on the trade date. Configurable (Settings.eod_available_time).
# Evidence (Phase 1 real-data verification, 2023-2026): same-day NSE archive timestamps
# have a median of ~16:35 IST but run as late as 23:34 IST on some days, so 18:00 was not
# safe. 23:59 is the conservative default. Backtests act at the next session at the earliest.
EOD_DATA_AVAILABLE_AT = time(23, 59)


def now_ist() -> datetime:
    return datetime.now(IST)


def to_ist(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        raise ValueError("naive datetime: attach a timezone before converting")
    return dt.astimezone(IST)


def eod_available_at(trade_date: date, at: time = EOD_DATA_AVAILABLE_AT) -> datetime:
    """Earliest moment the end-of-day data for ``trade_date`` may be used."""
    return datetime.combine(trade_date, at, tzinfo=IST)


def weekdays_between(start: date, end: date, include_weekends: bool = False) -> list[date]:
    """Candidate dates to try when downloading (inclusive range)."""
    if end < start:
        raise ValueError(f"end {end} is before start {start}")
    days = []
    d = start
    while d <= end:
        if include_weekends or d.weekday() < 5:
            days.append(d)
        d += timedelta(days=1)
    return days


class TradingCalendar:
    """Trading days, built from the dates for which exchange data exists."""

    def __init__(self, trading_days: list[date] | set[date]):
        self._days = sorted(set(trading_days))
        self._index = {d: i for i, d in enumerate(self._days)}

    def __len__(self) -> int:
        return len(self._days)

    def __contains__(self, d: date) -> bool:
        return d in self._index

    @property
    def days(self) -> list[date]:
        return list(self._days)

    @property
    def first(self) -> date:
        return self._days[0]

    @property
    def last(self) -> date:
        return self._days[-1]

    def is_trading_day(self, d: date) -> bool:
        return d in self._index

    def _require_covered(self, d: date) -> None:
        if not self._days or d < self._days[0] or d > self._days[-1]:
            raise ValueError(f"{d} is outside the calendar's coverage")

    def previous(self, d: date) -> date | None:
        """Last trading day strictly before ``d``."""
        import bisect

        i = bisect.bisect_left(self._days, d)
        return self._days[i - 1] if i > 0 else None

    def next(self, d: date) -> date | None:
        """First trading day strictly after ``d``."""
        import bisect

        i = bisect.bisect_right(self._days, d)
        return self._days[i] if i < len(self._days) else None

    def between(self, start: date, end: date) -> list[date]:
        import bisect

        lo = bisect.bisect_left(self._days, start)
        hi = bisect.bisect_right(self._days, end)
        return self._days[lo:hi]

    def offset(self, d: date, n: int) -> date:
        """Trading day ``n`` sessions after (n>0) or before (n<0) trading day ``d``."""
        if d not in self._index:
            raise ValueError(f"{d} is not a trading day")
        j = self._index[d] + n
        if not 0 <= j < len(self._days):
            raise ValueError(f"offset {n} from {d} leaves the calendar's coverage")
        return self._days[j]
