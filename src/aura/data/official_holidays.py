"""Check the trading calendar built from bhavcopies against NSE's official holiday list.

NSE's holiday master (``/api/holiday-master?type=trading&year=YYYY``, segment ``CM``) lists
the capital-market trading holidays of a year. The calendar itself is never taken from it:
sessions are the dates with a bhavcopy. This module only compares the two and explains
every difference:

* ``official_holiday`` - a weekday NSE lists as a holiday, with no bhavcopy (agrees);
* ``holiday_but_traded`` - a listed holiday that has a bhavcopy. Expected only for Diwali
  Laxmi Pujan, which NSE lists (marked ``*``) while holding a one-hour Muhurat session;
* ``weekday_without_session`` - a weekday with no bhavcopy that NSE does not list: missing
  data or an unscheduled closure, to be investigated;
* ``weekend_session`` - a Saturday/Sunday with a bhavcopy (special or Muhurat session);
* ``weekend_holiday`` - a listed holiday on a weekend (no effect).
"""
from __future__ import annotations

import json
from datetime import date, datetime, timedelta
from pathlib import Path

import pandas as pd


def read_holiday_master(path: Path) -> pd.DataFrame:
    """CM-segment holidays: columns date, description, muhurat (description marked '*')."""
    rows = json.loads(Path(path).read_bytes()).get("CM", [])
    out = []
    for r in rows:
        desc = str(r.get("description", "")).strip()
        day = datetime.strptime(r["tradingDate"].strip(), "%d-%b-%Y").date()  # noqa: DTZ007 - a date
        out.append({"date": day,
                    "description": desc.rstrip("*").strip(), "muhurat": desc.endswith("*")})
    return pd.DataFrame(out, columns=["date", "description", "muhurat"])


def compare_calendar(sessions: list[date], holidays: pd.DataFrame, start: date, end: date) -> pd.DataFrame:
    """One row per date in ``start..end`` that is a holiday, a weekend session or a weekday
    without a session, classified as in the module docstring."""
    ses = set(sessions)
    hol = {r.date: r for r in holidays.itertuples()}
    rows = []
    d = start
    while d <= end:
        weekend = d.weekday() >= 5
        h = hol.get(d)
        if h is not None:
            if weekend:
                kind = "weekend_session" if d in ses else "weekend_holiday"
            else:
                kind = "holiday_but_traded" if d in ses else "official_holiday"
            rows.append({"date": d, "kind": kind, "description": h.description, "muhurat": bool(h.muhurat)})
        elif weekend and d in ses:
            rows.append({"date": d, "kind": "weekend_session", "description": "", "muhurat": False})
        elif not weekend and d not in ses:
            rows.append({"date": d, "kind": "weekday_without_session", "description": "", "muhurat": False})
        d += timedelta(days=1)
    return pd.DataFrame(rows, columns=["date", "kind", "description", "muhurat"])


def unexplained(comparison: pd.DataFrame) -> pd.DataFrame:
    """Differences that the official list does not explain: weekdays without a session,
    and listed holidays with a session other than a Muhurat day."""
    c = comparison
    return c[(c["kind"] == "weekday_without_session") | ((c["kind"] == "holiday_but_traded") & ~c["muhurat"])]
