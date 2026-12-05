"""Indian delivery cost model: hand-worked examples on the committed rate tables."""
from datetime import date

import pytest

from aura.costs.india_equity import CostModel, paise
from aura.costs.schedules import BrokerSchedule, RateNotFoundError, RateSchedule

D = date(2025, 6, 2)


def test_buy_example_after_october_2024():
    c = CostModel().cost("buy", 100_000, D)
    # STT 0.1% = 100; NSE Rs 297/crore = 2.97; IPFT Rs 10/crore = 0.10; SEBI Rs 10/crore = 0.10;
    # stamp 0.015% = 15; brokerage 0; GST 18% of (2.97 + 0.10 + 0.10) = 0.5706 -> 0.57.
    assert (c.stt, c.exchange_txn, c.ipft, c.sebi_fee, c.stamp_duty, c.brokerage, c.dp_charges, c.gst) == \
        (100.0, 2.97, 0.10, 0.10, 15.0, 0.0, 0.0, 0.57)
    assert c.total == 118.74


def test_sell_example_has_no_stamp_duty_and_one_dp_charge():
    c = CostModel().cost("sell", 100_000, D)
    # DP 13.5 on the first sell of the scrip today; GST 18% of (2.97 + 0.1 + 0.1 + 13.5) = 3.0006 -> 3.00.
    assert (c.stt, c.stamp_duty, c.dp_charges, c.gst) == (100.0, 0.0, 13.5, 3.0)
    assert c.total == 119.67
    again = CostModel().cost("sell", 100_000, D, first_sell_of_scrip_today=False)
    assert again.dp_charges == 0.0 and again.gst == 0.57


@pytest.mark.parametrize("d, exch, ipft", [
    (date(2023, 2, 1), 3.45, 0.0),       # before 1 Apr 2023: Rs 3.45/lakh, IPFT Rs 0.01/crore
    (date(2023, 4, 3), 3.25, 0.10),      # NSE/FA/56129
    (date(2024, 9, 30), 3.25, 0.10),
    (date(2024, 10, 1), 2.97, 0.10),     # uniform Rs 297/crore
    (date(2026, 2, 27), 2.97, 0.10),
    (date(2026, 3, 2), 3.07, 0.0),       # NSE/FA/73061: Rs 306.99 + Rs 0.01
])
def test_exchange_charges_follow_the_dated_circulars(d, exch, ipft):
    c = CostModel().cost("buy", 100_000, d)
    assert (c.exchange_txn, c.ipft) == (exch, ipft)


def test_total_exchange_outflow_unchanged_across_march_2026_restructuring():
    r = RateSchedule()
    before = r.rate("exchange_txn", date(2026, 2, 27)).rate + r.rate("ipft", date(2026, 2, 27)).rate
    after = r.rate("exchange_txn", date(2026, 3, 2)).rate + r.rate("ipft", date(2026, 3, 2)).rate
    assert before == pytest.approx(307e-7) and after == pytest.approx(307e-7)


def test_flat20_profile_caps_brokerage_and_gst_applies_to_it():
    m = CostModel(broker="flat20")
    assert m.cost("buy", 100_000, D).brokerage == 20.0
    small = m.cost("buy", 5_000, D)
    assert small.brokerage == 5.0
    assert small.gst == paise(0.18 * (5.0 + small.exchange_txn + small.ipft + small.sebi_fee))


def test_unverified_rates_are_reported_on_every_fill():
    c = CostModel().cost("sell", 50_000, D)
    assert c.rate_status["stt"] == "secondary" and c.rate_status["dp_charges"] == "unverified"
    assert "exchange_txn" not in c.rate_status  # read in the NSE circular


def test_no_rate_is_assumed_outside_the_table():
    with pytest.raises(RateNotFoundError):
        CostModel().cost("buy", 1000, date(2010, 1, 4))  # before the STT row
    with pytest.raises(RateNotFoundError):
        CostModel(broker="no_such_broker").cost("buy", 1000, D)


def test_disabled_model_and_zero_value_cost_nothing():
    assert CostModel(enabled=False).cost("buy", 100_000, D).total == 0
    assert CostModel().cost("sell", 0, D).total == 0


def test_invalid_inputs_are_refused():
    with pytest.raises(ValueError):
        CostModel(product="intraday")
    with pytest.raises(ValueError):
        CostModel().cost("short", 1000, D)
    with pytest.raises(ValueError):
        CostModel().cost("buy", -1, D)


def test_overlapping_or_unsourced_periods_are_rejected(tmp_path):
    p = tmp_path / "r.csv"
    head = "component,product,side,rate,effective_from,effective_to,verification,source,note\n"
    p.write_text(head + "stt,delivery,buy,0.001,2020-01-01,2024-12-31,verified,x,\n"
                        "stt,delivery,buy,0.002,2024-06-01,,verified,x,\n")
    with pytest.raises(ValueError, match="overlapping"):
        RateSchedule(p)
    p.write_text(head + "stt,delivery,buy,0.001,2020-01-01,,verified,,\n")
    with pytest.raises(ValueError, match="source"):
        RateSchedule(p)
    p.write_text(head + "stt,delivery,buy,0.001,2020-01-01,,guess,x,\n")
    with pytest.raises(ValueError, match="verification"):
        RateSchedule(p)


def test_committed_tables_cover_every_session_in_the_accepted_ranges():
    r, b = RateSchedule(), BrokerSchedule()
    d = date(2023, 1, 2)
    while d <= date(2026, 12, 3):
        for side in ("buy", "sell"):
            for comp in ("stt", "exchange_txn", "ipft", "sebi_fee", "gst"):
                assert r.rate(comp, d, "delivery", side) is not None
        assert r.rate("stamp_duty", d, "delivery", "sell") is None
        for p in b.profiles:
            b.profile(p, d)
        d = date.fromordinal(d.toordinal() + 1)
