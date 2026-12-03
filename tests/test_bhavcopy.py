from datetime import date

import pytest

from aura.data import bhavcopy
from synthetic import legacy_csv, udiff_csv, zipped


def test_urls_match_nse_naming():
    assert bhavcopy.legacy_url(date(2023, 12, 1)).endswith("/historical/EQUITIES/2023/DEC/cm01DEC2023bhav.csv.zip")
    assert bhavcopy.udiff_url(date(2024, 12, 2)).endswith("/content/cm/BhavCopy_NSE_CM_0_0_0_20241202_F_0000.csv.zip")


def test_candidate_order_follows_format_switch():
    assert bhavcopy.candidate_urls(date(2024, 7, 5))[0][0] == "legacy"
    assert bhavcopy.candidate_urls(date(2024, 7, 8))[0][0] == "udiff"


def test_both_formats_parse_to_identical_canonical_rows():
    d = date(2024, 7, 3)
    a = bhavcopy.parse_csv(legacy_csv(d)).drop(columns="source_format")
    b = bhavcopy.parse_csv(udiff_csv(d)).drop(columns="source_format")
    assert list(a.columns) == bhavcopy.CANONICAL_COLUMNS
    assert a.equals(b)
    assert a["trade_date"].unique().tolist() == [d]


def test_parse_types_and_values():
    df = bhavcopy.parse_csv(legacy_csv(date(2024, 7, 1)))
    rel = df[df["symbol"] == "RELIANCE"].iloc[0]
    assert rel["close"] == 3000.0 and rel["isin"] == "INE002A01018"
    assert str(df["volume"].dtype) == "Int64"


def test_read_zip_and_series_filter():
    df = bhavcopy.read_zip(zipped("x.csv", udiff_csv(date(2024, 7, 9))))
    assert "GS" in set(df["series"])
    eq = bhavcopy.filter_series(df, ("EQ",))
    assert set(eq["series"]) == {"EQ"}


def test_unknown_format_rejected():
    with pytest.raises(bhavcopy.BhavcopyFormatError):
        bhavcopy.parse_csv("A,B,C\n1,2,3\n")
