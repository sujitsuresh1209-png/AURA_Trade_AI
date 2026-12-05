from datetime import date

import pandas as pd
import pytest

from aura.data.adjust import AlreadyAdjustedError, adjust_prices, share_count_adjustments
from aura.data.corporate_actions import parse_nse_export, to_frame
from synthetic import CORPORATE_ACTIONS_CSV

D = [date(2024, 1, d) for d in (1, 2, 3, 4)]


def prices(closes, prev=None, volume=1000):
    prev = prev or [closes[0]] + closes[:-1]
    return pd.DataFrame({
        "trade_date": D[: len(closes)], "open": closes, "high": closes, "low": closes,
        "close": closes, "prev_close": prev, "volume": [volume] * len(closes),
    })


def actions(rows):
    cols = ["symbol", "ex_date", "action_type", "price_ratio", "ratio_num", "ratio_den", "cash_amount"]
    return pd.DataFrame([dict(zip(cols, r)) for r in rows], columns=cols)


def test_split_adjusts_history_not_latest():
    p = prices([1000.0, 1010.0, 101.0, 102.0], prev=[1000.0, 1000.0, 101.0, 101.0])
    a = actions([("X", D[2], "split", 10.0, None, None, None)])
    out = adjust_prices(p, a, "split")
    assert out["adj_close"].tolist() == pytest.approx([100.0, 101.0, 101.0, 102.0])
    assert out["adj_volume"].tolist() == [10000, 10000, 1000, 1000]
    assert out["close"].tolist() == [1000.0, 1010.0, 101.0, 102.0]  # raw untouched


def test_mode_none_returns_raw():
    p = prices([1000.0, 101.0])
    out = adjust_prices(p, actions([("X", D[1], "split", 10.0, None, None, None)]), "none")
    assert out["adj_close"].tolist() == [1000.0, 101.0]


def test_already_adjusted_input_is_refused():
    p = prices([100.0, 101.0, 101.0, 102.0])  # no jump at the split: already adjusted
    with pytest.raises(AlreadyAdjustedError):
        adjust_prices(p, actions([("X", D[2], "split", 10.0, None, None, None)]))


def test_total_return_includes_dividend():
    p = prices([100.0, 100.0, 95.0, 95.0])
    a = actions([("X", D[2], "dividend", None, None, None, 5.0)])
    split_only = adjust_prices(p, a, "split")
    total = adjust_prices(p, a, "total")
    assert split_only["adj_close"].tolist() == [100.0, 100.0, 95.0, 95.0]
    assert total["adj_close"].tolist() == pytest.approx([95.0, 95.0, 95.0, 95.0])


def test_demerger_uses_exchange_implied_ratio():
    # Exchange set prev_close to 80 on the ex-date: implied ratio 100/80 = 1.25
    p = prices([100.0, 100.0, 81.0, 82.0], prev=[100.0, 100.0, 80.0, 81.0])
    a = actions([("X", D[2], "demerger", None, None, None, None)])
    adj = share_count_adjustments(p, a)
    assert adj[0].method == "exchange_implied" and adj[0].price_ratio == pytest.approx(1.25)


def test_parsed_ratio_checked_against_exchange():
    p = prices([1000.0, 1000.0, 101.0], prev=[1000.0, 1000.0, 100.0])
    adj = share_count_adjustments(p, actions([("X", D[2], "split", 10.0, None, None, None)]))
    assert adj[0].agrees_with_exchange is True
    adj = share_count_adjustments(p, actions([("X", D[2], "split", 5.0, None, None, None)]))
    assert adj[0].agrees_with_exchange is False


def test_rights_terp():
    # 1:1 rights at 50 when cum-rights close is 100 -> TERP 75 -> ratio 4/3
    p = prices([100.0, 100.0, 75.0], prev=[100.0, 100.0, 75.0])
    adj = share_count_adjustments(p, actions([("X", D[2], "rights", None, 1, 1, 50.0)]))
    assert adj[0].method == "rights_terp" and adj[0].price_ratio == pytest.approx(4 / 3)


def test_works_with_parsed_actions_frame():
    f = to_frame(parse_nse_export(CORPORATE_ACTIONS_CSV))
    abc = f[f["symbol"] == "ABC"]
    p = pd.DataFrame({"trade_date": [date(2024, 7, 3), date(2024, 7, 4)], "open": [1000.0, 100.0],
                      "high": [1000.0, 100.0], "low": [1000.0, 100.0], "close": [1000.0, 100.0],
                      "prev_close": [1000.0, 100.0], "volume": [1, 1]})
    assert adjust_prices(p, abc)["adj_close"].tolist() == pytest.approx([100.0, 100.0])


def _real(rows):
    return pd.DataFrame(rows, columns=["trade_date", "open", "close", "prev_close"]).assign(
        trade_date=lambda d: pd.to_datetime(d["trade_date"]).dt.date)


def _act(kind, ex, ratio=None):
    return pd.DataFrame([dict(symbol="X", ex_date=pd.Timestamp(ex).date(), action_type=kind, price_ratio=ratio,
                              ratio_num=None, ratio_den=None, cash_amount=None, parse_status="parsed")])


def test_real_nse_prevclose_is_unadjusted_and_raw_move_confirms_the_ratio():
    # Real WIPRO EQ rows around its 1:1 bonus (ex 2024-12-03): PREVCLOSE is NOT adjusted.
    p = _real([("2024-11-29", 575.0, 577.85, 572.20), ("2024-12-02", 579.0, 584.55, 577.85),
               ("2024-12-03", 292.0, 291.65, 584.55), ("2024-12-04", 292.0, 294.00, 291.65)])
    (a,) = share_count_adjustments(p, _act("bonus", "2024-12-03", 2.0))
    assert a.agrees_with_exchange is None          # exchange did not adjust: no exchange check
    assert a.observed_ratio == pytest.approx(584.55 / 291.65)
    assert a.agrees_with_prices is True
    (bad,) = share_count_adjustments(p, _act("bonus", "2024-12-03", 5.0))  # misparsed ratio
    assert bad.agrees_with_prices is False
    (wrong_day,) = share_count_adjustments(p, _act("bonus", "2024-12-04", 2.0))  # wrong ex-date
    assert wrong_day.agrees_with_prices is False


def test_demerger_uses_special_pre_open_price():
    # Real RELIANCE EQ rows: Jio Financial demerger, SPOS on 2023-07-20 discovered 2,580.
    p = _real([("2023-07-19", 2825.0, 2841.85, 2820.45), ("2023-07-20", 2580.0, 2619.85, 2841.85)])
    (a,) = share_count_adjustments(p, _act("demerger", "2023-07-20"))
    assert a.method == "demerger_spos"
    assert a.price_ratio == pytest.approx(2841.85 / 2580.0)
    assert 2841.85 - 2841.85 / a.price_ratio == pytest.approx(261.85)  # value of the spun-off JFS


def test_unconfirmed_needs_review_action_is_not_applied():
    # Real APTECHT: a BONUS 2:5 listing withdrawn by NSE; prices on 2023-07-06 show no bonus.
    p = _real([("2023-07-05", 300.0, 302.0, 299.0), ("2023-07-06", 303.0, 310.15, 302.0)])
    act = _act("bonus", "2023-07-06", 1.4).assign(parse_status="needs_review")
    assert share_count_adjustments(p, act) == []
    # A needs-review action the prices confirm is applied.
    q = _real([("2023-07-05", 300.0, 302.0, 299.0), ("2023-07-06", 216.0, 215.0, 302.0)])
    (a,) = share_count_adjustments(q, act)
    assert a.price_ratio == 1.4 and a.agrees_with_prices


def test_bonus_confirmed_by_open_when_intraday_rally_hides_it_in_close():
    # Real GOLDIAM EQ: bonus 1:3 ex 2026-07-10, open 321.50 after a 420.50 close, close 378.00.
    p = _real([("2026-07-09", 426.0, 420.5, 425.05), ("2026-07-10", 321.5, 378.0, 420.5)])
    (a,) = share_count_adjustments(p, _act("bonus", "2026-07-10", 4 / 3))
    assert a.agrees_with_prices is True and a.observed_ratio == pytest.approx(420.5 / 321.5)


def test_dividend_after_the_last_price_changes_nothing():
    # Found on real data: ITC total-return prices requested up to 2025-01-03 came back with a
    # final factor of 0.941, because dividends dated after the last returned price scaled
    # every row. A dividend with no session on or after its ex-date changes no price.
    p = prices([100.0, 100.0, 95.0])
    a = actions([("X", D[2], "dividend", None, None, None, 5.0), ("X", date(2024, 2, 1), "dividend", None, None,
                                                                     None, 3.0)])
    total = adjust_prices(p, a, "total")
    assert total["adj_factor"].iloc[-1] == 1
    assert total["adj_close"].tolist() == pytest.approx([95.0, 95.0, 95.0])
