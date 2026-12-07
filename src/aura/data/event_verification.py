"""Verification status of every share-count event, and the rule that keeps unverified ones
out of backtests.

The adjustment engine (``aura.data.adjust.share_count_decisions``) decides what it applies.
This module says whether that decision is backed by independent evidence:

* splits, bonuses and consolidations: the ratio is read from NSE's purpose text and checked
  against the price move and NSE's share capital (Phase 1 verification, section 6);
* rights: applied by NSE's TERP method. A right counts as verified only if the price move
  confirms the factor, or if the company's own announcement gives exactly the ratio and
  issue price used (``reference/rights_announcements.csv``) and the shares were fully paid
  on application. Partly paid rights are never verified this way: TERP with the full
  issue price ignores the deferred calls;
* demergers: valued from the Special Pre-Open price. One counts as verified only if the
  spun-off company's discovered listing price agrees with that value
  (``reference/demerger_entitlements.csv`` gives the entitlement ratio);
* an event that changes no price in the data (no session before or after it) has no
  effect and restricts nothing.

The rule: a price range may not span an event that is not verified (``get_prices`` raises
``UnverifiedAdjustmentError``), and the backtest gate (``check_universe``) refuses a range in
which an index member's data would span one. A dividend that needs review is not applied,
so in total-return mode it restricts too. Diagnostics can opt out explicitly.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from fractions import Fraction
from pathlib import Path

import pandas as pd

from aura.config import reference_path
from aura.data.adjust import EventDecision

REFERENCE = Path(__file__).resolve().parents[3] / "reference"
RIGHTS_ANNOUNCEMENTS = REFERENCE / "rights_announcements.csv"
DEMERGER_ENTITLEMENTS = REFERENCE / "demerger_entitlements.csv"

# An announcement made this many days before the ex-date, at most, can describe the issue.
ANNOUNCEMENT_WINDOW_DAYS = 120
# The spun-off company's discovered listing price (open of its first session) times the
# entitlement must be within this fraction of the value implied by the Special Pre-Open
# price (parent's previous close minus the discovered price). On the real NIFTY 50 cases
# the differences are 0.06% (RELIANCE/JIOFIN) and 26-31% (ITC, TATAMOTORS, HINDUNILVR), so
# no outcome depends on the exact value.
DEMERGER_LISTING_TOLERANCE = 0.10

VERIFIED = {
    "verified_parsed",            # split/bonus/consolidation from NSE's purpose text
    "verified_by_exchange",       # split/bonus ratio from NSE's own adjusted previous close
    "verified_by_prices",         # rights: the price move confirms the TERP factor
    "verified_by_announcement",   # rights: company announcement gives the same terms, fully paid
    "verified_by_listing_price",  # demerger: spun-off listing price confirms the value
    "no_value_not_adjusted",      # rights at or above the market price: nothing to adjust
    "no_effect",                  # no price in the data on one side of the event
    "superseded_by_later_listing",  # listing replaced by a later one that is applied
}


class UnverifiedAdjustmentError(ValueError):
    """A price range spans a corporate action whose adjustment is not verified."""


@dataclass(frozen=True)
class RightsAnnouncement:
    symbol: str
    announced_on: date
    source_file: str
    ratio: Fraction
    issue_price: float
    partly_paid: bool


@dataclass(frozen=True)
class DemergerEntitlement:
    symbol: str
    ex_date: date
    spun_off_symbol: str
    entitlement: Fraction  # spun-off shares per parent share
    evidence: str


def read_rights_announcements(path: Path | None = None) -> dict[str, list[RightsAnnouncement]]:
    path = path or reference_path("rights_announcements.csv", RIGHTS_ANNOUNCEMENTS)
    if not path.is_file():
        return {}
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    out: dict[str, list[RightsAnnouncement]] = {}
    for i, r in enumerate(df.itertuples(index=False), start=2):
        if int(r.ratio_num) <= 0 or int(r.ratio_den) <= 0 or float(r.issue_price) <= 0:
            raise ValueError(f"{path} line {i}: ratio and issue price must be positive")
        a = RightsAnnouncement(r.symbol, date.fromisoformat(r.announced_on), r.source_file,
                               Fraction(int(r.ratio_num), int(r.ratio_den)), float(r.issue_price),
                               r.partly_paid == "yes")
        out.setdefault(a.symbol, []).append(a)
    return out


def read_demerger_entitlements(path: Path | None = None) -> dict[tuple[str, date], DemergerEntitlement]:
    path = path or reference_path("demerger_entitlements.csv", DEMERGER_ENTITLEMENTS)
    if not path.is_file():
        return {}
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    out = {}
    for i, r in enumerate(df.itertuples(index=False), start=2):
        if not r.evidence.strip():
            raise ValueError(f"{path} line {i}: evidence is required")
        e = DemergerEntitlement(r.symbol, date.fromisoformat(r.ex_date), r.spun_off_symbol,
                                Fraction(int(r.entitlement_num), int(r.entitlement_den)), r.evidence)
        out[(e.symbol, e.ex_date)] = e
    return out


def _matching_announcement(action: pd.Series, announcements) -> RightsAnnouncement | None:
    a, b, issue = action.get("ratio_num"), action.get("ratio_den"), action.get("cash_amount")
    if any(v is None or pd.isna(v) for v in (a, b, issue)) or not b:
        return None
    if float(a) != int(a) or float(b) != int(b) or int(a) <= 0 or int(b) <= 0:
        return None
    ratio = Fraction(int(a), int(b))
    ex = action["ex_date"]
    for ann in announcements.get(action.get("symbol"), []):
        if 0 <= (ex - ann.announced_on).days <= ANNOUNCEMENT_WINDOW_DAYS \
                and ann.ratio == ratio and abs(ann.issue_price - float(issue)) < 0.005:
            return ann
    return None


def classify(decision: EventDecision, action: pd.Series, announcements=None, entitlements=None,
             listing_open=None) -> tuple[str, str]:
    """Return (status, detail) for one engine decision. ``listing_open(symbol)`` gives the
    open of a spun-off company's first session, or None."""
    t = decision.action_type
    if decision.session is None or (decision.prev_close is None and t != "dividend"):
        return "no_effect", "no price on one side of the event in the data"
    if action.get("superseded") is True:
        return "superseded_by_later_listing", "replaced by a later confirmed listing for the same session"
    if t == "dividend":
        if action.get("parse_status") == "needs_review":
            return "unresolved_dividend", "dividend needing review: not applied in total-return mode"
        return "verified_parsed", ""
    if not decision.applied:
        issue = action.get("cash_amount")
        if t == "rights" and issue is not None and not pd.isna(issue) and decision.prev_close \
                and float(issue) >= decision.prev_close:
            return "no_value_not_adjusted", (f"issue price {float(issue):g} >= previous close "
                                             f"{decision.prev_close:g}")
        fv = action.get("face_value")
        if t == "rights" and (issue is None or pd.isna(issue)) and fv is not None and not pd.isna(fv) \
                and decision.prev_close and float(fv) >= decision.prev_close:
            # Shares cannot be issued below face value (Companies Act 2013, s.53), so the
            # unknown issue price is at least the face value, which is not below the market.
            return "no_value_not_adjusted", (f"issue price unknown, but not below face value {float(fv):g} "
                                             f"(Companies Act 2013 s.53) >= previous close {decision.prev_close:g}")
        return "unresolved_not_applied", f"not applied ({decision.reason})"
    if t in {"split", "bonus", "consolidation"}:
        if decision.agrees_with_prices is False:
            return "unverified_price_disagrees", (f"ratio {decision.price_ratio:.4g}, price moved "
                                                  f"{decision.observed_ratio:.4g}x")
        if decision.method == "exchange_implied":
            return "verified_by_exchange", f"NSE adjusted previous close: {decision.price_ratio:.4g}"
        return "verified_parsed", ""
    if t == "rights":
        factor = decision.price_ratio
        if decision.method != "rights_terp":
            return "unverified_method_only", f"{decision.method} {factor:.4g}"
        if decision.agrees_with_prices:
            return "verified_by_prices", f"TERP factor {factor:.4f}, price moved {decision.observed_ratio:.4f}x"
        if decision.agrees_with_prices is False:
            return "unverified_price_disagrees", (f"TERP factor {factor:.4f}, price moved "
                                                  f"{decision.observed_ratio:.4f}x")
        ann = _matching_announcement(action, announcements or {})
        if ann is not None and ann.partly_paid:
            return "unverified_partly_paid", (f"terms match {ann.source_file} ({ann.announced_on}), but the "
                                              "shares were partly paid: TERP ignores the deferred calls")
        if ann is not None:
            return "verified_by_announcement", (f"TERP factor {factor:.4f}; ratio and issue price match "
                                                f"{ann.source_file} ({ann.announced_on})")
        return "unverified_not_checkable", f"TERP factor {factor:.4f}: too small to confirm from prices"
    if t == "demerger":
        value = decision.prev_close - decision.ex_open if decision.ex_open else None
        ent = (entitlements or {}).get((action.get("symbol"), action["ex_date"]))
        if ent is not None and value and value > 0 and listing_open is not None:
            lo = listing_open(ent.spun_off_symbol)
            if lo is not None:
                listed = float(lo) * float(ent.entitlement)
                diff = listed / value - 1
                detail = (f"{decision.method} {decision.price_ratio:.4f}: value {value:.2f} per share; "
                          f"{ent.spun_off_symbol} listed at {float(lo):g} x {ent.entitlement} = {listed:.2f} "
                          f"({diff:+.1%})")
                if abs(diff) <= DEMERGER_LISTING_TOLERANCE:
                    return "verified_by_listing_price", detail
                return "unverified_listing_disagrees", detail
        return "unverified_method_only", f"{decision.method} {decision.price_ratio:.4f}"
    return "unverified_method_only", decision.method


def restricts(status: str, mode: str) -> bool:
    """True if an event with this status may not be spanned by a price range in ``mode``."""
    if mode == "none":
        return False
    if status == "unresolved_dividend":
        return mode == "total"
    return status not in VERIFIED


def spans(first: date, last: date, session) -> bool:
    """True if a range from ``first`` to ``last`` has prices on both sides of ``session``."""
    return session is not None and first < session <= last
