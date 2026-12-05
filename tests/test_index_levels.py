"""NSE ind_close_all reader (synthetic files in NSE's published layout)."""
from datetime import date

import pytest

from aura.data.index_levels import IndexFileError, read

HEAD = ("Index Name,Index Date,Open Index Value,High Index Value,Low Index Value,Closing Index Value,"
        "Points Change,Change(%),Volume,Turnover (Rs. Cr.),P/E,P/B,Div Yield\n")
ROWS = ("Nifty 50,02-01-2023,18131.7,18215.15,18086.5,18197.45,92.15,.51,256073979,11793.06,21.9,4.27,1.26\n"
        "Nifty50 Dividend Points,02-01-2023,-,-,-,183.04,0.0,-,-,-,-,-,-\n")


def _file(tmp_path, text):
    p = tmp_path / "ind_close_all_02012023.csv"
    p.write_text(text)
    return p


def test_reads_values_and_dashes(tmp_path):
    df = read(_file(tmp_path, HEAD + ROWS), expected=date(2023, 1, 2)).set_index("index_name")
    assert df.loc["Nifty 50", "close"] == 18197.45 and df.loc["Nifty 50", "open"] == 18131.7
    assert df.loc["Nifty50 Dividend Points", "close"] == 183.04
    assert df["open"].isna().sum() == 1  # '-' is missing, not zero


def test_dividend_points_may_reset_to_zero_but_an_index_may_not(tmp_path):
    zero_points = ROWS.replace("183.04", "0.0")
    assert len(read(_file(tmp_path, HEAD + zero_points))) == 2
    with pytest.raises(IndexFileError, match="non-positive"):
        read(_file(tmp_path, HEAD + ROWS.replace("18197.45", "0")))


@pytest.mark.parametrize("bad, match", [
    (ROWS, "expected"),                                                   # wrong date
    (ROWS + ROWS.splitlines()[0] + "\n", "duplicate"),
])
def test_bad_files_are_rejected(tmp_path, bad, match):
    with pytest.raises(IndexFileError, match=match):
        read(_file(tmp_path, HEAD + bad), expected=date(2023, 1, 3) if match == "expected" else None)


def test_an_inconsistent_row_is_excluded_and_listed_the_rest_kept(tmp_path):
    df = read(_file(tmp_path, HEAD + ROWS.replace("18215.15", "18000")))  # high below close
    assert list(df["index_name"]) == ["Nifty50 Dividend Points"]
    assert df.attrs["rejected_rows"] == ["Nifty 50: inconsistent OHLC"]


def test_points_change_break_can_be_explained():
    import pandas as pd

    from aura.data.index_levels import points_change_breaks, read_change_exceptions

    levels = pd.DataFrame({"index_name": "Nifty 50", "trade_date": [date(2023, 3, 10), date(2023, 3, 13)],
                           "close": [17412.9, 17154.3], "points_change": [-176.7, -435.3]})
    br = points_change_breaks(levels, explained=read_change_exceptions())
    assert len(br) == 1 and "2023-03-09" in br["explained"].iloc[0]


def test_missing_column_is_rejected(tmp_path):
    with pytest.raises(IndexFileError, match="missing columns"):
        read(_file(tmp_path, HEAD.replace("P/B,", "") + ROWS))


def test_a_listed_wrongly_dated_file_is_accepted_only_with_the_exact_written_date(tmp_path):
    from aura.data.index_levels import read_exceptions

    swapped = HEAD + ROWS.replace("02-01-2023", "01-02-2023")
    p = _file(tmp_path, swapped)
    with pytest.raises(IndexFileError, match="expected"):
        read(p, expected=date(2023, 1, 2))
    assert set(read(p, expected=date(2023, 1, 2), written_as="01-02-2023")["trade_date"]) == {date(2023, 1, 2)}
    with pytest.raises(IndexFileError, match="listed as writing"):
        read(p, expected=date(2023, 1, 2), written_as="03-02-2023")
    assert read_exceptions()[date(2023, 4, 6)] == "04-06-2023"


def test_points_change_continuity_finds_a_file_out_of_sequence():
    import pandas as pd

    from aura.data.index_levels import points_change_breaks

    levels = pd.DataFrame({"trade_date": [date(2023, 1, d) for d in (2, 3, 4, 5)],
                           "close": [100.0, 101.0, 99.5, 120.0], "points_change": [0.4, 1.0, -1.5, 0.3]})
    br = points_change_breaks(levels)
    assert list(br["trade_date"]) == [date(2023, 1, 5)] and br["computed"].iloc[0] == pytest.approx(20.5)
