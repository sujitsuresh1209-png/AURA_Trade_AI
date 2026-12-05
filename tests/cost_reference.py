"""Independent reference calculator for Indian delivery charges (Phase 2.1 audit).

Written separately from ``aura.costs``: it does not read the CSV rate tables and does not
call any package function. Rates are typed in from the sources cited in
reference/costs/source_register.csv, with Decimal arithmetic throughout. Tests compare the
package's CostModel with this reference; a disagreement means one of the two is wrong.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import ROUND_HALF_UP, Decimal

CRORE = Decimal(10_000_000)
LAKH = Decimal(100_000)


def _r2(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def _r0(x: Decimal) -> Decimal:
    return x.quantize(Decimal(1), rounding=ROUND_HALF_UP)


def nse_txn_per_rupee(d: date) -> Decimal:
    """NSE cash-market transaction charge (top slab before Oct 2024), per rupee of value."""
    if d < date(2023, 4, 1):
        return Decimal("3.45") / LAKH        # NSE/FA/56129 'existing' (from 1 Jan 2021)
    if d < date(2024, 10, 1):
        return Decimal("3.25") / LAKH        # NSE/FA/56129 'revised'
    if d < date(2026, 3, 1):
        return Decimal(297) / CRORE        # NSE/FA/64323 via NSE/FA/73061 'existing'
    return Decimal("306.99") / CRORE         # NSE/FA/73061 'revised'


def ipft_per_rupee(d: date) -> Decimal:
    if date(2023, 4, 1) <= d < date(2026, 3, 1):
        return Decimal(10) / CRORE
    return Decimal("0.01") / CRORE


def zerodha_dp(d: date) -> Decimal:
    return Decimal("13.5") if d < date(2024, 10, 1) else Decimal(13)


@dataclass
class Ref:
    brokerage: Decimal
    stt: Decimal
    exchange_txn: Decimal
    ipft: Decimal
    sebi_fee: Decimal
    stamp_duty: Decimal
    dp_charges: Decimal
    gst: Decimal

    @property
    def total(self) -> Decimal:
        return (self.brokerage + self.stt + self.exchange_txn + self.ipft + self.sebi_fee + self.stamp_duty
                + self.dp_charges + self.gst)

    def as_floats(self) -> dict:
        return {k: float(v) for k, v in vars(self).items()} | {"total": float(self.total)}


def charges(side: str, value, d: date, broker: str = "zerodha_retail", prior_value_today=0,
            dp_already_billed: bool = False) -> Ref:
    v, prior = Decimal(str(value)), Decimal(str(prior_value_today))
    if broker == "zerodha_retail":
        brokerage = Decimal(0)
        dp = zerodha_dp(d)
        waiver = None
    elif broker == "groww_retail":
        brokerage = _r2(max(min(v * Decimal("0.001"), Decimal(20)), Decimal(5)))
        dp, waiver = Decimal(20), Decimal(100)
    elif broker == "flat20":
        brokerage = _r2(min(v * Decimal("0.001"), Decimal(20)))
        dp, waiver = Decimal("13.5"), None
    else:
        raise ValueError(broker)
    stt_rate = Decimal("0.001")                       # delivery, both sides
    stt = _r0((prior + v) * stt_rate) - _r0(prior * stt_rate)
    exch = _r2(v * nse_txn_per_rupee(d))
    ipft = _r2(v * ipft_per_rupee(d))
    sebi = _r2(v * Decimal(10) / CRORE)
    stamp = _r2(v * Decimal("0.00015")) if side == "buy" else Decimal(0)
    dp_due = side == "sell" and not dp_already_billed and (waiver is None or prior + v >= waiver)
    dp_amt = dp if dp_due else Decimal(0)
    gst = _r2((brokerage + exch + ipft + sebi + dp_amt) * Decimal("0.18"))
    return Ref(brokerage, stt, exch, ipft, sebi, stamp, dp_amt, gst)


def net_cash(side: str, value, ref: Ref) -> Decimal:
    v = Decimal(str(value))
    return -(v + ref.total) if side == "buy" else v - ref.total
