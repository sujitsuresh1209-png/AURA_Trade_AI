from datetime import date

import pandas as pd

from aura.data.bhavcopy import parse_csv
from aura.data.securities import SymbolResolver, build_security_master
from synthetic import TRADING_DAYS, legacy_csv, udiff_csv
from aura.data.bhavcopy import UDIFF_START


def all_prices():
    return pd.concat(
        [parse_csv(udiff_csv(d) if d >= UDIFF_START else legacy_csv(d)) for d in TRADING_DAYS],
        ignore_index=True,
    )


def test_rename_and_isin_change_keep_one_id():
    m = build_security_master(all_prices())
    ids = m.groupby("symbol")["security_id"].first()
    assert ids["XYZ"] == ids["NEWXYZ"]  # rename, same ISIN
    assert m[m["symbol"] == "ABC"]["security_id"].nunique() == 1  # split, new ISIN
    assert len(m[m["symbol"] == "ABC"]) == 2
    assert ids["RELIANCE"] != ids["ABC"]


def test_symbol_reuse_after_long_gap_is_a_different_company():
    df = pd.DataFrame({
        "symbol": ["OLD", "OLD"], "isin": ["INE111", "INE999"],
        "trade_date": [date(2015, 1, 1), date(2020, 1, 1)],
    })
    m = build_security_master(df)
    assert m["security_id"].nunique() == 2


def test_resolver():
    m = build_security_master(all_prices())
    r = SymbolResolver(m)
    sid = r.resolve("NEWXYZ", date(2024, 7, 12))
    assert r.resolve("XYZ", date(2024, 7, 2)) == sid
    assert r.symbol_on(sid, date(2024, 7, 2)) == "XYZ"
    assert r.symbol_on(sid, date(2024, 7, 12)) == "NEWXYZ"
    assert r.resolve("NOPE", date(2024, 7, 2)) is None
