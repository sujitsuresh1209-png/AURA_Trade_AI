"""Transaction costs of one Indian cash-equity fill, itemised.

``CostModel.cost(side, traded_value, trade_date, first_sell_of_scrip_today)`` returns a
``CostBreakdown`` with every charge separately:

  brokerage     broker profile: rate x value, capped and floored per order
  stt           Securities Transaction Tax (delivery: buy and sell)
  exchange_txn  NSE transaction charge (each side)
  ipft          NSE Investor Protection Fund Trust contribution (each side, passed through)
  sebi_fee      SEBI turnover fee (each side)
  stamp_duty    buy side only
  dp_charges    depository charge, once per scrip per day on which it is sold (broker profile)
  gst           18% on brokerage + exchange_txn + ipft + sebi_fee + dp_charges

Each charge is computed once (no double counting: GST is on the listed fees only, never on
STT or stamp duty), from the rate in force on the trade date.

Rounding: each charge is computed on the order's traded value and rounded half-up to the
paisa (0.01 rupee); GST is computed on the rounded fees. Contract notes may round STT to
the nearest rupee; that differs by at most 50 paise per order, and is not modelled.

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


def paise(x: float) -> float:
    return float(Decimal(repr(float(x))).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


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
        return paise(sum(getattr(self, c) for c in FEE_COMPONENTS))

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

    def cost(self, side: str, traded_value: float, trade_date: date,
             first_sell_of_scrip_today: bool = True) -> CostBreakdown:
        if side not in ("buy", "sell"):
            raise ValueError(f"side must be buy or sell, not {side!r}")
        if traded_value < 0:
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
            out[comp] = paise(traded_value * r.rate)
            if r.verification != "verified":
                status[comp] = r.verification
        b = self.brokers.profile(self.broker, trade_date, self.product)
        brokerage = traded_value * b.brokerage_rate
        if b.brokerage_cap is not None:
            brokerage = min(brokerage, b.brokerage_cap)
        brokerage = max(brokerage, b.brokerage_min)
        out["brokerage"] = paise(brokerage)
        out["dp_charges"] = paise(b.dp_per_scrip_sell) if side == "sell" and first_sell_of_scrip_today else 0.0
        if b.verification != "verified":
            status["brokerage"] = status["dp_charges"] = b.verification
        g = self.rates.rate("gst", trade_date, self.product, side)
        out["gst"] = paise(sum(out[c] for c in GST_BASE) * g.rate)
        if g.verification != "verified":
            status["gst"] = g.verification
        return CostBreakdown(side, traded_value, trade_date, rate_status=status, **out)
