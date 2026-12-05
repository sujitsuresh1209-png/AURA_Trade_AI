"""Phase 2.1: the package cost model against the independent reference (tests/cost_reference.py).

The ten required worked examples, each also hand-checked in a comment, then a sweep of many
values and dates. Inputs are SYNTHETIC rupee amounts (no market data).
"""
from datetime import date, timedelta
from decimal import Decimal

import cost_reference as ref
import numpy as np
import pytest

from aura.costs.india_equity import CostModel

D = date(2025, 6, 2)
COMPONENTS = ("brokerage", "stt", "exchange_txn", "ipft", "sebi_fee", "stamp_duty", "dp_charges", "gst")


def model(side, value, d=D, broker="zerodha_retail", prior=0.0, dp_billed=False):
    c = CostModel(broker=broker).cost(side, value, d, prior_value_today=prior, dp_charged_today=dp_billed)
    return {k: getattr(c, k) for k in COMPONENTS} | {"total": c.total}


def agree(side, value, d=D, broker="zerodha_retail", prior=0.0, dp_billed=False):
    m = model(side, value, d, broker, prior, dp_billed)
    r = ref.charges(side, value, d, broker, prior, dp_billed).as_floats()
    assert m == pytest.approx(r, abs=1e-9), (side, value, d, broker, m, r)
    return m


# 1. Rs 5,000 buy, 2025-06-02, zerodha_retail.
#    STT 0.1% = 5.00 (rounded to the rupee: 5); NSE 297/crore = 0.1485 -> 0.15; IPFT 10/crore = 0.005
#    -> 0.01 (half-up); SEBI 10/crore = 0.005 -> 0.01; stamp 0.015% = 0.75; GST 18% x (0.15+0.01+0.01)
#    = 0.0306 -> 0.03. Total 5.95; cash -5,005.95.
def test_example_1_buy_5000():
    m = agree("buy", 5000)
    assert (m["stt"], m["exchange_txn"], m["ipft"], m["sebi_fee"], m["stamp_duty"], m["gst"]) == \
        (5.0, 0.15, 0.01, 0.01, 0.75, 0.03)
    assert m["total"] == 5.95


# 2. Rs 10,000 buy: STT 10; NSE 0.297 -> 0.30; IPFT 0.01; SEBI 0.01; stamp 1.50; GST 18% x 0.32 =
#    0.0576 -> 0.06. Total 11.88; cash -10,011.88.
def test_example_2_buy_10000():
    m = agree("buy", 10_000)
    assert m["total"] == 11.88 and m["stamp_duty"] == 1.5 and m["gst"] == 0.06


# 3. Rs 10,000 sell (first sell of the scrip that day): STT 10; NSE 0.30; IPFT 0.01; SEBI 0.01;
#    no stamp; DP 13.00; GST 18% x (0.30+0.01+0.01+13) = 2.3976 -> 2.40. Total 25.72; cash +9,974.28.
def test_example_3_sell_10000():
    m = agree("sell", 10_000)
    assert (m["stamp_duty"], m["dp_charges"], m["gst"], m["total"]) == (0.0, 13.0, 2.4, 25.72)


# 4. Rs 50,000 buy then sell: buy STT 50, NSE 1.485 -> 1.49, IPFT 0.05, SEBI 0.05, stamp 7.50,
#    GST 18% x 1.59 = 0.2862 -> 0.29: 59.38. Sell: STT 50, 1.49, 0.05, 0.05, DP 13, GST 18% x 14.59 =
#    2.6262 -> 2.63: 67.22. Round trip 126.60 (0.253%).
def test_example_4_buy_and_sell_50000():
    b, s = agree("buy", 50_000), agree("sell", 50_000)
    assert (b["total"], s["total"]) == (59.38, 67.22)


# 5. Two buy fills of the same scrip on one day, Rs 12,600 each. STT is billed on the day's total
#    (25,200 x 0.1% = 25.20 -> 25), not per fill (12.60 -> 13 twice = 26): the first fill pays 13,
#    the second 25 - 13 = 12.
def test_example_5_multiple_fills_same_security_round_stt_once_per_day():
    first = agree("buy", 12_600)
    second = agree("buy", 12_600, prior=12_600)
    assert (first["stt"], second["stt"]) == (13.0, 12.0)


# 6. Two sell fills of the same scrip on one day: the DP charge is billed once.
def test_example_6_multiple_sells_same_day_bill_dp_once():
    first = agree("sell", 6_000)
    second = agree("sell", 4_000, prior=6_000, dp_billed=True)
    assert (first["dp_charges"], second["dp_charges"]) == (13.0, 0.0)
    assert first["stt"] + second["stt"] == 10.0   # 6 + (10 - 6)


# 7/8. Rate change at 1 Oct 2024: Rs 1,00,000 buy on 30 Sep 2024 pays NSE 3.25/lakh = 3.25; on
#      1 Oct 2024 it pays 297/crore = 2.97. Also 27 Feb 2026 (2.97 + IPFT 0.10) vs 2 Mar 2026
#      (306.99/crore = 3.0699 -> 3.07, IPFT 0.0001 -> 0.00).
@pytest.mark.parametrize("d, nse, ipft, dp", [
    (date(2024, 9, 30), 3.25, 0.10, 13.5), (date(2024, 10, 1), 2.97, 0.10, 13.0),
    (date(2026, 2, 27), 2.97, 0.10, 13.0), (date(2026, 3, 2), 3.07, 0.0, 13.0),
    (date(2023, 3, 31), 3.45, 0.0, 13.5), (date(2023, 4, 3), 3.25, 0.10, 13.5),
])
def test_examples_7_8_either_side_of_each_rate_change(d, nse, ipft, dp):
    b = agree("buy", 100_000, d)
    s = agree("sell", 100_000, d)
    assert (b["exchange_txn"], b["ipft"], s["dp_charges"]) == (nse, ipft, dp)


# 9. Minimum brokerage (groww_retail, observed tariff, 3 Dec 2026): 0.1% of Rs 2,000 = 2.00 is
#    below the Rs 5 minimum -> 5.00; Rs 50,000 -> 0.1% = 50 capped at 20.
def test_example_9_minimum_and_capped_brokerage():
    d = date(2026, 12, 3)
    assert agree("buy", 2_000, d, "groww_retail")["brokerage"] == 5.0
    assert agree("buy", 50_000, d, "groww_retail")["brokerage"] == 20.0
    assert agree("buy", 50_000, d, "flat20")["brokerage"] == 20.0


# 10. DP applicability: zerodha_retail Rs 13.5 to 30 Sep 2024, Rs 13 after; never on buys; the
#     groww_retail DP is waived when the day's sale value is below Rs 100.
def test_example_10_dp_charges():
    assert agree("buy", 10_000)["dp_charges"] == 0.0
    assert agree("sell", 10_000, date(2024, 9, 30))["dp_charges"] == 13.5
    d = date(2026, 12, 3)
    assert agree("sell", 80, d, "groww_retail")["dp_charges"] == 0.0
    assert agree("sell", 150, d, "groww_retail")["dp_charges"] == 20.0
    # 60 waived, then 60 more the same day takes the day's value to 120: billed once, then.
    assert agree("sell", 60, d, "groww_retail")["dp_charges"] == 0.0
    assert agree("sell", 60, d, "groww_retail", prior=60)["dp_charges"] == 20.0


def test_net_cash_movement_of_the_examples():
    assert ref.net_cash("buy", 10_000, ref.charges("buy", 10_000, D)) == Decimal("-10011.88")
    assert ref.net_cash("sell", 10_000, ref.charges("sell", 10_000, D)) == Decimal("9974.28")


def test_sweep_of_values_dates_sides_and_brokers_agrees_with_the_reference():
    rng = np.random.default_rng(7)
    start = date(2023, 1, 2)
    for _ in range(1000):
        d = start + timedelta(days=int(rng.integers(0, 1431)))
        value = round(float(rng.choice([rng.uniform(1, 2_000), rng.uniform(2_000, 200_000)])), 2)
        side = "buy" if rng.random() < 0.5 else "sell"
        prior = 0.0 if rng.random() < 0.7 else round(float(rng.uniform(0, 50_000)), 2)
        broker = "zerodha_retail" if rng.random() < 0.7 else "flat20"
        agree(side, value, d, broker, prior, dp_billed=prior > 0)
