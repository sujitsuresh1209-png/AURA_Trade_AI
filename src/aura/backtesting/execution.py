"""Fill prices: slippage and stop-loss execution.

Assumptions (conservative, documented in PHASE2_REPORT.md section 3):

* An order decided on session T's close fills on the next session at its **open** (never at
  T's close).
* Slippage is adverse and proportional: buys fill at reference x (1 + s), sells at
  reference x (1 - s), with s = ``slippage_bps`` / 10,000.
* A stop is checked on every session a position is held, including the entry session
  (after the open fill). If the session **opens at or below** the stop (a gap), the sell
  fills at the open, not at the stop. Otherwise, if the **low** reaches the stop, it fills at
  the stop. Slippage applies in both cases. No fill is ever better than the bar allows.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ExecutionModel:
    slippage_bps: float = 10.0

    def __post_init__(self):
        if self.slippage_bps < 0:
            raise ValueError("slippage cannot be negative")

    @property
    def s(self) -> float:
        return self.slippage_bps / 10_000

    def buy_price(self, reference: float) -> float:
        return reference * (1 + self.s)

    def sell_price(self, reference: float) -> float:
        return reference * (1 - self.s)

    @staticmethod
    def stop_reference(stop: float, open_: float, low: float) -> float | None:
        """Reference price at which a stop at ``stop`` executes in a bar, or None if not hit.
        All values on the same (adjusted) price scale."""
        if open_ <= stop:
            return open_          # gapped through the stop: the open is the best available
        if low <= stop:
            return stop
        return None
