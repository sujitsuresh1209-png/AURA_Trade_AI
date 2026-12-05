"""Face value of a security on a given date, from official NSE sources only.

Why this exists: a rights issue's price is face value + premium, and NSE states only the
premium. The face value that matters is the one in force when the rights were offered,
not today's. Two shortcuts are wrong on real data:

* NSE's corporate-actions export (CF-CA-equities.csv) prints the *current* face value on
  every row. SHRIRAMFIN's January 2023 dividend row says face value 2, but the share was
  Rs 10 until the split of 2025-01-10.
* NSE's EQUITY_L.csv also gives the current value.

Rules, in order (``FaceValueAt.reliable`` is True only for the MCAP-backed rules):

1. ``mcap_before``: NSE's daily MCAP file holds the face value per session from 2024-02-01.
   The face value on the last MCAP session before the date is used, provided no face-value
   change was recorded between that session and the date.
2. ``mcap_back``: for an earlier date, start from the first MCAP observation after it and
   walk back through every face-value change recorded in between (splits and
   consolidations from any source, each with its "from" and "to" value). The chain must be
   consistent: each change's "to" value equals the next change's "from" value, and the last
   "to" value equals the MCAP value. No change recorded means the MCAP value itself.
3. Otherwise there is no MCAP evidence: ``next_change`` (the "from" value of the next
   recorded change) or ``current_only`` (today's value, no change recorded). Neither is
   reliable enough to compute a rights adjustment; callers keep such rights needs_review.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date

import pandas as pd

from aura.data.corporate_actions import (
    _CONSOLIDATION_RE,
    _SPLIT_RE,
    expand_nse_abbreviations,
)

MCAP_GAP_DAYS = 15  # the last MCAP session must be this close to the date (else suspension)
_MCAP_PURPOSE = re.compile(r"face value\s*([\d.]+)\s*->\s*([\d.]+)", re.IGNORECASE)


@dataclass(frozen=True)
class FaceValueAt:
    value: float | None
    basis: str  # mcap_before | mcap_back | next_change | current_only | unknown | inconsistent
    detail: str

    @property
    def reliable(self) -> bool:
        return self.value is not None and self.basis in ("mcap_before", "mcap_back")


def fv_change_from_purpose(purpose: str) -> tuple[float, float] | None:
    """(from, to) face value stated in a split/consolidation purpose, if any."""
    if m := _MCAP_PURPOSE.search(purpose):
        old, new = float(m.group(1)), float(m.group(2))
        return (old, new) if old != new else None
    text = " ".join(expand_nse_abbreviations(purpose).split())
    for rx in (_SPLIT_RE, _CONSOLIDATION_RE):
        if m := rx.search(text):
            old, new = float(m.group(1)), float(m.group(2))
            if old > 0 and new > 0 and old != new:
                return old, new
    return None


def fv_changes_from_actions(actions: pd.DataFrame) -> pd.DataFrame:
    """Face-value changes (symbol, ex_date, from_fv, to_fv, source) stated in split and
    consolidation actions. Changes stated identically by several sources appear once."""
    rows = []
    if not actions.empty:
        sc = actions[actions["action_type"].isin(["split", "consolidation"])]
        for r in sc.itertuples(index=False):
            ch = fv_change_from_purpose(str(r.purpose_raw))
            if ch:
                rows.append((r.symbol, r.ex_date, ch[0], ch[1], getattr(r, "source", "")))
    df = pd.DataFrame(rows, columns=["symbol", "ex_date", "from_fv", "to_fv", "source"])
    return df.drop_duplicates(["symbol", "ex_date", "from_fv", "to_fv"]).reset_index(drop=True)


class FaceValueHistory:
    def __init__(self, share_capital: pd.DataFrame, changes: pd.DataFrame,
                 current: dict[str, float] | None = None, symbols_of=None):
        """``share_capital``: trade_date, symbol, face_value (MCAP). ``changes``: output of
        ``fv_changes_from_actions``. ``symbols_of(symbol, d)``: every symbol used by the
        security that traded as ``symbol`` around ``d`` (renames), so MCAP rows and changes
        recorded under an earlier or later symbol are found."""
        sc = share_capital.dropna(subset=["face_value"])
        self._mcap = {s: g.sort_values("trade_date")[["trade_date", "face_value"]].drop_duplicates("trade_date")
                      for s, g in sc.groupby("symbol")}
        self._changes = {s: g.sort_values("ex_date") for s, g in changes.groupby("symbol")}
        self._current = current or {}
        self._symbols_of = symbols_of or (lambda s, _d: [s])

    def _rows(self, symbol: str, d: date, table: dict, key: str) -> pd.DataFrame:
        parts = [table[s] for s in dict.fromkeys(self._symbols_of(symbol, d)) if s in table]
        if not parts:
            return pd.DataFrame()
        return pd.concat(parts).sort_values(key, kind="stable").reset_index(drop=True)

    def on(self, symbol: str, d: date) -> FaceValueAt:
        mcap = self._rows(symbol, d, self._mcap, "trade_date")
        ch = self._rows(symbol, d, self._changes, "ex_date")
        if not ch.empty:
            ch = ch.drop_duplicates(["ex_date", "from_fv", "to_fv"])
        if not mcap.empty:
            before = mcap[mcap["trade_date"] < d]
            if not before.empty:
                last = before.iloc[-1]
                between = ch[(ch["ex_date"] > last["trade_date"]) & (ch["ex_date"] < d)] if not ch.empty else ch
                gap = (d - last["trade_date"]).days
                if between.empty and gap <= MCAP_GAP_DAYS:
                    return FaceValueAt(float(last["face_value"]), "mcap_before",
                                       f"MCAP {last['trade_date']}: face value {last['face_value']:g}")
                if not between.empty or gap > MCAP_GAP_DAYS:
                    return FaceValueAt(None, "unknown",
                                       f"last MCAP {last['trade_date']} is {gap} days earlier"
                                       + (f"; {len(between)} face-value change(s) in between" if len(between) else ""))
            after = mcap[mcap["trade_date"] >= d]
            first = after.iloc[0]
            chain = ch[(ch["ex_date"] >= d) & (ch["ex_date"] <= first["trade_date"])] if not ch.empty else ch
            if chain.empty:
                return FaceValueAt(float(first["face_value"]), "mcap_back",
                                   f"MCAP {first['trade_date']}: face value {first['face_value']:g}; "
                                   f"no face-value change recorded from {d} to then")
            links = list(zip(chain["from_fv"], chain["to_fv"]))
            ok = all(links[i][1] == links[i + 1][0] for i in range(len(links) - 1)) \
                and links[-1][1] == float(first["face_value"])
            if ok:
                return FaceValueAt(float(links[0][0]), "mcap_back",
                                   f"MCAP {first['trade_date']}: face value {first['face_value']:g}, back through "
                                   + ", ".join(f"{e} {a:g}->{b:g}" for e, a, b in
                                               zip(chain["ex_date"], chain["from_fv"], chain["to_fv"])))
            return FaceValueAt(None, "inconsistent",
                               f"recorded changes {links} do not lead to MCAP face value {first['face_value']:g}")
        later = ch[ch["ex_date"] > d] if not ch.empty else ch
        if not later.empty:
            r = later.iloc[0]
            return FaceValueAt(float(r["from_fv"]), "next_change",
                               f"from-value of the {r['ex_date']} change; no MCAP data for this security")
        if symbol in self._current:
            return FaceValueAt(self._current[symbol], "current_only",
                               "current face value; no MCAP data and no recorded change")
        return FaceValueAt(None, "unknown", "no MCAP data, no recorded change, no current value")
