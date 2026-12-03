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
