"""Daily event-driven backtest over one accepted range.

The engine takes a ``BacktestData`` (from ``aura.backtest_data.load_backtest_data``: the only
data source) and a strategy, and steps through the range's sessions. On each session T:

1. orders decided at the previous session's close fill at T's **open** (sells first, then
   buys), after checks: price on T, index member on T, limits, cash. Rejections are
   recorded with a reason;
2. stop-losses are checked against T's bar (gaps fill at the open);
3. positions are valued at T's close and the equity curve is recorded;
4. scheduled exits are placed: a held security whose index membership ends at the next
   session is sold at that session's open (its data ends there);
5. the strategy sees data **up to T's close only** (``Context``) and places orders for the
   next session.

On the last session every position is sold at the close, with costs and slippage, so each
range ends in cash. Ranges are never joined: each run starts from the initial capital.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from datetime import date

import numpy as np
import pandas as pd

from aura.backtesting import orders as R
from aura.backtesting.execution import ExecutionModel
from aura.backtesting.orders import Fill, Order, OrderBook, Rejection
from aura.backtesting.portfolio import (
    Portfolio,
    PortfolioConstraints,
    Position,
    TradeRecord,
)
from aura.backtesting.results import BacktestResult
from aura.costs.india_equity import CostModel

PANEL_FIELDS = ("adj_open", "adj_high", "adj_low", "adj_close", "open", "high", "low", "close", "adj_volume",
                "turnover")


class MarketData:
    """Wide (session x security) panels built once from the gateway's output. Strategies
    never see this object; they get ``Context`` views sliced to the current session."""

    def __init__(self, data):
        self.data = data
        self.sessions: list[date] = sorted(set(data.members["trade_date"]))
        p = data.prices
        self.panels = {f: p.pivot(index="trade_date", columns="security_id", values=f)
                       .reindex(self.sessions).astype(float) for f in PANEL_FIELDS}
        m = data.members
        self.members = {d: set(g["security_id"]) for d, g in m.groupby("trade_date")}
        self.symbols = dict(zip(m["security_id"], m["symbol"]))
        self.last_member_session = m.groupby("security_id")["trade_date"].max().to_dict()
        self.index = data.index_levels.set_index("trade_date").reindex(self.sessions).astype(float)
        cols = self.panels["adj_close"].columns
        self.member_panel = pd.DataFrame([[s in self.members.get(d, ()) for s in cols] for d in self.sessions],
                                         index=self.sessions, columns=cols)

    def bar(self, sid: int, i: int) -> dict | None:
        row = {f: self.panels[f].iat[i, self.panels[f].columns.get_loc(sid)]
               for f in ("adj_open", "adj_high", "adj_low", "adj_close", "open", "close")} \
            if sid in self.panels["open"].columns else None
        if row is None or any(np.isnan(v) for v in row.values()):
            return None
        return row


@dataclass
class Context:
    """What a strategy can see at the close of session ``date``: nothing after it."""
    date: date
    session_index: int
    is_last_session: bool
    members: frozenset
    tradable: frozenset            # members with a price on this session
    cash: float
    equity: float
    positions: dict                # security_id -> Position (copies)
    constraints: PortfolioConstraints
    _market: MarketData = field(repr=False)
    _book: OrderBook = field(repr=False)
    # The next session's date: NSE publishes its trading calendar in advance.
    next_session: date | None = None
    _orders: list = field(default_factory=list, repr=False)

    def panel(self, name: str) -> pd.DataFrame:
        return self._market.panels[name].iloc[: self.session_index + 1]

    def index_levels(self) -> pd.DataFrame:
        return self._market.index.iloc[: self.session_index + 1]

    def member_panel(self) -> pd.DataFrame:
        """Session x security booleans: index member on that session (up to this session)."""
        return self._market.member_panel.iloc[: self.session_index + 1]

    def symbol(self, sid: int) -> str:
        return self._market.symbols.get(sid, str(sid))

    def buy(self, sid: int, value: float, stop_adj: float | None = None, reason: str = "",
            allow_add: bool = False) -> None:
        self._orders.append(self._book.new(created_on=self.date, security_id=sid, symbol=self.symbol(sid),
                                           side="buy", target_value=value, stop_adj=stop_adj, reason=reason,
                                           allow_add=allow_add))

    def sell(self, sid: int, fraction: float = 1.0, reason: str = "") -> None:
        self._orders.append(self._book.new(created_on=self.date, security_id=sid, symbol=self.symbol(sid),
                                           side="sell", sell_fraction=fraction, reason=reason))


class Engine:
    def __init__(self, constraints: PortfolioConstraints | None = None, costs: CostModel | None = None,
                 execution: ExecutionModel | None = None):
        self.constraints = constraints or PortfolioConstraints()
        self.costs = costs or CostModel()
        self.execution = execution or ExecutionModel()

    # ----------------------------------------------------------------------------------------
    def run(self, data, strategy) -> BacktestResult:
        from aura.backtest_data import BacktestData

        if not isinstance(data, BacktestData):
            raise TypeError("the engine only accepts data from aura.backtest_data.load_backtest_data")
        mkt = MarketData(data)
        c = self.constraints
        pf = Portfolio(cash=c.initial_capital)
        book = OrderBook()
        fills: list[Fill] = []
        rejections: list[Rejection] = []
        trades: list[TradeRecord] = []
        curve = []
        last_i = len(mkt.sessions) - 1
        prev_equity = c.initial_capital
        strategy.reset()

        for i, t in enumerate(mkt.sessions):
            sold_today: set = set()
            # 1. Fill the previous close's orders at this open: sells, then buys.
            pending, book.pending = book.pending, []
            for o in sorted(pending, key=lambda o: (o.side != "sell", o.id)):
                if o.side == "sell":
                    self._sell(mkt, pf, o, i, "open", sold_today, fills, rejections, trades)
                else:
                    self._buy(mkt, pf, o, i, prev_equity, fills, rejections)
            # 2. Stops, on this session's bar.
            for sid in sorted(pf.positions):
                pos = pf.positions[sid]
                bar = mkt.bar(sid, i)
                if pos.stop_adj is None or bar is None:
                    continue
                ref = self.execution.stop_reference(pos.stop_adj, bar["adj_open"], bar["adj_low"])
                if ref is not None:
                    o = book.new(created_on=t, security_id=sid, symbol=pos.symbol, side="sell", reason="stop_loss")
                    note = "gap below stop: filled at the open" if ref == bar["adj_open"] else ""
                    self._sell(mkt, pf, o, i, ref, sold_today, fills, rejections, trades, note=note)
            # 3. Value at the close.
            for sid, pos in pf.positions.items():
                bar = mkt.bar(sid, i)
                if bar is not None:
                    pos.last_adj_close = bar["adj_close"]
            if i == last_i:
                for sid in sorted(pf.positions):
                    o = book.new(created_on=t, security_id=sid, symbol=pf.positions[sid].symbol, side="sell",
                                 reason="range_end")
                    self._sell(mkt, pf, o, i, "close", sold_today, fills, rejections, trades)
            equity = pf.equity()
            curve.append({"trade_date": t, "cash": pf.cash, "invested": pf.invested(), "equity": equity,
                          "positions": len(pf.positions)})
            prev_equity = equity
            if i == last_i:
                break
            # 4. Scheduled exits: membership ends at the next session (data ends there).
            nxt = mkt.sessions[i + 1]
            new: list[Order] = []
            for sid in sorted(pf.positions):
                if mkt.last_member_session.get(sid) == nxt and nxt != mkt.sessions[-1]:
                    new.append(book.new(created_on=t, security_id=sid, symbol=pf.positions[sid].symbol,
                                        side="sell", reason="leaves_index"))
            # 5. Strategy, on data up to this close.
            ctx = Context(t, i, False, frozenset(mkt.members.get(t, ())),
                          frozenset(s for s in mkt.members.get(t, ()) if mkt.bar(s, i) is not None),
                          pf.cash, equity, {k: Position(**vars(v)) for k, v in pf.positions.items()}, c, mkt, book,
                          next_session=nxt)
            strategy.on_close(ctx)
            new.extend(ctx._orders)
            seen: set = set()
            for o in new:
                key = (o.security_id, o.side)
                if key in seen:
                    rejections.append(Rejection(o.id, nxt, o.security_id, o.symbol, o.side, R.DUPLICATE_ORDER))
                    continue
                seen.add(key)
                book.pending.append(o)
        return BacktestResult.build(strategy.name, data, mkt.sessions, curve, fills, rejections, trades,
                                    c, self.costs, self.execution)

    # ----------------------------------------------------------------------------------------
    def _buy(self, mkt, pf, o: Order, i, prev_equity, fills, rejections) -> None:
        t = mkt.sessions[i]

        def reject(reason, detail=""):
            rejections.append(Rejection(o.id, t, o.security_id, o.symbol, "buy", reason, detail))

        bar = mkt.bar(o.security_id, i)
        if bar is None:
            return reject(R.NOT_TRADABLE, "no price on the execution session")
        if o.security_id not in mkt.members.get(t, ()):
            return reject(R.NOT_A_MEMBER)
        if mkt.last_member_session.get(o.security_id) == t and t != mkt.sessions[-1]:
            return reject(R.LEAVES_INDEX)
        held = pf.positions.get(o.security_id)
        if held is not None and not o.allow_add:
            return reject(R.ALREADY_HELD)
        c = self.constraints
        room_position = c.max_position_fraction * prev_equity - (held.value if held else 0.0)
        room_invested = c.max_invested_fraction * prev_equity - pf.invested()
        if room_position <= 0:
            return reject(R.POSITION_LIMIT)
        if room_invested <= 0:
            return reject(R.EXPOSURE_LIMIT)
        value = min(o.target_value, room_position, room_invested)
        price = self.execution.buy_price(bar["open"])
        qty = math.floor(value / price)
        cost = self.costs.cost("buy", qty * price, t)
        while qty > 0 and qty * price + cost.total > pf.cash:
            qty = min(qty - 1, math.floor((pf.cash - cost.total) / price))
            cost = self.costs.cost("buy", max(qty, 0) * price, t)
        if qty <= 0:
            if math.floor(value / price) > 0:
                return reject(R.INSUFFICIENT_CASH, f"cash {pf.cash:.2f}")
            return reject(R.BELOW_ONE_SHARE, f"value {value:.2f} < price {price:.2f}")
        traded = qty * price
        units = qty * bar["open"] / bar["adj_open"]
        slip = qty * (price - bar["open"])
        pf.cash -= traded + cost.total
        if held is None:
            held = Position(o.security_id, o.symbol, 0.0, 0.0, t, i, o.stop_adj, bar["adj_close"])
            pf.positions[o.security_id] = held
            pf.entry_costs[o.security_id] = {"fees": 0.0, "slippage": 0.0, "ref_basis": 0.0}
        held.units += units
        held.cost_basis += traded + cost.total
        held.last_adj_close = bar["adj_open"]
        if o.stop_adj is not None:
            held.stop_adj = o.stop_adj
        ec = pf.entry_costs[o.security_id]
        ec["fees"] += cost.total
        ec["slippage"] += slip
        ec["ref_basis"] += qty * bar["open"]
        note = f"reduced from {o.target_value:.2f} by limits" if value < o.target_value - 1e-9 else ""
        fills.append(Fill(o.id, t, o.security_id, o.symbol, "buy", qty, bar["open"], price, traded, slip, cost,
                          o.reason, units, note))

    def _sell(self, mkt, pf, o: Order, i, at, sold_today, fills, rejections, trades, note="") -> None:
        """Sell at ``at``: "open", "close", or a reference price on the adjusted scale (stop)."""
        t = mkt.sessions[i]
        pos = pf.positions.get(o.security_id)
        if pos is None:
            rejections.append(Rejection(o.id, t, o.security_id, o.symbol, "sell", R.NOT_HELD))
            return
        bar = mkt.bar(o.security_id, i)
        if bar is None:
            rejections.append(Rejection(o.id, t, o.security_id, o.symbol, "sell", R.NOT_TRADABLE,
                                        "no price on the execution session; position kept"))
            return
        ratio = bar["open"] / bar["adj_open"]           # raw per adjusted unit, constant within a session
        if at == "open":
            ref_adj = bar["adj_open"]
        elif at == "close":
            ref_adj = bar["adj_close"]
        else:
            ref_adj = float(at)
        frac = o.sell_fraction
        units = pos.units * frac
        qty = units / ratio                              # shares: a buy holds qty * ratio units
                                                         # (fractional only through reinvested dividends)
        ref = ref_adj * ratio
        price = self.execution.sell_price(ref)
        traded = qty * price
        cost = self.costs.cost("sell", traded, t, first_sell_of_scrip_today=o.security_id not in sold_today)
        sold_today.add(o.security_id)
        slip = qty * (ref - price)
        proceeds = traded - cost.total
        pf.cash += proceeds
        ec = pf.entry_costs[o.security_id]
        basis = pos.cost_basis * frac
        trades.append(TradeRecord(
            o.security_id, pos.symbol, pos.entry_date, t, i - pos.entry_session, frac, proceeds, basis,
            gross_pnl=qty * ref - ec["ref_basis"] * frac, costs=ec["fees"] * frac + cost.total,
            slippage=ec["slippage"] * frac + slip, exit_reason=o.reason))
        fills.append(Fill(o.id, t, o.security_id, o.symbol, "sell", qty, ref, price, traded, slip, cost,
                          o.reason, -units, note))
        if frac >= 1.0 - 1e-12:
            del pf.positions[o.security_id]
            del pf.entry_costs[o.security_id]
        else:
            pos.units -= units
            pos.cost_basis -= basis
            for k in ec:
                ec[k] *= 1 - frac
