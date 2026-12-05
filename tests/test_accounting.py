"""Phase 2.1 accounting audit on SYNTHETIC bars (tests/backtest_synthetic.py; not NSE data).

Cash, holdings, average cost, realised/unrealised P&L, the trade-level ledger, the engine's
accounting invariants, and corporate-action accounting (splits, bonuses, same-date actions,
dividend entitlement under the total-return convention). Expected values are worked by hand
in the comments.

Factor convention of the synthetic data: adj = raw x factor, factor 1 from the ex-date on.
"""
import math

import pytest
from backtest_synthetic import SESSIONS, flat, make_data
from test_backtest_engine import Script

from aura.backtesting import orders as R
from aura.backtesting.engine import AccountingError, Engine
from aura.backtesting.execution import ExecutionModel
from aura.backtesting.portfolio import PortfolioConstraints
from aura.costs.india_equity import CostModel

D0, D1, D2, D3, D4 = SESSIONS


def run(bars, plan, costs=False, factors=None, engine_cls=Engine, constraints=None):
    eng = engine_cls(constraints or PortfolioConstraints(), CostModel(enabled=costs), ExecutionModel(0.0))
    return eng.run(make_data(bars, factors=factors), Script(plan))


def bar(p):
    return (p, p, p, p)


# ---------------------------------------------------------------------------------- cash and holdings
def test_ledger_reconciles_cash_holdings_and_realised_pnl_with_costs():
    r = run({1: flat(100.0)}, {D0: [("buy", 1, 9000)], D2: [("sell", 1, 1 / 3)]}, costs=True)
    f = r.fills
    buy, part, last = f.iloc[0], f.iloc[1], f.iloc[2]
    # Buy 90 at 100 on D1: cash 100,000 - 9,000 - fees.
    assert (buy["quantity"], buy["shares_after"]) == (90, pytest.approx(90))
    assert buy["cash_after"] == pytest.approx(100_000 - 9000 - buy["fees_total"])
    assert buy["requested"] == "9000.00"
    # Sell a third on D3: 30 whole shares; 60 remain.
    assert (part["quantity"], part["shares_after"]) == (pytest.approx(30), pytest.approx(60))
    basis_per_share = (9000 + buy["fees_total"]) / 90
    assert part["realised_pnl"] == pytest.approx(30 * 100 - part["fees_total"] - 30 * basis_per_share)
    assert part["cash_after"] == pytest.approx(buy["cash_after"] + 3000 - part["fees_total"])
    # Range end sells the remaining 60 at D4's close; the run ends in cash.
    assert (last["quantity"], last["shares_after"]) == (pytest.approx(60), 0.0)
    eq = r.equity.iloc[-1]
    assert eq["cash"] == pytest.approx(last["cash_after"]) and eq["invested"] == 0
    assert eq["equity"] - 100_000 == pytest.approx(f["realised_pnl"].sum())
    assert eq["realised_pnl"] == pytest.approx(f["realised_pnl"].sum()) and eq["unrealised_pnl"] == 0


def test_partial_sales_are_whole_shares_and_under_one_share_is_rejected():
    r = run({1: flat(1000.0)}, {D0: [("buy", 1, 3500)], D1: [("sell", 1, 0.2)], D2: [("sell", 1, 0.5)]})
    buy = r.fills.iloc[0]
    assert buy["quantity"] == 3
    rej = r.rejections[r.rejections["reason"] == R.BELOW_ONE_SHARE]
    assert len(rej) == 1 and rej.iloc[0]["trade_date"] == D2          # 0.2 x 3 = 0.6 share: refused
    sells = r.fills[r.fills["side"] == "sell"]
    assert sells.iloc[0]["quantity"] == 1 and sells.iloc[0]["trade_date"] == D3   # floor(0.5 x 3) = 1
    assert sells.iloc[1]["quantity"] == pytest.approx(2)                 # range end: the rest
    assert all(abs(q - round(q)) < 1e-9 for q in sells["quantity"])


def test_unrealised_then_realised_pnl_and_average_cost_over_two_buys():
    bars = {1: [bar(100), bar(100), bar(110), bar(120), bar(120)]}
    # Buy 50 at 100 (D1), add 50 at 110 (D2): average cost 105. Sell half at 120 (D3 open).
    # (Position limit raised to 20% so the add is not capped by the 10% default.)
    r = run(bars, {D0: [("buy", 1, 5000)], D1: [("buy", 1, 5500, None, True)], D2: [("sell", 1, 0.5)]},
            constraints=PortfolioConstraints(max_position_fraction=0.2))
    e = r.equity.set_index("trade_date")
    assert e.loc[D1, "unrealised_pnl"] == pytest.approx(0)               # 50 x (100 - 100)
    assert e.loc[D2, "unrealised_pnl"] == pytest.approx(50 * 10)          # 50 x (110-100) + 50 x 0
    sell = r.fills.iloc[2]
    assert sell["quantity"] == pytest.approx(50) and sell["realised_pnl"] == pytest.approx(50 * (120 - 105))
    assert e.loc[D3, "unrealised_pnl"] == pytest.approx(50 * (120 - 105))
    assert e.loc[D3, "realised_pnl"] == pytest.approx(750)
    assert e.loc[D4, "equity"] - 100_000 == pytest.approx(1500)


def test_insufficient_cash_and_holdings_are_refused_never_negative():
    r = run({1: flat(100.0), 2: flat(100.0)}, {D0: [("sell", 2)]})
    assert r.rejections.iloc[0]["reason"] == R.NOT_HELD
    c = PortfolioConstraints(initial_capital=1000, max_position_fraction=1.0, max_invested_fraction=1.0)
    eng = Engine(c, CostModel(), ExecutionModel(0.0))
    res = eng.run(make_data({1: flat(1000.0)}), Script({D0: [("buy", 1, 1000)]}))
    # One share costs 1,000 + charges > 1,000 cash: refused, cash unchanged.
    assert res.rejections.iloc[0]["reason"] == R.INSUFFICIENT_CASH and res.equity["cash"].min() == 1000


def test_same_day_sells_of_one_scrip_bill_dp_once_and_round_stt_on_the_day_total():
    # Sell half at D4's open, the rest at D4's close (range end): one DP charge, STT rounded once.
    r = run({1: flat(1234.5)}, {D0: [("buy", 1, 9000)], D3: [("sell", 1, 0.5)]}, costs=True)
    s = r.fills[r.fills["side"] == "sell"]
    assert len(s) == 2 and set(s["trade_date"]) == {D4}
    assert list(s["dp_charges"]) == [13.5, 0.0]          # zerodha_retail DP before Oct 2024 (sessions: Jul 2024)
    day_value = s["traded_value"].sum()
    assert s["stt"].sum() == math.floor(day_value * 0.001 + 0.5)


# ------------------------------------------------------------------------------------- invariants
class LeakyEngine(Engine):
    """Credits one rupee too many on every sale: must be caught."""

    def _sell(self, mkt, pf, *a, **k):
        before = len(a[4])
        super()._sell(mkt, pf, *a, **k)
        if len(a[4]) > before:
            pf.cash += 1.0


class DoubleFeeEngine(Engine):
    """Charges buy fees twice: must be caught."""

    def _buy(self, mkt, pf, o, i, prev_equity, fills, rejections, day):
        before = len(fills)
        super()._buy(mkt, pf, o, i, prev_equity, fills, rejections, day)
        if len(fills) > before:
            pf.cash -= fills[-1].costs.total


class PhantomUnitsEngine(Engine):
    """Adds units without a fill (shares from nowhere): must be caught."""

    def _buy(self, mkt, pf, o, i, prev_equity, fills, rejections, day):
        super()._buy(mkt, pf, o, i, prev_equity, fills, rejections, day)
        for p in pf.positions.values():
            p.units += 1


@pytest.mark.parametrize("cls, match", [(LeakyEngine, "cash"), (DoubleFeeEngine, "cash"),
                                        (PhantomUnitsEngine, "units")])
def test_accounting_invariants_fail_immediately_on_a_broken_ledger(cls, match):
    with pytest.raises(AccountingError, match=match):
        run({1: flat(100.0)}, {D0: [("buy", 1, 9000)], D1: [("sell", 1)]}, costs=True, engine_cls=cls)


# ------------------------------------------------------------------------------ corporate actions
def test_buy_before_a_split_and_sell_after_it():
    # 1:2 split, ex-date D3: raw 200 -> 100; factor 0.5 before.
    bars = {1: [bar(200)] * 3 + [bar(100)] * 2}
    r = run(bars, {D0: [("buy", 1, 10_000)], D3: [("sell", 1)]}, factors={1: [0.5, 0.5, 0.5, 1, 1]})
    b, s = r.fills.iloc[0], r.fills.iloc[1]
    assert (b["quantity"], b["shares_after"]) == (50, pytest.approx(50))
    assert (s["trade_date"], s["quantity"], s["traded_value"]) == (D4, pytest.approx(100), pytest.approx(10_000))
    assert r.equity["equity"].round(6).nunique() == 1


def test_buy_before_a_bonus_and_sell_after_it():
    # 4:1 bonus (4 new shares per share held), ex-date D2: x5 shares, raw 500 -> 100, factor 0.2.
    bars = {1: [bar(500)] * 2 + [bar(100)] * 3}
    r = run(bars, {D0: [("buy", 1, 10_000)], D2: [("sell", 1)]}, factors={1: [0.2, 0.2, 1, 1, 1]})
    assert r.fills.iloc[0]["quantity"] == 20 and r.fills.iloc[1]["quantity"] == pytest.approx(100)
    assert r.fills.iloc[1]["traded_value"] == pytest.approx(10_000)


def test_buy_after_a_corporate_action_uses_post_action_shares():
    bars = {1: [bar(200)] * 3 + [bar(100)] * 2}
    r = run(bars, {D3: [("buy", 1, 10_000)]}, factors={1: [0.5, 0.5, 0.5, 1, 1]})
    b, s = r.fills.iloc[0], r.fills.iloc[1]
    assert (b["trade_date"], b["quantity"], s["quantity"]) == (D4, 100, pytest.approx(100))


def test_partial_sale_before_a_later_split():
    bars = {1: [bar(200)] * 3 + [bar(100)] * 2}
    r = run(bars, {D0: [("buy", 1, 10_000)], D1: [("sell", 1, 0.5)]}, factors={1: [0.5, 0.5, 0.5, 1, 1]})
    b, part, rest = r.fills.iloc[0], r.fills.iloc[1], r.fills.iloc[2]
    assert (b["quantity"], part["quantity"], part["shares_after"]) == (50, pytest.approx(25), pytest.approx(25))
    assert part["trade_date"] == D2 and part["traded_value"] == pytest.approx(5000)  # before the split
    assert rest["quantity"] == pytest.approx(50)                                       # 25 became 50
    assert r.equity["cash"].iloc[-1] == pytest.approx(100_000)


def test_split_and_bonus_on_the_same_date():
    # 1:2 split and 1:1 bonus on D3: x4 shares, raw 400 -> 100, factor 0.25.
    bars = {1: [bar(400)] * 3 + [bar(100)] * 2}
    r = run(bars, {D0: [("buy", 1, 10_000)], D3: [("sell", 1)]}, factors={1: [0.25] * 3 + [1, 1]})
    assert r.fills.iloc[0]["quantity"] == 25 and r.fills.iloc[1]["quantity"] == pytest.approx(100)


DIV_EX_D2 = {1: [bar(100), bar(100), bar(95), bar(95), bar(95)]}   # Rs 5 dividend, ex-date D2
DIV_FACTOR_D2 = {1: [0.95, 0.95, 1, 1, 1]}                          # 1 - 5/100 before the ex-date


def test_dividend_held_through_the_ex_date_counts_once_as_reinvestment():
    r = run(DIV_EX_D2, {D0: [("buy", 1, 10_000)]}, factors=DIV_FACTOR_D2)
    b, s = r.fills.iloc[0], r.fills.iloc[1]
    assert b["quantity"] == 100
    # 100 shares x 95 + Rs 500 dividend = 10,000: the dividend is in the sale as 500/95 = 5.263
    # extra (fractional) shares, and never also credited to cash (no double count).
    assert s["quantity"] == pytest.approx(100 * 100 / 95) and s["traded_value"] == pytest.approx(10_000)
    assert r.equity["cash"].iloc[-1] == pytest.approx(100_000)          # not 100,500
    assert r.equity["equity"].round(6).nunique() == 1


def test_sale_on_the_ex_date_keeps_the_dividend():
    # Under T+1 the record date is the ex-date: a holder who sells on the ex-date is entitled.
    r = run(DIV_EX_D2, {D0: [("buy", 1, 10_000)], D1: [("sell", 1)]}, factors=DIV_FACTOR_D2)
    s = r.fills.iloc[1]
    assert s["trade_date"] == D2 and s["traded_value"] == pytest.approx(10_000)   # 9,500 + 500


def test_sale_before_the_ex_date_gets_no_dividend_and_buy_on_ex_date_gets_none():
    bars = {1: [bar(100), bar(100), bar(100), bar(95), bar(95)]}   # ex-date D3
    r = run(bars, {D0: [("buy", 1, 10_000)], D1: [("sell", 1)]}, factors={1: [0.95, 0.95, 0.95, 1, 1]})
    s = r.fills.iloc[1]
    assert s["trade_date"] == D2 and s["quantity"] == pytest.approx(100) and s["traded_value"] == pytest.approx(10_000)
    r2 = run(bars, {D2: [("buy", 1, 9500)]}, factors={1: [0.95, 0.95, 0.95, 1, 1]})
    b2, s2 = r2.fills.iloc[0], r2.fills.iloc[1]
    assert b2["trade_date"] == D3 and s2["quantity"] == pytest.approx(b2["quantity"])  # no entitlement


def test_runs_report_sessions_whose_buys_needed_same_day_sale_proceeds():
    c = PortfolioConstraints(initial_capital=10_000, max_position_fraction=1.0, max_invested_fraction=1.0)
    bars = {1: flat(100.0), 2: flat(100.0)}
    # Sell S1 and buy S2 for 9,000 at D2's open: only ~1,000 cash before the sale.
    tight = run(bars, {D0: [("buy", 1, 9000)], D1: [("sell", 1), ("buy", 2, 9000)]}, constraints=c)
    assert tight.metrics["sessions_using_same_day_sale_proceeds"] == 1
    # Same orders with ample cash: the sale proceeds are not needed.
    ample = run(bars, {D0: [("buy", 1, 9000)], D1: [("sell", 1), ("buy", 2, 9000)]})
    assert ample.metrics["sessions_using_same_day_sale_proceeds"] == 0
