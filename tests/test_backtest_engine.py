"""Backtest engine on SYNTHETIC bars (tests/backtest_synthetic.py): exact arithmetic checks."""
import math
from datetime import date

import pytest
from backtest_synthetic import SESSIONS, flat, make_data

from aura.backtesting import orders as R
from aura.backtesting.engine import Engine
from aura.backtesting.execution import ExecutionModel
from aura.backtesting.portfolio import PortfolioConstraints
from aura.costs.india_equity import CostModel
from aura.strategies.base import CashOnly, Strategy

D0, D1, D2, D3, D4 = SESSIONS


class Script(Strategy):
    """Places the given orders at the given closes; records what it could see."""

    name = "script"

    def __init__(self, plan):
        self.plan, self.seen = plan, []

    def reset(self):
        self.seen = []

    def on_close(self, ctx):
        self.seen.append((ctx.date, ctx.panel("adj_close").index.max(), len(ctx.panel("adj_close"))))
        for action in self.plan.get(ctx.date, []):
            kind, sid, *rest = action
            if kind == "buy":
                ctx.buy(sid, rest[0], stop_adj=rest[1] if len(rest) > 1 else None, allow_add=len(rest) > 2)
            else:
                ctx.sell(sid, rest[0] if rest else 1.0)


def run(bars, plan, costs=True, slippage=0.0, constraints=None, **kw):
    eng = Engine(constraints or PortfolioConstraints(), CostModel(enabled=costs), ExecutionModel(slippage))
    return eng.run(make_data(bars, **kw), Script(plan))


def test_signal_at_close_fills_at_next_open_with_slippage_never_at_the_signal_close():
    bars = {1: [(100, 101, 99, 100), (110, 112, 108, 111), (111, 111, 111, 111), (111, 111, 111, 111),
                (111, 111, 111, 111)]}
    r = run(bars, {D0: [("buy", 1, 5000)]}, costs=False, slippage=10)
    f = r.fills.iloc[0]
    assert f["trade_date"] == D1 and f["reference_price"] == 110 and f["fill_price"] == pytest.approx(110.11)
    assert f["quantity"] == math.floor(5000 / 110.11)


def test_cash_and_position_accounting_with_costs():
    bars = {1: [(100, 100, 100, 100), (100, 100, 100, 100), (120, 120, 120, 120), (120, 120, 120, 120),
                (120, 120, 120, 120)]}
    r = run(bars, {D0: [("buy", 1, 9000)], D2: [("sell", 1)]})
    buy, sell = r.fills.iloc[0], r.fills.iloc[1]
    assert buy["quantity"] == 90 and sell["trade_date"] == D3 and sell["quantity"] == pytest.approx(90)
    cash = 100_000 - 9000 - buy["fees_total"] + 90 * 120 - sell["fees_total"]
    assert r.equity["cash"].iloc[-1] == pytest.approx(cash) and r.equity["invested"].iloc[-1] == 0
    t = r.trades.iloc[0]
    assert t["gross_pnl"] == pytest.approx(1800) and t["net_pnl"] == pytest.approx(1800 - buy["fees_total"] - sell["fees_total"])
    # Equity on D2 marks the position at the close: cash + 90 x 120.
    assert r.equity.loc[2, "equity"] == pytest.approx(100_000 - 9000 - buy["fees_total"] + 90 * 120)


def test_position_and_exposure_limits():
    bars = {s: flat() for s in range(1, 9)}
    r = run(bars, {D0: [("buy", 1, 50_000)] + [("buy", s, 10_000) for s in range(2, 9)]}, costs=False)
    buys = r.fills[r.fills["side"] == "buy"].set_index("security_id")
    q = buys["quantity"]
    assert q[1] == 100  # 10% of 100,000 at 100: target 50,000 cut to 10,000
    assert "reduced" in buys.loc[1, "note"]
    assert q.sum() * 100 == pytest.approx(60_000)  # 60% invested at most
    rej = r.rejections.set_index("security_id")["reason"]
    assert set(rej) == {R.EXPOSURE_LIMIT} and set(rej.index) == {7, 8}


def test_insufficient_cash_and_below_one_share():
    c = PortfolioConstraints(initial_capital=1000, max_position_fraction=1.0, max_invested_fraction=1.0)
    bars = {1: flat(2000.0), 2: flat(400.0)}
    r = run(bars, {D0: [("buy", 1, 900), ("buy", 2, 1000)]}, constraints=c)
    rej = r.rejections.set_index("security_id")["reason"]
    assert rej[1] == R.BELOW_ONE_SHARE
    assert r.fills[r.fills["side"] == "buy"].set_index("security_id").loc[2, "quantity"] == 2  # 3 + costs > cash
    c2 = PortfolioConstraints(initial_capital=1000, max_position_fraction=1.0, max_invested_fraction=1.0)
    r2 = run({1: flat(999.0)}, {D0: [("buy", 1, 1000)]}, constraints=c2)
    assert r2.rejections["reason"].tolist() == [R.INSUFFICIENT_CASH]


def test_duplicate_orders_held_positions_and_short_sales_are_rejected():
    r = run({1: flat()}, {D0: [("buy", 1, 1000), ("buy", 1, 1000), ("sell", 2)], D1: [("buy", 1, 1000)]})
    reasons = sorted(r.rejections["reason"])
    assert reasons == sorted([R.DUPLICATE_ORDER, R.NOT_HELD, R.ALREADY_HELD])
    assert len(r.fills[r.fills["side"] == "buy"]) == 1


def test_untradable_and_non_member_orders_are_rejected_and_missing_prices_keep_the_position():
    bars = {1: [None, None, (50, 50, 50, 50), (50, 50, 50, 50), (50, 50, 50, 50)],  # not listed yet
            2: flat(), 3: [(100, 100, 100, 100), (100, 100, 100, 100), None, (90, 90, 90, 90), (90, 90, 90, 90)]}
    members = {d: {1, 2, 3} for d in SESSIONS}
    members[D1] = {1, 3}
    r = run(bars, {D0: [("buy", 1, 1000), ("buy", 2, 1000), ("buy", 3, 1000)], D1: [("sell", 3)]},
            members=members)
    rej = r.rejections.set_index("security_id")["reason"]
    assert rej[1] == R.NOT_TRADABLE and rej[2] == R.NOT_A_MEMBER
    assert rej[3] == R.NOT_TRADABLE  # sell on D2 with no price: position kept
    # Valued at its last close while it has no price.
    units = r.fills[(r.fills["side"] == "buy") & (r.fills["security_id"] == 3)]["units"].iloc[0]
    assert r.equity.loc[2, "invested"] == pytest.approx(units * 100)


def test_engine_steps_through_sessions_only_including_special_sessions():
    r = run({1: flat()}, {D2: [("buy", 1, 1000)]})
    assert list(r.equity["trade_date"]) == SESSIONS
    assert r.fills.iloc[0]["trade_date"] == D3 == date(2024, 7, 6)  # the Saturday session, not 07-05


def test_stop_loss_gap_fills_at_the_open_and_intraday_hit_fills_at_the_stop():
    gap = {1: [(100, 100, 100, 100), (100, 101, 99, 100), (90, 92, 88, 91), (91, 91, 91, 91), (91, 91, 91, 91)]}
    r = run(gap, {D0: [("buy", 1, 5000, 95.0)]}, costs=False, slippage=10)
    stop = r.fills[r.fills["reason"] == "stop_loss"].iloc[0]
    assert stop["trade_date"] == D2 and stop["reference_price"] == 90 and "gap" in stop["note"]
    assert stop["fill_price"] == pytest.approx(90 * 0.999)
    hit = {1: [(100, 100, 100, 100), (100, 101, 94, 99), (99, 99, 99, 99), (99, 99, 99, 99), (99, 99, 99, 99)]}
    r = run(hit, {D0: [("buy", 1, 5000, 95.0)]}, costs=False)
    stop = r.fills[r.fills["reason"] == "stop_loss"].iloc[0]
    assert stop["trade_date"] == D1 and stop["reference_price"] == 95  # same session as the entry


def test_membership_change_forces_exit_and_blocks_buys_on_the_last_member_session():
    members = {D0: {1, 2}, D1: {1, 2}, D2: {1, 2}, D3: {2}, D4: {2}}
    r = run({1: [(100, 100, 100, 100)] * 3 + [None, None], 2: flat()},
            {D0: [("buy", 1, 1000)], D1: [("buy", 2, 1000)]}, members=members)
    exit_ = r.fills[(r.fills["security_id"] == 1) & (r.fills["side"] == "sell")].iloc[0]
    assert exit_["trade_date"] == D2 and exit_["reason"] == "leaves_index"
    r2 = run({1: [(100, 100, 100, 100)] * 3 + [None, None], 2: flat()}, {D1: [("buy", 1, 1000)]}, members=members)
    assert r2.rejections["reason"].tolist() == [R.LEAVES_INDEX]


def test_strategy_never_sees_data_after_the_current_close():
    s = Script({})
    Engine(costs=CostModel(enabled=False)).run(make_data({1: flat(), 2: flat()}), s)
    assert all(last == d for d, last, _ in s.seen)
    assert [n for _, _, n in s.seen] == [1, 2, 3, 4]  # no strategy call on the last session


def test_decisions_are_unchanged_when_future_data_is_removed():
    bars = {1: [(100, 100, 100, 100), (101, 101, 101, 101), (95, 95, 95, 95), (120, 120, 120, 120),
                (80, 80, 80, 80)]}

    class Momentum(Strategy):
        name = "momentum"

        def on_close(self, ctx):
            c = ctx.panel("adj_close")[1]
            if len(c) > 1 and c.iloc[-1] > c.iloc[-2] and 1 not in ctx.positions:
                ctx.buy(1, 1000)

    full = Engine().run(make_data(bars), Momentum())
    cut = Engine().run(make_data({1: bars[1][:4]}, sessions=SESSIONS[:4]), Momentum())
    keep = full.fills[full.fills["trade_date"] < D3]
    assert keep[["trade_date", "side", "quantity"]].equals(cut.fills[cut.fills["trade_date"] < D3][["trade_date", "side", "quantity"]])


def test_reproducible_and_ranges_end_in_cash():
    bars = {1: flat(), 2: [(100, 100, 100, 100), (100, 100, 100, 100), (110, 110, 110, 110), (110, 110, 110, 110),
                           (105, 106, 104, 105)]}
    plan = {D0: [("buy", 1, 5000), ("buy", 2, 5000)]}
    a, b = run(bars, plan), run(bars, plan)
    assert a.fingerprint() == b.fingerprint()
    assert a.equity["invested"].iloc[-1] == 0 and a.equity["positions"].iloc[-1] == 0
    end = a.fills[a.fills["reason"] == "range_end"]
    assert set(end["security_id"]) == {1, 2} and (end["reference_price"] == [100, 105]).all()


def test_gross_run_has_no_fees_or_slippage():
    r = run({1: flat()}, {D0: [("buy", 1, 5000)]}, costs=False, slippage=0)
    assert r.metrics["fees_total"] == 0 and r.metrics["slippage_total"] == 0
    assert r.metrics["total_return"] == pytest.approx(0)


def test_holding_through_a_split_keeps_value_continuous():
    # 1:2 split before D2: raw halves, adjusted (factor 0.5 before) is continuous.
    bars = {1: [(200, 200, 200, 200), (200, 200, 200, 200), (100, 100, 100, 100), (100, 100, 100, 100),
                (100, 100, 100, 100)]}
    r = run(bars, {D0: [("buy", 1, 10_000)]}, costs=False, factors={1: [0.5, 0.5, 1, 1, 1]})
    assert r.equity["equity"].round(6).nunique() == 1  # no fake crash at the split
    assert r.fills.iloc[-1]["quantity"] == pytest.approx(100)  # 50 shares became 100


def test_selling_before_a_later_adjustment_event_sells_the_shares_bought():
    # Regression: a bonus/split later in the range makes adjusted != raw on the trade days.
    # A sale before the event must return the shares actually held (not shares x ratio^2).
    bars = {1: [(200, 200, 200, 200)] * 3 + [(100, 100, 100, 100)] * 2}
    r = run(bars, {D0: [("buy", 1, 10_000)], D1: [("sell", 1)]}, costs=False, factors={1: [0.5, 0.5, 0.5, 1, 1]})
    buy, sell = r.fills.iloc[0], r.fills.iloc[1]
    assert sell["trade_date"] == D2 and sell["quantity"] == pytest.approx(buy["quantity"]) == 50
    assert sell["reference_price"] == pytest.approx(200) and sell["traded_value"] == pytest.approx(10_000)
    assert r.equity["equity"].round(6).nunique() == 1 and r.equity["cash"].iloc[-1] == pytest.approx(100_000)


def test_cash_only_benchmark_and_engine_refuses_other_data():
    r = Engine().run(make_data({1: flat()}), CashOnly())
    assert r.metrics["total_return"] == 0 and r.metrics["trades"] == 0
    with pytest.raises(TypeError, match="load_backtest_data"):
        Engine().run({"prices": None}, CashOnly())
