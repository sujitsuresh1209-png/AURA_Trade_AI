"""NSE capital-market bhavcopy (end-of-day prices): URLs, download and parsing.

NSE has published two formats:

* Legacy  (until early July 2024): ``cm{DD}{MON}{YYYY}bhav.csv.zip``
  columns SYMBOL, SERIES, OPEN, HIGH, LOW, CLOSE, LAST, PREVCLOSE, TOTTRDQTY, TOTTRDVAL,
  TIMESTAMP, TOTALTRADES, ISIN
* UDiFF   (from July 2024): ``BhavCopy_NSE_CM_0_0_0_{YYYYMMDD}_F_0000.csv.zip``
  columns TradDt, TckrSymb, SctySrs, OpnPric, HghPric, LwPric, ClsPric, LastPric,
  PrvsClsgPric, TtlTradgVol, TtlTrfVal, TtlNbOfTxsExctd, ISIN, ...

The parser detects the format from the header, not from the date, and both are
normalised to one schema (``CANONICAL_COLUMNS``). The downloader tries the format
expected for the date first and falls back to the other.
"""

from __future__ import annotations

import io
import logging
import zipfile
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import pandas as pd

from aura.data.http import FetchResult, PoliteClient

log = logging.getLogger(__name__)

UDIFF_START = date(2024, 7, 8)  # first date we expect the UDiFF format

CANONICAL_COLUMNS = [
    "trade_date",
    "symbol",
    "series",
    "isin",
    "open",
    "high",
    "low",
    "close",
    "last",
    "prev_close",
    "volume",
    "turnover",
    "trades",
]

_LEGACY_MAP = {
    "SYMBOL": "symbol",
    "SERIES": "series",
    "OPEN": "open",
    "HIGH": "high",
    "LOW": "low",
    "CLOSE": "close",
    "LAST": "last",
    "PREVCLOSE": "prev_close",
    "TOTTRDQTY": "volume",
    "TOTTRDVAL": "turnover",
    "TIMESTAMP": "trade_date",
    "TOTALTRADES": "trades",
    "ISIN": "isin",
}

_UDIFF_MAP = {
    "TradDt": "trade_date",
    "TckrSymb": "symbol",
    "SctySrs": "series",
    "ISIN": "isin",
    "OpnPric": "open",
    "HghPric": "high",
    "LwPric": "low",
    "ClsPric": "close",
    "LastPric": "last",
    "PrvsClsgPric": "prev_close",
    "TtlTradgVol": "volume",
    "TtlTrfVal": "turnover",
    "TtlNbOfTxsExctd": "trades",
}


class BhavcopyFormatError(ValueError):
    pass


def legacy_url(d: date) -> str:
    mon = d.strftime("%b").upper()
    return (
        "https://nsearchives.nseindia.com/content/historical/EQUITIES/"
        f"{d.year}/{mon}/cm{d.day:02d}{mon}{d.year}bhav.csv.zip"
    )


def udiff_url(d: date) -> str:
    return (
        "https://nsearchives.nseindia.com/content/cm/"
        f"BhavCopy_NSE_CM_0_0_0_{d:%Y%m%d}_F_0000.csv.zip"
    )


def candidate_urls(d: date) -> list[tuple[str, str]]:
    """(format, url) pairs to try for ``d``, most likely first."""
    if d >= UDIFF_START:
        return [("udiff", udiff_url(d)), ("legacy", legacy_url(d))]
    return [("legacy", legacy_url(d)), ("udiff", udiff_url(d))]


def cache_path(raw_dir: Path, url: str, d: date) -> Path:
    return raw_dir / "nse" / "bhavcopy" / str(d.year) / url.rsplit("/", 1)[-1]


@dataclass(frozen=True)
class DownloadOutcome:
    trade_date: date
    status: str  # "ok" | "not_found"
    source_format: str | None
    fetch: FetchResult | None


def download(client: PoliteClient, raw_dir: Path, d: date, refresh: bool = False) -> DownloadOutcome:
    """Fetch the bhavcopy for ``d`` into the raw cache. ``not_found`` means NSE has no file
    for that date in either format, which on a weekday almost always means a holiday."""
    for fmt, url in candidate_urls(d):
        result = client.fetch_to_cache(url, cache_path(raw_dir, url, d), refresh=refresh)
        if result.status == "ok":
            return DownloadOutcome(d, "ok", fmt, result)
    return DownloadOutcome(d, "not_found", None, None)


def read_zip(path: Path | bytes) -> pd.DataFrame:
    """Read the single CSV inside a bhavcopy zip (path or raw bytes) and normalise it."""
    data = path.read_bytes() if isinstance(path, Path) else path
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        names = [n for n in zf.namelist() if n.lower().endswith(".csv")]
        if len(names) != 1:
            raise BhavcopyFormatError(f"expected one CSV in archive, found {names}")
        raw = zf.read(names[0])
    return parse_csv(raw)


def detect_format(columns: list[str]) -> str:
    cols = {c.strip() for c in columns}
    if {"SYMBOL", "SERIES", "CLOSE", "PREVCLOSE", "TIMESTAMP"} <= cols:
        return "legacy"
    if {"TradDt", "TckrSymb", "SctySrs", "ClsPric", "PrvsClsgPric"} <= cols:
        return "udiff"
    raise BhavcopyFormatError(f"unrecognised bhavcopy columns: {sorted(cols)[:15]}...")


def parse_csv(raw: bytes | str) -> pd.DataFrame:
    """Parse bhavcopy CSV content (either format) into ``CANONICAL_COLUMNS``."""
    text = raw.decode("utf-8-sig") if isinstance(raw, bytes) else raw
    df = pd.read_csv(io.StringIO(text), dtype=str, keep_default_na=False)
    df.columns = [c.strip() for c in df.columns]
    fmt = detect_format(list(df.columns))

    if fmt == "udiff":
        if "Sgmt" in df.columns:
            df = df[df["Sgmt"].str.strip() == "CM"]
        out = df[list(_UDIFF_MAP)].rename(columns=_UDIFF_MAP)
        out["trade_date"] = pd.to_datetime(out["trade_date"].str.strip(), format="%Y-%m-%d")
    else:
        out = df[list(_LEGACY_MAP)].rename(columns=_LEGACY_MAP)
        stamps = out["trade_date"].str.strip()
        # NSE writes TIMESTAMP as 02-JAN-2019; at least one archived file (cm13JUL2020) uses a
        # two-digit year (13-Jul-20). Only an exact DD-Mon-YY on every row takes that path.
        if len(stamps) and stamps.str.fullmatch(r"\d{2}-[A-Za-z]{3}-\d{2}").all():
            out["trade_date"] = pd.to_datetime(stamps, format="%d-%b-%y")
        else:
            out["trade_date"] = pd.to_datetime(stamps, format="%d-%b-%Y")

    for col in ("symbol", "series", "isin"):
        out[col] = out[col].str.strip()
    for col in ("open", "high", "low", "close", "last", "prev_close", "turnover"):
        out[col] = pd.to_numeric(out[col].str.strip().replace("", None), errors="coerce").astype("float64")
    for col in ("volume", "trades"):
        # Volumes arrive as integers, occasionally rendered as "123.0".
        out[col] = (
            pd.to_numeric(out[col].str.strip().replace("", None), errors="coerce")
            .round()
            .astype("Int64")
        )
    out["trade_date"] = out["trade_date"].dt.date
    out["source_format"] = fmt
    return out[CANONICAL_COLUMNS + ["source_format"]].reset_index(drop=True)


def filter_series(df: pd.DataFrame, series: tuple[str, ...] | list[str]) -> pd.DataFrame:
    return df[df["series"].isin(list(series))].reset_index(drop=True)
