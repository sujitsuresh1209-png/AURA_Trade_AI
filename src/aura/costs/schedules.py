"""Dated rate schedules for Indian cash-equity transaction costs.

Every rate has an effective-from and (optional) effective-to date, a verification status and
its source, in ``reference/costs/statutory_rates.csv`` and ``reference/costs/broker_profiles.csv``.
A lookup returns exactly one row or raises ``RateNotFoundError``: no rate is ever assumed for
a date the table does not cover.

Verification statuses:
  verified    read in the primary document (exchange circular, regulator's gazette text)
  secondary   agreed by several secondary sources; the primary text was not read
  unverified  broker-specific figure that could not be checked against the broker's own page
  assumption  an experimental figure, not a published schedule (sensitivity analysis only)
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from pathlib import Path

import pandas as pd

REFERENCE = Path(__file__).resolve().parents[3] / "reference" / "costs"
STATUTORY_RATES = REFERENCE / "statutory_rates.csv"
BROKER_PROFILES = REFERENCE / "broker_profiles.csv"

COMPONENTS = ("stt", "exchange_txn", "ipft", "sebi_fee", "stamp_duty", "gst")
PRODUCTS = ("delivery", "intraday")
SIDES = ("buy", "sell")
STATUSES = ("verified", "secondary", "unverified", "assumption")


class RateNotFoundError(LookupError):
    """No rate (or more than one) applies to the requested component and date."""


@dataclass(frozen=True)
class Rate:
    component: str
    rate: float
    effective_from: date
    effective_to: date | None
    verification: str
    source: str


@dataclass(frozen=True)
class BrokerProfile:
    profile: str
    brokerage_rate: float
    brokerage_cap: float | None
    brokerage_min: float
    dp_per_scrip_sell: float
    dp_waiver_below: float | None      # no DP charge when the day's sale value of the scrip is below this
    effective_from: date
    effective_to: date | None
    verification: str
    source: str


def _dates(df: pd.DataFrame, path: Path) -> pd.DataFrame:
    df = df.copy()
    df["effective_from"] = pd.to_datetime(df["effective_from"]).dt.date
    df["effective_to"] = [None if not v else date.fromisoformat(v) for v in df["effective_to"]]
    bad = df[[t is not None and t < f for f, t in zip(df["effective_from"], df["effective_to"])]]
    if not bad.empty:
        raise ValueError(f"{path}: effective_to before effective_from in {bad.index.tolist()}")
    if not df["verification"].isin(STATUSES).all():
        raise ValueError(f"{path}: unknown verification status")
    if (df["source"].str.strip() == "").any():
        raise ValueError(f"{path}: every rate needs a source")
    return df


def _active(df: pd.DataFrame, d: date) -> pd.Series:
    ends = pd.Series([t is None or d <= t for t in df["effective_to"]], index=df.index)
    return (df["effective_from"] <= d) & ends


def _check_overlaps(df: pd.DataFrame, keys: list, path: Path) -> None:
    """Two rows for the same key may not cover the same date (duplicates included)."""
    for key, g in df.groupby(keys):
        g = g.sort_values("effective_from")
        ends, starts = list(g["effective_to"]), list(g["effective_from"])
        for i in range(1, len(g)):
            if ends[i - 1] is None or ends[i - 1] >= starts[i]:
                raise ValueError(f"{path}: overlapping periods for {list(key) if isinstance(key, tuple) else key}")


class RateSchedule:
    """Statutory and exchange rates by date. Loaded from CSV; validated for overlaps."""

    def __init__(self, path: Path | None = None):
        self.path = path or STATUTORY_RATES
        df = pd.read_csv(self.path, dtype=str, keep_default_na=False)
        df = _dates(df, self.path)
        df["rate"] = df["rate"].astype(float)
        if not df["component"].isin(COMPONENTS).all():
            raise ValueError(f"{self.path}: unknown component")
        if (df["rate"] < 0).any():
            raise ValueError(f"{self.path}: negative rate")
        self.rows = df
        _check_overlaps(df, ["component", "product", "side"], self.path)

    def rate(self, component: str, d: date, product: str = "delivery", side: str = "buy") -> Rate | None:
        """The one rate in force on ``d``. Returns None if the component does not apply to
        this product and side at all (e.g. stamp duty on a sell). Raises RateNotFoundError
        if it applies but no row (or more than one) covers ``d``."""
        df = self.rows
        rows = df[(df["component"] == component) & df["product"].isin([product, "any"])
                  & df["side"].isin([side, "both"])]
        if rows.empty:
            return None
        hit = rows[_active(rows, d)]
        if len(hit) != 1:
            raise RateNotFoundError(f"{len(hit)} {component} rates for {product}/{side} on {d} in {self.path}")
        r = hit.iloc[0]
        return Rate(component, float(r["rate"]), r["effective_from"], r["effective_to"], r["verification"],
                    r["source"])


class BrokerSchedule:
    def __init__(self, path: Path | None = None):
        self.path = path or BROKER_PROFILES
        df = pd.read_csv(self.path, dtype=str, keep_default_na=False)
        df = _dates(df, self.path)
        for c in ("brokerage_rate", "brokerage_min", "dp_per_scrip_sell"):
            df[c] = df[c].astype(float)
        df["brokerage_cap"] = [float(v) if v else None for v in df["brokerage_cap"]]
        df["dp_waiver_below"] = [float(v) if v else None for v in df["dp_waiver_below"]]
        if (df[["brokerage_rate", "brokerage_min", "dp_per_scrip_sell"]] < 0).any().any():
            raise ValueError(f"{self.path}: negative broker charge")
        self.rows = df
        _check_overlaps(df, ["profile", "product"], self.path)

    @property
    def profiles(self) -> list[str]:
        return sorted(set(self.rows["profile"]))

    def profile(self, name: str, d: date, product: str = "delivery") -> BrokerProfile:
        df = self.rows
        rows = df[(df["profile"] == name) & (df["product"] == product)]
        hit = rows[_active(rows, d)] if not rows.empty else rows
        if len(hit) != 1:
            raise RateNotFoundError(f"{len(hit)} rows for broker profile {name!r} ({product}) on {d}")
        r = hit.iloc[0]
        def opt(v):  # an empty CSV cell arrives as NaN through pandas: it means "none"
            return None if v is None or pd.isna(v) else float(v)

        return BrokerProfile(name, r["brokerage_rate"], opt(r["brokerage_cap"]), r["brokerage_min"],
                             r["dp_per_scrip_sell"], opt(r["dp_waiver_below"]), r["effective_from"], r["effective_to"],
                             r["verification"], r["source"])
