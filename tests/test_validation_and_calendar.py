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
