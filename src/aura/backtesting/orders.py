"""Order, fill and rejection records."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date

from aura.costs.india_equity import CostBreakdown

# Rejection reasons (recorded on every rejected order).
NOT_TRADABLE = "not_tradable"            # no price on the execution session (e.g. not yet listed)
NOT_A_MEMBER = "not_a_member"            # not an index member on the execution session
LEAVES_INDEX = "leaves_index"            # buy on the security's last session of membership
INSUFFICIENT_CASH = "insufficient_cash"
POSITION_LIMIT = "position_limit"        # max allocation per stock already reached
EXPOSURE_LIMIT = "exposure_limit"        # max total invested already reached
BELOW_ONE_SHARE = "below_one_share"
DUPLICATE_ORDER = "duplicate_order"      # same security and side already pending
ALREADY_HELD = "already_held"            # buy for a held security without allow_add
NOT_HELD = "not_held"                    # sell of a security not held (no short selling)
INVALID = "invalid_order"


@dataclass
class Order:
    id: int
    created_on: date                     # session whose close the decision used
    security_id: int
    symbol: str
    side: str                            # "buy" | "sell"
    target_value: float | None = None    # buy: rupees to invest (before limits)
    sell_fraction: float = 1.0           # sell: fraction of the position (1.0 = all)
    reason: str = ""
    stop_adj: float | None = None        # buy: stop level in adjusted-price terms
    allow_add: bool = False              # buy: may add to an existing position (rebalancing)

    def __post_init__(self):
        if self.side not in ("buy", "sell"):
            raise ValueError(f"order side must be buy or sell, not {self.side!r}")
        if self.side == "buy" and (self.target_value is None or self.target_value <= 0):
            raise ValueError("a buy order needs a positive target value")
        if self.side == "sell" and not 0 < self.sell_fraction <= 1:
            raise ValueError("sell_fraction must be in (0, 1]")


@dataclass
class Fill:
    order_id: int
    trade_date: date
    security_id: int
    symbol: str
    side: str
    quantity: float                      # shares at the raw price (whole shares on buys)
    reference_price: float               # raw price before slippage (open, or stop level)
    fill_price: float                    # raw price after slippage
    traded_value: float                  # quantity x fill_price
    slippage_cost: float                 # quantity x |fill_price - reference_price|
    costs: CostBreakdown
    reason: str
    units: float                         # change in adjusted units held
    note: str = ""
    # Audit ledger (Phase 2.1): what was asked, and the state right after this fill.
    requested: str = ""                  # buy: target value in rupees; sell: fraction of the position
    cash_after: float = float("nan")
    shares_after: float = float("nan")   # shares of this security held after the fill
    realised_pnl: float = float("nan")   # sells: net proceeds minus the cost basis of the shares sold


@dataclass
class Rejection:
    order_id: int
    trade_date: date
    security_id: int
    symbol: str
    side: str
    reason: str
    detail: str = ""


@dataclass
class OrderBook:
    pending: list[Order] = field(default_factory=list)
    next_id: int = 1

    def new(self, **kw) -> Order:
        o = Order(id=self.next_id, **kw)
        self.next_id += 1
        return o
