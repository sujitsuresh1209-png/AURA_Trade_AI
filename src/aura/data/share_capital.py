"""Share-count changes from NSE's daily MCAP file, reconciled with recorded corporate actions.

The MCAP file in NSE's PR bundle lists, per security and session, the face value and the
issue size (shares outstanding). It is NSE's own daily record, independent of the
book-closure (Bc) announcements, so it can show actions the Bc files never listed.

Real finding (Phase 1 verification): SHRIRAMFIN's 5-for-1 split, ex 2025-01-10, appears
in no Bc file, but MCAP shows face value 10.00 -> 2.00 and issue size 376,058,777 ->
1,880,293,885 (exactly 5x) from 09-Jan to 10-Jan-2025.

Rules:

* A face-value change between consecutive MCAP sessions is a split (lower face value) or a
  consolidation (higher), with price ratio old/new face value. It is official evidence on
  its own, and is accepted when the price move on that session agrees.
* An issue-size change with an unchanged face value can be a bonus, but also a QIP, a
  preferential or rights allotment, ESOPs, a merger or a buy-back. It is a bonus
  candidate only when the issue size grows by at least ``MIN_BONUS_MULTIPLIER`` and a
  price move nearby agrees; otherwise it is ignored (allotments do not move the price).
* A change matched by a recorded share-count action (same symbol, ex-date within
  ``MATCH_DAYS``, combined ratio within ``RATIO_TOLERANCE``) is confirmation, not a new
  action. Unmatched, price-confirmed changes become ``nse_mcap`` actions. Unmatched
  face-value changes without price confirmation are kept as ``needs_review`` actions,
  which the adjustment step will not apply.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date, timedelta

import numpy as np
import pandas as pd

from aura.data.corporate_actions import CorporateAction

SHARE_COUNT = ("split", "bonus", "consolidation")
MATCH_DAYS = 7
RATIO_TOLERANCE = 0.02  # relative, on the share multiplier
MIN_BONUS_MULTIPLIER = 1.2  # same as adjust.MIN_CHECKABLE_RATIO
SOURCE = "nse_mcap"


@dataclass
class ShareChange:
    symbol: str
    series: str
    trade_date: date  # first session with the new values
    prev_date: date
    fv_before: float | None
    fv_after: float | None
    issue_before: float | None
    issue_after: float | None

    @property
    def fv_ratio(self) -> float | None:
        """Shares per old share implied by the face value (old/new), None if unchanged."""
        if not self.fv_before or not self.fv_after or math.isclose(self.fv_before, self.fv_after):
            return None
        return self.fv_before / self.fv_after

    @property
    def issue_ratio(self) -> float | None:
        if not self.issue_before or not self.issue_after:
            return None
        return self.issue_after / self.issue_before


def detect_share_changes(sc: pd.DataFrame, min_issue_change: float = 0.0) -> list[ShareChange]:
    """Consecutive-session changes in face value or issue size per symbol.

    ``sc`` has columns trade_date, symbol, series, face_value, issue_size. A symbol listed in
    several series on one day is taken from its first equity series (EQ before BE, BZ...).
    Changes of issue size smaller than ``min_issue_change`` (relative) are ignored."""
    if sc.empty:
        return []
    order = {"EQ": 0, "BE": 1, "BZ": 2}
    df = sc.assign(_o=sc["series"].map(order).fillna(9)).sort_values(["symbol", "trade_date", "_o"])
    df = df.drop_duplicates(["symbol", "trade_date"])
    out = []
    for sym, g in df.groupby("symbol", sort=False):
        rows = list(g.itertuples(index=False))
        for a, b in zip(rows, rows[1:]):
            fv_changed = (pd.notna(a.face_value) and pd.notna(b.face_value)
                          and not math.isclose(a.face_value, b.face_value))
            iss_changed = (pd.notna(a.issue_size) and pd.notna(b.issue_size) and a.issue_size > 0
                           and abs(b.issue_size / a.issue_size - 1) > max(min_issue_change, 1e-12))
            if fv_changed or iss_changed:
                out.append(ShareChange(sym, b.series, b.trade_date, a.trade_date,
                                       _f(a.face_value), _f(b.face_value), _f(a.issue_size), _f(b.issue_size)))
    return out


def _f(x):
    return None if pd.isna(x) else float(x)


def _close(a: float, b: float, tol: float = RATIO_TOLERANCE) -> bool:
    return abs(math.log(a / b)) <= math.log1p(tol)


def observed_moves(prices: pd.DataFrame, symbol: str, around: date, before: int, after: int) -> list[tuple[date, float]]:
    """(date, last close / close and last close / open) for sessions in a window around a date.

    "Last close" is the previous session's close in the data, not the PREVCLOSE column:
    after a suspension NSE's PREVCLOSE can already be adjusted (CCAVENUE 2026-10-19: 138.30
    after a last close of 13.83) or otherwise differ (SHEKHAWATI 2024-09-10: 2.10 after
    8.82). PREVCLOSE is used only for a session with no earlier row in the data."""
    p = prices[prices["symbol"] == symbol].sort_values("trade_date").drop_duplicates("trade_date")
    last = p["close"].shift()
    if "prev_close" in p:
        last = last.fillna(p["prev_close"])
    p = p.assign(_last=last)
    p = p[(p["trade_date"] >= around - timedelta(days=before)) & (p["trade_date"] <= around + timedelta(days=after))]
    out = []
    for r in p.to_dict("records"):
        prev = r["_last"]
        for px in (r.get("close"), r.get("open")):
            if prev is not None and px is not None and not pd.isna(prev) and not pd.isna(px) and prev > 0 and px > 0:
                out.append((r["trade_date"], float(prev) / float(px)))
    return out


def exchange_ratio(prices: pd.DataFrame, symbol: str, on: date) -> float | None:
    """NSE's own adjustment on the first session on/after ``on``: last close / PREVCLOSE."""
    p = prices[prices["symbol"] == symbol].sort_values("trade_date").drop_duplicates("trade_date")
    before, after = p[p["trade_date"] < on], p[p["trade_date"] >= on]
    if before.empty or after.empty or "prev_close" not in p:
        return None
    last, prev = before["close"].iloc[-1], after["prev_close"].iloc[0]
    if pd.isna(last) or pd.isna(prev) or prev <= 0:
        return None
    return float(last) / float(prev)


def price_agrees(moves: list[tuple[date, float]], ratio: float) -> tuple[bool, float | None]:
    """Whether any observed move is closer to ``ratio`` than to 1 by the adjust.py rule."""
    best = None
    for _, obs in moves:
        if best is None or abs(math.log(obs / ratio)) < abs(math.log(best / ratio)):
            best = obs
    if best is None:
        return False, None
    return bool(abs(math.log(best / ratio)) <= abs(math.log(ratio)) / 2), best


def reconcile(changes: list[ShareChange], actions: pd.DataFrame, prices: pd.DataFrame,
              coverage: tuple[date, date] | None = None,
              present_symbols=None) -> tuple[list[dict], list[CorporateAction]]:
    """Match MCAP share changes with recorded actions.

    Returns (report rows, new nse_mcap actions). Real MCAP data (Feb-Apr 2024) shows the
    issue size and face value change on the ex-date itself, for splits and bonuses alike.

    Recorded share-count actions (split, bonus, consolidation; same symbol and ex-date
    combined) are checked first:

    * ``matched`` - an MCAP change within ``MATCH_DAYS`` has the action's share multiplier
      (issue-size ratio, or face-value ratio for the split part);
    * ``matched_by_exchange_adjustment`` - the multiplier differs but NSE's adjusted
      PREVCLOSE on the ex-date confirms the recorded ratio (partial bonus waivers);
    * ``mismatch`` - MCAP changes exist nearby but none has that multiplier;
    * ``recorded_not_in_mcap`` - inside the MCAP coverage, no MCAP change near it at all
      (reviewed actions only: an unconfirmed one with no change is consistent);
    * ``symbol_not_in_mcap`` - the symbol is not in the MCAP file (``present_symbols``),
      e.g. ETFs, so there is nothing to compare with.

    Changes not used by a recorded action:

    * face value changed: ``mcap_only_confirmed`` when the price move on that session
      agrees with old/new face value (an applicable nse_mcap split or consolidation is
      added), else ``mcap_only_unconfirmed`` (added as needs_review, never applied);
    * issue size up by ``MIN_BONUS_MULTIPLIER`` or more, near a recorded rights issue,
      demerger or other action: ``explained_by_other_action`` (rights allotments, mergers);
    * otherwise a bonus is inferred (``mcap_bonus_inferred``) only if the multiplier is a
      simple bonus ratio and a price move within the window matches it within
      ``BONUS_PRICE_TOLERANCE``; anything else is ``issue_change_unexplained``
      (QIP, preferential issue, merger...) and is reported but not applied.
    Smaller issue-size changes are ordinary allotments and are not reported.
    """
    acts = actions.copy() if not actions.empty else pd.DataFrame(
        columns=["symbol", "ex_date", "action_type", "price_ratio", "parse_status", "source"])
    if "source" in acts:
        acts = acts[acts["source"] != SOURCE]
    # needs_review actions take part in matching (the adjuster applies them when prices
    # confirm, so an MCAP action for the same event would be a duplicate); only reviewed
    # ones are expected to appear in MCAP.
    share = acts[acts["action_type"].isin(SHARE_COUNT) & acts["price_ratio"].notna()]
    others = acts[~acts["action_type"].isin(SHARE_COUNT) & ~acts["action_type"].isin(["dividend"])]
    by_symbol: dict[str, list[ShareChange]] = {}
    for ch in changes:
        by_symbol.setdefault(ch.symbol, []).append(ch)
    report: list[dict] = []
    new: list[CorporateAction] = []
    used: set[int] = set()
    present = set(present_symbols) if present_symbols is not None else set(by_symbol)

    for (sym, ex), grp in share.groupby(["symbol", "ex_date"]):
        combined = float(np.prod(grp["price_ratio"].astype(float)))
        splits = [float(r) for r in grp.loc[grp["action_type"] != "bonus", "price_ratio"]]
        recorded = "; ".join(f"{r.action_type} x{r.price_ratio:g}" for r in grp.itertuples())
        # An MCAP change is "near" if the ex-date falls between the two MCAP sessions it spans
        # (trading is often suspended around a consolidation: VERTOZ ex 2025-06-25, no trade
        # until 2025-07-11) or within MATCH_DAYS of either.
        near = [c for c in by_symbol.get(sym, [])
                if c.prev_date - timedelta(days=MATCH_DAYS) <= ex <= c.trade_date + timedelta(days=MATCH_DAYS)]
        reviewed = bool((grp["parse_status"] != "needs_review").all())
        if coverage is not None and not (coverage[0] < ex <= coverage[1]):
            continue  # no MCAP session before the ex-date to compare with
        hit = next((c for c in near if (c.issue_ratio and _close(c.issue_ratio, combined))
                    or (c.fv_ratio and any(_close(c.fv_ratio, r) for r in splits + [combined]))), None)
        row = dict(symbol=sym, ex_date=ex, recorded=recorded, recorded_ratio=combined)
        if hit is not None:
            used.add(id(hit))
            report.append({**row, **_change_cols(hit), "status": "matched"})
        elif near:
            big = max(near, key=lambda c: abs(math.log(c.issue_ratio or 1)) + abs(math.log(c.fv_ratio or 1)))
            used.update(id(c) for c in near if c.fv_ratio or (c.issue_ratio or 1) >= MIN_BONUS_MULTIPLIER)
            exch = exchange_ratio(prices, sym, ex)
            # NSE's adjusted PREVCLOSE confirms the recorded ratio although the issue size grew
            # less (real case: UEL bonus 17:25 ex 2025-05-30; PREVCLOSE 270.65 = 454.65/1.68,
            # issue size x1.36: some holders waived their bonus entitlement).
            status = ("matched_by_exchange_adjustment" if exch and _close(exch, combined) else "mismatch")
            report.append({**row, **_change_cols(big), "exchange_ratio": exch, "status": status})
        elif coverage is not None and not reviewed:
            continue  # unreviewed (e.g. withdrawn) and no MCAP change: consistent, nothing to report
        elif coverage is not None and sym not in present:
            report.append({**row, "status": "symbol_not_in_mcap"})  # ETFs and other units
        elif coverage is not None:
            report.append({**row, "status": "recorded_not_in_mcap"})

    for ch in changes:
        if id(ch) in used:
            continue
        fvr, isr = ch.fv_ratio, ch.issue_ratio
        if fvr is None and (isr is None or isr < MIN_BONUS_MULTIPLIER):
            continue
        row = {"symbol": ch.symbol, **_change_cols(ch)}
        purpose = (f"MCAP face value {ch.fv_before:g} -> {ch.fv_after:g}, issue size "
                   f"{ch.issue_before:.0f} -> {ch.issue_after:.0f} ({ch.prev_date} -> {ch.trade_date})")
        if fvr is not None:
            agrees, obs = price_agrees(observed_moves(prices, ch.symbol, ch.trade_date, 0, 0), fvr)
            kind = "split" if fvr > 1 else "consolidation"
            new.append(_action(ch, ch.trade_date, kind, fvr, purpose, "parsed" if agrees else "needs_review"))
            report.append({**row, "ex_date": ch.trade_date, "observed_ratio": obs, "added_as": kind,
                           "status": "mcap_only_confirmed" if agrees else "mcap_only_unconfirmed"})
            continue
        other = _near_rows(others, ch)
        if not other.empty:
            report.append({**row, "status": "explained_by_other_action",
                           "recorded": "; ".join(f"{r.action_type} {r.ex_date}" for r in other.itertuples())})
            continue
        moves = observed_moves(prices, ch.symbol, ch.trade_date, MATCH_DAYS, 0)
        tight = [(d, o) for d, o in moves if _close(o, isr, BONUS_PRICE_TOLERANCE)]
        if _bonus_like(isr) and tight:
            ex, obs = tight[-1]
            new.append(_action(ch, ex, "bonus", isr, purpose, "parsed"))
            report.append({**row, "ex_date": ex, "observed_ratio": obs, "added_as": "bonus",
                           "status": "mcap_bonus_inferred"})
        else:
            _, obs = price_agrees(moves, isr)
            report.append({**row, "observed_ratio": obs, "status": "issue_change_unexplained"})
    return report, new


BONUS_PRICE_TOLERANCE = 0.10  # an unrecorded bonus needs the price to move by its ratio within 10%


def _bonus_like(ratio: float) -> bool:
    """Bonus multipliers are (a+b)/b with small integers, e.g. 1:1 -> 2, 1:4 -> 1.25, 3:2 -> 2.5."""
    num, _ = _as_fraction(ratio, max_den=20)
    return num is not None and ratio > 1


def _change_cols(ch: ShareChange) -> dict:
    return dict(trade_date=ch.trade_date, fv_before=ch.fv_before, fv_after=ch.fv_after,
                issue_before=ch.issue_before, issue_after=ch.issue_after,
                fv_ratio=ch.fv_ratio, issue_ratio=ch.issue_ratio)


def _action(ch: ShareChange, ex: date, kind: str, ratio: float, purpose: str, status: str) -> CorporateAction:
    num, den = _as_fraction(ratio)
    return CorporateAction(
        symbol=ch.symbol, series="EQ", ex_date=ex, action_type=kind, purpose_raw=purpose,
        price_ratio=ratio, ratio_num=num, ratio_den=den, face_value=ch.fv_after,
        parse_status=status, known_by=None, source=SOURCE)


def _near_rows(acts: pd.DataFrame, ch: ShareChange) -> pd.DataFrame:
    if acts.empty:
        return acts
    lo = ch.trade_date - timedelta(days=MATCH_DAYS)
    hi = ch.trade_date + timedelta(days=MATCH_DAYS)
    return acts[(acts["symbol"] == ch.symbol) & (acts["ex_date"] >= lo) & (acts["ex_date"] <= hi)]


def _as_fraction(ratio: float, max_den: int = 100, tol: float = 1e-4) -> tuple[int | None, int | None]:
    from fractions import Fraction

    f = Fraction(ratio).limit_denominator(max_den)
    if abs(float(f) / ratio - 1) < tol:
        return f.numerator, f.denominator
    return None, None
