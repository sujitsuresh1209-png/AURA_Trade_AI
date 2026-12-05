"""Transaction costs of one Indian cash-equity fill, itemised.

``CostModel.cost(side, traded_value, trade_date, prior_value_today, dp_charged_today)``
returns a ``CostBreakdown`` with every charge separately:

  brokerage     broker profile: rate x value, capped and floored per order
  stt           Securities Transaction Tax (delivery: buy and sell)
  exchange_txn  NSE transaction charge (each side)
  ipft          NSE Investor Protection Fund Trust contribution (each side, passed through)
  sebi_fee      SEBI turnover fee (each side)
  stamp_duty    buy side only
  dp_charges    depository charge, once per scrip per day on which it is sold (broker profile;
                waived when the day's sale value of the scrip is below the profile's threshold)
  gst           18% on brokerage + exchange_txn + ipft + sebi_fee + dp_charges

Each charge is computed once (no double counting: GST is on the listed fees only, never on
STT or stamp duty), from the rate in force on the trade date.

Billing units (Phase 2.1 audit, PHASE2_REPORT.md section 15):
  * STT is computed on the scrip's total traded value for the side and day and rounded
    half-up to the nearest rupee (Securities Transaction Tax Rules 2004, as applied on
    brokers' contract notes). A second fill of the same scrip, side and day is charged the
    difference, so the day's total is rounded once: ``prior_value_today`` is the value
    already traded today for this scrip and side.
  * The DP charge is billed once per scrip per sell day, irrespective of quantity:
    ``dp_charged_today`` says it has been billed already.
  * Brokerage is per executed order (one order is one fill in the engine).
  * Every other charge is computed on the fill's traded value and rounded half-up to the
    paisa; GST is computed on the rounded fees it applies to.

Slippage is not a charge: it is applied to the fill price by the execution model and
reported separately (``aura.backtesting.execution``).
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import date
from decimal import ROUND_HALF_UP, Decimal

from aura.costs.schedules import BrokerSchedule, RateSchedule

FEE_COMPONENTS = ("brokerage", "stt", "exchange_txn", "ipft", "sebi_fee", "stamp_duty", "dp_charges", "gst")
GST_BASE = ("brokerage", "exchange_txn", "ipft", "sebi_fee", "dp_charges")


def _dec(x) -> Decimal:
    """Exact decimal of a rupee amount or rate as written (no binary-float product error)."""
    return x if isinstance(x, Decimal) else Decimal(repr(float(x)))


def paise(x) -> float:
    return float(_dec(x).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def rupee(x) -> float:
    return float(_dec(x).quantize(Decimal(1), rounding=ROUND_HALF_UP))


def _mul(a, b) -> Decimal:
    """Product computed in Decimal, so a charge exactly on a half paisa rounds half-up."""
    return _dec(a) * _dec(b)


@dataclass(frozen=True)
class CostBreakdown:
    side: str
    traded_value: float
    trade_date: date
    brokerage: float = 0.0
    stt: float = 0.0
    exchange_txn: float = 0.0
    ipft: float = 0.0
    sebi_fee: float = 0.0
    stamp_duty: float = 0.0
    dp_charges: float = 0.0
    gst: float = 0.0
    # Components whose rate is not verified in a primary document, with their status.
    rate_status: dict = field(default_factory=dict)

    @property
    def total(self) -> float:
        return paise(sum((_dec(getattr(self, c)) for c in FEE_COMPONENTS), Decimal(0)))

    def as_dict(self) -> dict:
        d = asdict(self)
        d["total"] = self.total
        d["rate_status"] = ";".join(f"{k}:{v}" for k, v in sorted(self.rate_status.items()))
        return d


class CostModel:
    def __init__(self, broker: str = "zerodha_retail", product: str = "delivery",
                 rates: RateSchedule | None = None, brokers: BrokerSchedule | None = None,
                 enabled: bool = True):
        if product != "delivery":
            raise ValueError("Phase 2 is cash-equity delivery only")
        self.broker, self.product, self.enabled = broker, product, enabled
        self.rates = rates or RateSchedule()
        self.brokers = brokers or BrokerSchedule()

    def cost(self, side: str, traded_value: float, trade_date: date, prior_value_today: float = 0.0,
             dp_charged_today: bool = False) -> CostBreakdown:
        if side not in ("buy", "sell"):
            raise ValueError(f"side must be buy or sell, not {side!r}")
        if traded_value < 0 or prior_value_today < 0:
            raise ValueError("traded value must be non-negative")
        if not self.enabled or traded_value == 0:
            return CostBreakdown(side, traded_value, trade_date)
        status: dict = {}
        out: dict = {}
        for comp in ("stt", "exchange_txn", "ipft", "sebi_fee", "stamp_duty"):
            r = self.rates.rate(comp, trade_date, self.product, side)
            if r is None:  # the charge does not apply to this side (stamp duty on a sell)
                out[comp] = 0.0
                continue
            if comp == "stt":
                day = _dec(prior_value_today) + _dec(traded_value)
                out[comp] = rupee(_mul(day, r.rate)) - rupee(_mul(prior_value_today, r.rate))
            else:
                out[comp] = paise(_mul(traded_value, r.rate))
            if r.verification != "verified":
                status[comp] = r.verification
        b = self.brokers.profile(self.broker, trade_date, self.product)
        brokerage = _mul(traded_value, b.brokerage_rate)
        if b.brokerage_cap is not None:
            brokerage = min(brokerage, _dec(b.brokerage_cap))
        brokerage = max(brokerage, _dec(b.brokerage_min))
        out["brokerage"] = paise(brokerage)
        waived = b.dp_waiver_below is not None and _dec(prior_value_today) + _dec(traded_value) < _dec(b.dp_waiver_below)
        dp_due = side == "sell" and not dp_charged_today and not waived
        out["dp_charges"] = paise(b.dp_per_scrip_sell) if dp_due else 0.0
        if b.verification != "verified":
            status["brokerage"] = status["dp_charges"] = b.verification
        g = self.rates.rate("gst", trade_date, self.product, side)
        out["gst"] = paise(sum((_dec(out[c]) for c in GST_BASE), Decimal(0)) * _dec(g.rate))
        if g.verification != "verified":
            status["gst"] = g.verification
        return CostBreakdown(side, traded_value, trade_date, rate_status=status, **out)
