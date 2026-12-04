from datetime import date

import pandas as pd
import pytest

from aura.calendar import IST, TradingCalendar, eod_available_at, weekdays_between
from aura.data.quality_report import render_markdown, summarise
from aura.data.validation import validate_prices

D = [date(2024, 1, d) for d in (1, 2, 3, 4, 5)]


def frame(rows):
    base = dict(series="EQ", isin="I", last=None, turnover=None, trades=None)
    return pd.DataFrame([{**base, **r} for r in rows])


def row(d, sym="A", o=100.0, h=101.0, l=99.0, c=100.0, pc=100.0, v=10):
    return dict(trade_date=d, symbol=sym, open=o, high=h, low=l, close=c, prev_close=pc, volume=v)


def checks(issues):
    return {(i.check, i.symbol) for i in issues}


def test_clean_data_passes():
    df = frame([row(d) for d in D])
    assert validate_prices(df, D) == []


def test_detects_problems():
    df = frame([
        row(D[0]), row(D[0]),                               # duplicate
        row(D[1], h=98.0),                                  # high below low/close
        row(D[2], c=130.0, h=131.0),                        # +30 % move
        row(D[3], pc=50.0, c=51.0, o=51.0, h=52.0, l=50.0), # exchange-adjusted prev_close
        row(D[0], sym="B", v=0), row(D[4], sym="B"),        # zero volume; gaps D1-D3
    ])
    found = checks(validate_prices(df, D))
    assert ("duplicate_row", "A") in found
    assert ("ohlc_inconsistent", "A") in found
    assert ("extreme_move", "A") in found
    assert ("unrecorded_corporate_action", "A") in found
    assert ("zero_volume", "B") in found
    assert ("missing_days", "B") in found


def test_known_corporate_action_suppresses_warning():
    df = frame([row(D[0]), row(D[1], pc=50.0, c=50.0, o=50.0, h=51.0, l=49.0)])
    assert ("unrecorded_corporate_action", "A") not in checks(validate_prices(df, D[:2], {("A", D[1])}))


def test_report_renders():
    issues = validate_prices(frame([row(D[0], h=98.0)]), D[:1])
    s = summarise(issues)
    assert not s["passed"] and s["by_severity"]["error"] == 1
    assert "FAILED" in render_markdown(issues, {"x": 1})


def test_calendar():
    cal = TradingCalendar([D[0], D[1], D[3]])
    assert cal.previous(D[3]) == D[1] and cal.next(D[1]) == D[3]
    assert cal.offset(D[0], 2) == D[3]
    assert not cal.is_trading_day(D[2])
    with pytest.raises(ValueError):
        cal.offset(D[2], 1)
    assert eod_available_at(D[0]).tzinfo == IST
    assert len(weekdays_between(date(2024, 7, 1), date(2024, 7, 7))) == 5


def test_unrecorded_split_is_an_error_but_listing_day_and_recorded_actions_are_not():
    import pandas as pd

    from aura.data.validation import check_unexplained_price_jumps

    d = [date(2025, 1, 9), date(2025, 1, 10)]
    df = pd.DataFrame({
        "symbol": ["SHRIRAMFIN", "SHRIRAMFIN", "NEWCO", "WIPRO", "WIPRO", "BHANDA-RE1"],
        "trade_date": [d[0], d[1], d[1], d[0], d[1], d[1]],
        # Real SHRIRAMFIN closes around its unrecorded 10->2 split on 2025-01-10.
        "close": [2809.85, 532.0, 50.0, 584.55, 291.65, 0.59],
        "prev_close": [2790.0, 2809.85, 300.0, 577.85, 584.55, 0.99],
    })
    actions = pd.DataFrame([dict(symbol="WIPRO", ex_date=d[1], action_type="bonus")])
    first = {"SHRIRAMFIN": date(2023, 1, 2), "NEWCO": d[1], "WIPRO": date(2023, 1, 2)}
    issues = check_unexplained_price_jumps(df, actions, first)
    assert [(i.symbol, i.severity) for i in issues] == [("SHRIRAMFIN", "error")]
    assert "5.28x" in issues[0].detail


def test_isin_change_without_action_is_flagged():
    from aura.data.validation import check_isin_changes

    # SHRIRAMFIN changed ISIN INE721A01013 -> INE721A01047 on 2025-01-10 (real bhavcopies).
    df = pd.DataFrame({"symbol": ["SHRIRAMFIN"] * 2, "trade_date": [date(2025, 1, 9), date(2025, 1, 10)],
                       "isin": ["INE721A01013", "INE721A01047"]})
    none = pd.DataFrame(columns=["symbol", "ex_date", "action_type"])
    (issue,) = check_isin_changes(df, none)
    assert issue.check == "isin_change_unexplained" and issue.severity == "warning"
    split = pd.DataFrame({"symbol": ["SHRIRAMFIN"], "ex_date": [date(2025, 1, 10)], "action_type": ["split"]})
    assert check_isin_changes(df, split) == []


def test_same_action_from_two_sources_is_an_error():
    from aura.data.validation import check_duplicate_actions

    a = pd.DataFrame({"symbol": ["X", "X"], "ex_date": [date(2025, 1, 10)] * 2, "action_type": ["split"] * 2,
                      "price_ratio": [5.0, 5.0], "cash_amount": [None, None], "parse_status": ["parsed"] * 2,
                      "source": ["nse_bc", "nse_mcap"]})
    assert [i.check for i in check_duplicate_actions(a)] == ["duplicate_action_across_sources"]
    assert check_duplicate_actions(a.assign(source="nse_bc")) == []


def test_split_without_ratio_does_not_explain_a_drop():
    from aura.data.validation import check_unexplained_price_jumps

    # HDFCNIFIT 2024-02-02: Bc purpose cut off ("FV SPLT FRM RS 299.92 TO"), price 372.75 -> 38.09.
    df = pd.DataFrame({"symbol": ["HDFCNIFIT"], "trade_date": [date(2024, 2, 2)], "close": [38.09],
                       "prev_close": [372.75]})
    acts = pd.DataFrame({"symbol": ["HDFCNIFIT"], "ex_date": [date(2024, 2, 2)], "action_type": ["split"],
                         "price_ratio": [None]})
    assert [i.check for i in check_unexplained_price_jumps(df, acts, {})] == ["probable_unrecorded_action"]
    assert check_unexplained_price_jumps(df, acts.assign(price_ratio=10.0), {}) == []


def test_drop_after_long_suspension_stays_an_error_with_context():
    from aura.data.validation import check_unexplained_price_jumps

    # LANCER: last traded 2023-04-28 at 149.70, resumed 2026-08-17 at 11.07 (real bhavcopies).
    df = pd.DataFrame({"symbol": ["LANCER"] * 2, "trade_date": [date(2023, 4, 28), date(2026, 8, 17)],
                       "close": [149.70, 11.07], "prev_close": [149.05, 149.70]})
    (issue,) = check_unexplained_price_jumps(df, pd.DataFrame(columns=["symbol", "ex_date", "action_type"]), {})
    assert issue.severity == "error" and "1207 days without trading" in issue.detail


def test_large_dividend_explains_drop_only_when_amount_fits():
    from aura.data.validation import check_unexplained_price_jumps

    # SETCO 2026-06-02 (real): previous close 28.62, close 15.93, interim dividend Rs 13 that day.
    df = pd.DataFrame({"symbol": ["SETCO"], "trade_date": [date(2026, 6, 2)], "close": [15.93], "prev_close": [28.62]})
    div = pd.DataFrame({"symbol": ["SETCO"], "ex_date": [date(2026, 6, 2)], "action_type": ["dividend"],
                        "cash_amount": [13.0], "parse_status": ["parsed"], "price_ratio": [None]})
    assert [(i.check, i.severity) for i in check_unexplained_price_jumps(df, div, {})] == [("large_dividend_drop", "info")]
    # A Rs 1 dividend does not explain a 44% fall; nor does one needing review.
    assert [i.check for i in check_unexplained_price_jumps(df, div.assign(cash_amount=1.0), {})] == \
        ["probable_unrecorded_action"]
    assert [i.check for i in check_unexplained_price_jumps(df, div.assign(parse_status="needs_review"), {})] == \
        ["probable_unrecorded_action"]


def test_isin_change_after_suspension_matches_earlier_ex_date():
    from aura.data.validation import check_isin_changes

    # VERTOZ (real): consolidation ex 2025-06-25; last trade 24-Jun, new ISIN from 11-Jul.
    df = pd.DataFrame({"symbol": ["VERTOZ"] * 2, "trade_date": [date(2025, 6, 24), date(2025, 7, 11)],
                       "isin": ["INE188Y01023", "INE188Y01031"]})
    act = pd.DataFrame({"symbol": ["VERTOZ"], "ex_date": [date(2025, 6, 25)], "action_type": ["consolidation"],
                        "price_ratio": [0.1]})
    assert check_isin_changes(df, act) == []
    assert len(check_isin_changes(df, act.assign(price_ratio=None))) == 1  # no ratio: explains nothing


def test_drop_against_last_traded_close_is_caught_when_prevclose_is_adjusted():
    from aura.data.validation import check_unexplained_price_jumps

    # BESTAGRO (real): last close 1163.50 on 2023-07-26; on 2024-04-10 PREVCLOSE 667.40, close 675.05.
    df = pd.DataFrame({"symbol": ["BESTAGRO"] * 2, "trade_date": [date(2023, 7, 26), date(2024, 4, 10)],
                       "close": [1163.50, 675.05], "prev_close": [1154.80, 667.40]})
    (issue,) = check_unexplained_price_jumps(df, pd.DataFrame(columns=["symbol", "ex_date", "action_type"]), {})
    assert issue.check == "probable_unrecorded_action" and "last traded close 1163.5" in issue.detail
    assert "259 days without trading" in issue.detail
