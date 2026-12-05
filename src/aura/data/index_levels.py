"""Daily NSE index values from the official ``ind_close_all_DDMMYYYY.csv`` files.

Source: https://nsearchives.nseindia.com/content/indices/ind_close_all_DDMMYYYY.csv, one file
per session, published by NSE. Each row is one index: open, high, low, close, change,
volume, turnover, P/E, P/B, dividend yield. NIFTY 50 is the row "Nifty 50" and is a
*price* index (dividends are not reinvested). The file also carries "Nifty50 Dividend
Points"; the NIFTY 50 Total Return Index itself is not in it.
"""
from __future__ import annotations

import io
from datetime import date
from pathlib import Path

import pandas as pd

from aura.data.http import NotFound, PoliteClient

URL = "https://nsearchives.nseindia.com/content/indices/ind_close_all_{d:%d%m%Y}.csv"
FILE_NAMES = {"NIFTY 50": "Nifty 50"}  # index name used in AURA -> name in NSE's file
COLUMNS = {
    "Index Name": "index_name", "Index Date": "trade_date", "Open Index Value": "open",
    "High Index Value": "high", "Low Index Value": "low", "Closing Index Value": "close",
    "Points Change": "points_change", "Change(%)": "pct_change", "Volume": "volume",
    "Turnover (Rs. Cr.)": "turnover_cr", "P/E": "pe", "P/B": "pb", "Div Yield": "div_yield",
}


EXCEPTIONS = Path(__file__).resolve().parents[3] / "reference" / "index_file_exceptions.csv"


class IndexFileError(ValueError):
    pass


def read_exceptions(path: Path | None = None) -> dict:
    """{file date: date string as NSE wrote it}, for files known to write their date wrongly."""
    path = path or EXCEPTIONS
    if not path.is_file():
        return {}
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    if (df["reason"].str.strip() == "").any():
        raise ValueError(f"{path}: every exception needs a reason")
    return {date.fromisoformat(r.file_date): r.written_as for r in df.itertuples(index=False)}


def _parse_dmy(v: str) -> date:
    d, m, y = (int(x) for x in v.split("-"))
    return date(y, m, d)


def cache_path(raw_dir: Path, d: date) -> Path:
    return raw_dir / "nse" / "indices" / f"{d:%Y}" / f"ind_close_all_{d:%d%m%Y}.csv"


def fetch(client: PoliteClient, raw_dir: Path, d: date) -> Path | None:
    dest = cache_path(raw_dir, d)
    if dest.is_file():
        return dest
    try:
        content = client.get_bytes(URL.format(d=d))
    except NotFound:
        return None
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(".part")
    tmp.write_bytes(content)
    tmp.replace(dest)
    return dest


def read(path: Path, expected: date | None = None, written_as: str | None = None) -> pd.DataFrame:
    """Read one file. ``written_as``: the date string NSE is known to have written in this file
    instead of ``expected`` (reference/index_file_exceptions.csv); only that exact string is
    accepted in place of the expected date."""
    text = path.read_bytes().decode("utf-8-sig", errors="strict")
    df = pd.read_csv(io.StringIO(text), dtype=str, keep_default_na=False)
    missing = set(COLUMNS) - set(df.columns)
    if missing:
        raise IndexFileError(f"{path}: missing columns {sorted(missing)}")
    df = df[list(COLUMNS)].rename(columns=COLUMNS)
    df["index_name"] = df["index_name"].str.strip()
    written = df["trade_date"].str.strip()
    if written_as is not None:
        if expected is None or set(written) != {written_as}:
            raise IndexFileError(f"{path}: listed as writing {written_as!r}, found {sorted(set(written))}")
        df["trade_date"] = expected
    else:
        df["trade_date"] = [_parse_dmy(v) for v in written]
    for c in list(COLUMNS.values())[2:]:
        df[c] = pd.to_numeric(df[c].str.strip().replace({"-": None, "": None}), errors="coerce")
    if expected is not None and set(df["trade_date"]) != {expected}:
        raise IndexFileError(f"{path}: dates {sorted(set(df['trade_date']))}, expected {expected}")
    # A dividend-points series accumulates dividends and resets to zero once a year, so zero
    # is a valid value for it; every other index must be positive.
    points = df["index_name"].str.contains("Dividend Points", case=False)
    if df["close"].isna().any() or (df["close"] < 0).any() or (df.loc[~points, "close"] <= 0).any():
        raise IndexFileError(f"{path}: missing or non-positive closing value")
    ohlc = df.dropna(subset=["open", "high", "low"])
    bad = ohlc[(ohlc["high"] < ohlc[["open", "close", "low"]].max(axis=1) - 1e-6)
               | (ohlc["low"] > ohlc[["open", "close", "high"]].min(axis=1) + 1e-6)]
    if not bad.empty:
        raise IndexFileError(f"{path}: inconsistent OHLC for {bad['index_name'].tolist()}")
    if df["index_name"].duplicated().any():
        raise IndexFileError(f"{path}: duplicate index rows")
    return df


def points_change_breaks(levels: pd.DataFrame, tolerance: float = 0.05) -> pd.DataFrame:
    """Sessions where close minus the previous session's close differs from the published
    points change: a file out of sequence, a missing session, or a wrong value."""
    df = levels.sort_values("trade_date").reset_index(drop=True)
    diff = df["close"].diff()
    bad = (diff - df["points_change"]).abs() > tolerance
    bad.iloc[0] = False
    return df.loc[bad, ["trade_date", "close", "points_change"]].assign(computed=diff[bad])
