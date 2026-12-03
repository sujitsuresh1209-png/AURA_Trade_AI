"""NSE's daily "PR" bundle (``PR{DDMMYY}.zip``) from the official archive.

The bundle holds several end-of-day files. We use one of them: ``Bc{DDMMYY}.csv``, the
book-closure / record-date file, which lists announced corporate actions with their
ex-date and an abbreviated PURPOSE, e.g.::

    SERIES,SYMBOL,SECURITY,RECORD_DT,BC_STRT_DT,BC_END_DT,EX_DT,ND_STRT_DT,ND_END_DT,PURPOSE
    BE,WIPRO,WIPRO LTD,03/12/2024, , ,03/12/2024, , ,BONUS 1:1

Each daily file lists actions announced but not yet past, so one action appears in several
files. The earliest file that lists it tells us when the action was publicly known
(point-in-time). Only the small Bc CSV is cached; the rest of the bundle is discarded.
"""

from __future__ import annotations

import io
import zipfile
from datetime import date
from pathlib import Path

import pandas as pd

from aura.data.corporate_actions import CorporateAction, expand_nse_abbreviations, parse_purpose
from aura.data.http import NotFound, PoliteClient

EQUITY_SERIES = ("EQ", "BE", "BZ")


def pr_url(d: date) -> str:
    return f"https://nsearchives.nseindia.com/archives/equities/bhavcopy/pr/PR{d:%d%m%y}.zip"


def bc_cache_path(raw_dir: Path, d: date) -> Path:
    return raw_dir / "nse" / "pr_bc" / str(d.year) / f"Bc{d:%d%m%y}.csv"


def extract_bc(zip_bytes: bytes) -> bytes:
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
        names = [n for n in zf.namelist() if n.lower().startswith("bc") and n.lower().endswith(".csv")]
        if len(names) != 1:
            raise ValueError(f"expected one Bc*.csv in PR bundle, found {names}")
        return zf.read(names[0])


def fetch_bc(client: PoliteClient, raw_dir: Path, d: date, refresh: bool = False) -> Path | None:
    """Cached path of the Bc file for ``d``, downloading the PR bundle if needed.
    Returns None when NSE has no bundle for that date."""
    dest = bc_cache_path(raw_dir, d)
    if dest.is_file() and not refresh:
        return dest
    try:
        content = client.get_bytes(pr_url(d))
    except NotFound:
        return None
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(extract_bc(content))
    return dest


def read_bc(source: Path | bytes | str) -> pd.DataFrame:
    """Read a Bc file into a frame with stripped strings."""
    if isinstance(source, Path):
        raw = source.read_bytes()
    elif isinstance(source, str):
        raw = source.encode()
    else:
        raw = source
    df = pd.read_csv(io.BytesIO(raw), dtype=str, keep_default_na=False, encoding="latin-1")
    df.columns = [c.strip().upper() for c in df.columns]
    for c in df.columns:
        df[c] = df[c].str.strip()
    return df


def _dmy(value: str) -> date | None:
    value = (value or "").strip()
    if not value:
        return None
    return pd.to_datetime(value, format="%d/%m/%Y").date()


def actions_from_bc(df: pd.DataFrame, file_date: date) -> list[CorporateAction]:
    """Structured actions from one Bc file (equity series only).

    NSE lists each equity action once per series (EQ and BE rows); they are collapsed to
    one, recorded as EQ. A blank EX_DT falls back to RECORD_DT, which equals the ex-date
    under T+1 settlement.
    """
    eq = df[df["SERIES"].isin(EQUITY_SERIES)].copy()
    eq["ex"] = [(_dmy(e) or _dmy(r)) for e, r in zip(eq["EX_DT"], eq["RECORD_DT"])]
    eq = eq[eq["ex"].notna()].drop_duplicates(["SYMBOL", "ex", "PURPOSE"])
    out: list[CorporateAction] = []
    for r in eq.itertuples(index=False):
        for a in parse_purpose(
            expand_nse_abbreviations(r.PURPOSE), symbol=r.SYMBOL, series="EQ", ex_date=r.ex,
            record_date=_dmy(r.RECORD_DT),
        ):
            out.append(CorporateAction(**{**a.to_dict(), "purpose_raw": r.PURPOSE, "known_by": file_date}))
    return out
