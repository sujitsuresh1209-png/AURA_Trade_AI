"""Cash, positions and realised/unrealised P&L.

Positions are held in *adjusted units*: one unit is worth the security's total-adjusted price.
A buy of q shares at raw price P on a session whose adjusted/raw ratio is f = adj/raw adds
q / f units, so the holding's value follows the total-return series through splits, bonuses
and dividends (dividends treated as reinvested in the stock at the ex-date, with no cost or
tax: PHASE2_REPORT.md, section 3).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date


@dataclass(frozen=True)
class PortfolioConstraints:
    """Initial research limits (configurable; not proven optimal)."""
    initial_capital: float = 100_000.0
    max_position_fraction: float = 0.10      # of portfolio equity, per stock
    max_invested_fraction: float = 0.60      # of portfolio equity, all stocks
    risk_per_trade_fraction: float = 0.005   # experimental risk budget per trade

    def __post_init__(self):
        if self.initial_capital <= 0:
            raise ValueError("initial capital must be positive")
        for name in ("max_position_fraction", "max_invested_fraction", "risk_per_trade_fraction"):
            v = getattr(self, name)
            if not 0 < v <= 1:
                raise ValueError(f"{name} must be in (0, 1]: no leverage")


@dataclass
class Position:
    security_id: int
    symbol: str
    units: float
    cost_basis: float          # rupees paid for the units held, including buy costs and slippage
    entry_date: date
    entry_session: int         # index of the entry session in the range
    stop_adj: float | None = None
    last_adj_close: float = 0.0

    @property
    def value(self) -> float:
        return self.units * self.last_adj_close


@dataclass
class TradeRecord:
    """A realisation: a sell of all or part of a position."""
    security_id: int
    symbol: str
    entry_date: date
    exit_date: date
    holding_sessions: int
    fraction_sold: float
    proceeds_net: float        # sale value minus sell costs and slippage
    cost_basis: float          # share of the cost basis sold
    gross_pnl: float           # before all costs and slippage, both sides
    costs: float               # fees, both sides, attributable to the units sold
    slippage: float            # slippage, both sides, attributable to the units sold
    exit_reason: str

    @property
    def net_pnl(self) -> float:
        return self.proceeds_net - self.cost_basis


@dataclass
class Portfolio:
    cash: float
    positions: dict = field(default_factory=dict)
    # Fees and slippage paid on the buys of each open position (to attribute on exit).
    entry_costs: dict = field(default_factory=dict)

    def invested(self) -> float:
        return sum(p.value for p in self.positions.values())

    def equity(self) -> float:
        return self.cash + self.invested()

    def unrealised_pnl(self) -> float:
        return sum(p.value - p.cost_basis for p in self.positions.values())
