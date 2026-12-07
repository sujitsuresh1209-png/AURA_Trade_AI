"""Price discontinuities that cannot be adjusted, and the rule that keeps them out of backtests.

Some breaks in a price series have no valid adjustment factor:

* a capital reduction under an insolvency resolution plan: trading stops at the record
  date, the company relists months later under a new ISIN, NSE resets the base price, and
  new shares are allotted to the resolution applicant, so old and new prices are not
  comparable by any share ratio;
* a jump after a long suspension that no official record explains;
* a demerger whose spun-off value could not be measured.

Each one is listed in ``reference/price_discontinuities.csv`` with its evidence. The rule:
a price series (``aura.pipeline.get_prices``) may not span a listed discontinuity, and the
backtest gate (``aura.pipeline.check_universe``) refuses a range in which an index member
has one. Diagnostics can opt out explicitly (``allow_discontinuities=True``).
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from pathlib import Path

import pandas as pd

DEFAULT_PATH = Path(__file__).resolve().parents[3] / "reference" / "price_discontinuities.csv"
COLUMNS = ["symbol", "symbol_before", "last_session_before", "first_session_after", "kind", "evidence"]
KINDS = ("capital_reduction", "unexplained_suspension_jump", "unvalued_demerger")
from aura.config import reference_path


class PriceDiscontinuityError(ValueError):
    """A price range spans a discontinuity that has no valid adjustment."""


@dataclass(frozen=True)
class Discontinuity:
    symbol: str  # symbol on the first session after (the series is followed across renames)
    symbol_before: str  # symbol on the last session before (a relisting may use a new one)
    last_before: date
    first_after: date
    kind: str
    evidence: str

    def crossed_by(self, start: date, end: date) -> bool:
        """True if a series running from ``start`` to ``end`` uses prices on both sides."""
        return start <= self.last_before and end >= self.first_after

    def describe(self) -> str:
        before = f"{self.symbol_before} " if self.symbol_before != self.symbol else ""
        return f"{before}{self.symbol} {self.last_before} -> {self.first_after} ({self.kind})"


def read_discontinuities(path: Path | None = None) -> list[Discontinuity]:
    path = path or reference_path("price_discontinuities.csv", DEFAULT_PATH)
    if not path.is_file():
        return []
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    if list(df.columns) != COLUMNS:
        raise ValueError(f"{path}: expected columns {COLUMNS}, got {list(df.columns)}")
    out = []
    for i, r in enumerate(df.itertuples(index=False), start=2):
        if r.kind not in KINDS:
            raise ValueError(f"{path} line {i}: kind {r.kind!r} not one of {KINDS}")
        if not r.evidence.strip():
            raise ValueError(f"{path} line {i}: evidence is required")
        before, after = date.fromisoformat(r.last_session_before), date.fromisoformat(r.first_session_after)
        if after <= before:
            raise ValueError(f"{path} line {i}: first_session_after must follow last_session_before")
        sym = r.symbol.strip()
        if not sym:
            raise ValueError(f"{path} line {i}: symbol is required")
        out.append(Discontinuity(sym, r.symbol_before.strip() or sym, before, after, r.kind, r.evidence.strip()))
    return out


def crossing(discs: list[Discontinuity], symbols, start: date, end: date) -> list[Discontinuity]:
    """Discontinuities of a security (any of its ``symbols``) crossed by ``start..end``."""
    names = set(symbols)
    return [d for d in discs if {d.symbol, d.symbol_before} & names and d.crossed_by(start, end)]
