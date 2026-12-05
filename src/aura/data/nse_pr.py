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

import csv
import io
import re
import zipfile
from datetime import date, datetime, timedelta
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


def mcap_cache_path(raw_dir: Path, d: date) -> Path:
    return raw_dir / "nse" / "pr_mcap" / str(d.year) / f"MCAP{d:%d%m%Y}.csv.gz"


def extract_mcap(zip_bytes: bytes) -> bytes | None:
    """The MCAP file of a PR bundle, or None (NSE added it to the bundle in early 2024)."""
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
        names = [n for n in zf.namelist() if n.upper().startswith("MCAP") and n.lower().endswith(".csv")]
        if len(names) > 1:
            raise ValueError(f"expected at most one MCAP*.csv in PR bundle, found {names}")
        return zf.read(names[0]) if names else None


def fetch_mcap(client: PoliteClient, raw_dir: Path, d: date) -> Path | None:
    """Cached path of the MCAP file for ``d`` (stored gzipped, byte-for-byte as published).
    Returns None when there is no bundle, or the bundle has no MCAP file. A marker file
    records "no MCAP in this bundle" so the bundle is not downloaded again."""
    import gzip

    dest = mcap_cache_path(raw_dir, d)
    absent = dest.with_suffix(".absent")
    if dest.is_file():
        return dest
    if absent.is_file():
        return None
    try:
        content = client.get_bytes(pr_url(d))
    except NotFound:
        return None
    dest.parent.mkdir(parents=True, exist_ok=True)
    bc = bc_cache_path(raw_dir, d)
    if not bc.is_file():
        bc.parent.mkdir(parents=True, exist_ok=True)
        bc.write_bytes(extract_bc(content))
    mcap = extract_mcap(content)
    if mcap is None:
        absent.write_text("PR bundle has no MCAP file\n")
        return None
    dest.write_bytes(gzip.compress(mcap))
    return dest


def read_mcap(path: Path) -> pd.DataFrame:
    """Face value and issue size per security from one MCAP file.

    Columns: trade_date, symbol, series, face_value, issue_size, close."""
    import gzip

    raw = gzip.decompress(path.read_bytes()) if path.suffix == ".gz" else path.read_bytes()
    df = pd.read_csv(io.BytesIO(raw), dtype=str, keep_default_na=False, encoding="latin-1")
    df.columns = [c.strip() for c in df.columns]
    need = {"Trade Date", "Symbol", "Series", "Face Value(Rs.)", "Issue Size"}
    if not need <= set(df.columns):
        raise ValueError(f"unexpected MCAP columns: {list(df.columns)}")
    num = lambda c: pd.to_numeric(df[c].str.strip().str.replace(",", ""), errors="coerce")
    return pd.DataFrame({
        "trade_date": pd.to_datetime(df["Trade Date"].str.strip(), format="%d %b %Y").dt.date,
        "symbol": df["Symbol"].str.strip(),
        "series": df["Series"].str.strip(),
        "face_value": num("Face Value(Rs.)"),
        "issue_size": num("Issue Size"),
        "close": num("Close Price/Paid up value(Rs.)") if "Close Price/Paid up value(Rs.)" in df else None,
    })


def read_bc(source: Path | bytes | str) -> pd.DataFrame:
    """Read a Bc file into a frame with stripped strings."""
    if isinstance(source, Path):
        raw = source.read_bytes()
    elif isinstance(source, str):
        raw = source.encode()
    else:
        raw = source
    # NSE does not quote fields. PURPOSE is the last column and occasionally contains a
    # comma (real example, Bc210824: "DIV - RS 2,50 PER SH"), so extra fields are joined
    # back into it instead of failing the whole file. Blank lines are skipped.
    rows = [r for r in csv.reader(io.StringIO(raw.decode("latin-1"))) if any(x.strip() for x in r)]
    if not rows:
        return pd.DataFrame()
    header = [c.strip().upper() for c in rows[0]]
    n = len(header)
    body = []
    for r in rows[1:]:
        if len(r) > n and header[-1] == "PURPOSE":
            r = r[: n - 1] + [",".join(r[n - 1:])]
        if len(r) != n:
            raise ValueError(f"Bc row has {len(r)} fields, expected {n}: {r}")
        body.append([x.strip() for x in r])
    return pd.DataFrame(body, columns=header, dtype=str)


def _dmy(value: str) -> date | None:
    value = (value or "").strip()
    if not value:
        return None
    # NSE wrote dd/mm/yyyy until early October 2025 and ISO yyyy-mm-dd from Bc131025 on.
    for fmt in ("%d/%m/%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            pass
    raise ValueError(f"unrecognised Bc date {value!r}")


_AMBIGUOUS_NUMBER = re.compile(r"\d,\d")
_SHARE_COUNT = {"split", "bonus", "consolidation"}
# A share-count action relisted with a later date within this window of the old date replaces it.
RELIST_WINDOW = timedelta(days=10)


EQUITY_LIST_URL = "https://nsearchives.nseindia.com/content/equities/EQUITY_L.csv"
_NEEDS_FV = re.compile(r"\brights?(?=\b|\d)|%", re.IGNORECASE)
_FROM_FV = re.compile(r"(?:split|consolidation).*?from\s*(?:rs\.?|re\.?)?\s*(\d+(?:\.\d+)?)", re.IGNORECASE)


def read_equity_list(source: Path | bytes) -> dict[str, float]:
    """Current face value per symbol from NSE's EQUITY_L.csv."""
    raw = source.read_bytes() if isinstance(source, Path) else source
    df = pd.read_csv(io.BytesIO(raw), dtype=str, keep_default_na=False, encoding="latin-1")
    df.columns = [c.strip().upper() for c in df.columns]
    out = {}
    for sym, fv in zip(df["SYMBOL"].str.strip(), df["FACE VALUE"].str.strip()):
        try:
            out[sym] = float(fv)
        except ValueError:
            pass
    return out


def fetch_equity_list(client: PoliteClient, raw_dir: Path, on: date) -> Path:
    dest = raw_dir / "nse" / "equity_list" / f"EQUITY_L_{on:%Y%m%d}.csv"
    if not dest.is_file():
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(client.get_bytes(EQUITY_LIST_URL))
    return dest


def resolve_actions(files, stats: dict | None = None, face_values: dict[str, float] | None = None,
                    face_value_on=None) -> list[CorporateAction]:
    """Structured equity actions from a set of Bc files, ``files`` being (file_date, frame) pairs.

    Real-data rules (Phase 1 verification, Bc files 2022-12..2026-12):

    * Each action is listed in several daily files and once per series (EQ, BE, ...). It is
      identified by (symbol, record date, purpose) and recorded once, as EQ.
    * ``known_by`` is the date of the earliest file that lists it (point-in-time).
    * NSE sometimes revises the ex-date in later files (e.g. HAL's split, first listed with
      ex-date 2023-09-29, later 2023-09-28), and EQ/BE rows of one file can disagree. The
      ex-date is taken from the latest file, preferring the EQ row.
    * An action that stops being listed before its ex-date was withdrawn by NSE. If the same
      symbol and purpose is listed again with another date, the withdrawn listing is dropped
      (superseded); otherwise it is kept as ``needs_review`` (probably cancelled).
    * Rights need the issue price (face value + premium) but Bc files give only the premium.
      With ``face_value_on(symbol, date)`` (a ``FaceValueHistory`` lookup), the face value
      is used only when it is MCAP-backed (``FaceValueAt.reliable``); otherwise the issue
      price is unknown and the rights issue is needs_review (no TERP is computed). Without
      it (legacy): the "from" value of the next split or consolidation in the Bc files, else
      the current value in ``face_values`` (NSE's EQUITY_L.csv).
    * When no file publishes an ex-date, the record date is used but the action is marked
      ``needs_review``: in the real files the ex-date differs from the record date in 527 of
      6,045 actions (settlement holidays, record dates on non-trading days, the T+1 rollout).
    """
    groups: dict[tuple, list[tuple]] = {}
    file_dates: list[date] = []
    for file_date, df in files:
        file_dates.append(file_date)
        if df.empty:
            continue
        eq = df[df["SERIES"].isin(EQUITY_SERIES)]
        for r in eq.itertuples(index=False):
            rec, ex = _dmy(r.RECORD_DT), _dmy(r.EX_DT)
            if rec is None and ex is None:
                continue
            key = (r.SYMBOL, rec or ex, r.PURPOSE)
            groups.setdefault(key, []).append((file_date, r.SERIES == "EQ", ex, rec))
    file_dates.sort()
    resolved = {}
    for key, obs in groups.items():
        dated = [o for o in obs if o[2] is not None]
        ex = max(dated, key=lambda o: (o[0], o[1]))[2] if dated else key[1]
        last_seen = max(o[0] for o in obs)
        # Bc files list an action every day until its ex-date. If a later file before the
        # ex-date no longer lists it, NSE withdrew it (record date revised or action cancelled).
        withdrawn = any(last_seen < f < ex for f in file_dates)
        resolved[key] = (obs, ex, bool(dated), withdrawn)
    live = {(k[0], k[2]) for k, v in resolved.items() if not v[3]}
    # A share-count listing is also superseded when the same action (type and ratio, however
    # the purpose is worded) is listed with a later date within RELIST_WINDOW of the old date
    # (real case: SARVESHWAR bonus 2:1 + split, listed for 05/09/2023 until Bc040923, relisted
    # for 15/09/2023 from Bc070923; prices moved 30x on 15/09 and not at all on 05/09).
    def _signature(purpose):
        acts = parse_purpose(expand_nse_abbreviations(purpose), symbol="", series="EQ", ex_date=date.min)
        return tuple(sorted((a.action_type, a.price_ratio) for a in acts
                            if a.action_type in _SHARE_COUNT and a.price_ratio is not None))
    sig = {k: _signature(k[2]) for k in resolved}
    by_symbol: dict[str, list[tuple]] = {}
    for k in resolved:
        if sig[k]:
            by_symbol.setdefault(k[0], []).append(k)
    moved = set()
    for keys in by_symbol.values():
        for k in keys:
            obs, ex = resolved[k][0], resolved[k][1]
            first = min(o[0] for o in obs)
            for k2 in keys:
                obs2, ex2 = resolved[k2][0], resolved[k2][1]
                if k2 != k and set(sig[k]) & set(sig[k2]) and ex2 > ex \
                        and first < min(o[0] for o in obs2) <= ex + RELIST_WINDOW:
                    moved.add(k)
    # The same purpose text relisted with a later date the same way, whatever the action
    # (real cases: dividends PRECAM 18->19/07/2024, LLOYDSENT 22->25/08/2025, DIAMINESQ
    # 25->28/08/2025; NSE's corporate-actions export lists only the later date). The
    # withdrawal rule misses these: no Bc file fell between the old listing and its ex-date
    # (17/07/2024 was a holiday), or the ex-date's own file still listed it.
    by_purpose: dict[tuple, list[tuple]] = {}
    for k in resolved:
        by_purpose.setdefault((k[0], " ".join(k[2].split()).upper()), []).append(k)
    for keys in by_purpose.values():
        for k in keys:
            obs, ex = resolved[k][0], resolved[k][1]
            first = min(o[0] for o in obs)
            for k2 in keys:
                obs2, ex2 = resolved[k2][0], resolved[k2][1]
                if k2 != k and timedelta(0) < ex2 - ex <= RELIST_WINDOW \
                        and first < min(o[0] for o in obs2) <= ex + RELIST_WINDOW:
                    moved.add(k)
    if stats is not None:
        stats.update(superseded=0, withdrawn=0)
    fv_changes: dict[str, list[tuple[date, float]]] = {}
    for k, (obs, ex, _, _) in resolved.items():
        if sig[k] and k not in moved and (m := _FROM_FV.search(expand_nse_abbreviations(k[2]))):
            fv_changes.setdefault(k[0], []).append((ex, float(m.group(1))))

    def fv_on(symbol: str, d: date) -> float | None:
        if face_value_on is not None:
            at = face_value_on(symbol, d)
            return at.value if at is not None and at.reliable else None
        later = sorted(c for c in fv_changes.get(symbol, []) if c[0] > d)
        if later:
            return later[0][1]
        return (face_values or {}).get(symbol)

    out: list[CorporateAction] = []
    for (symbol, rec_or_ex, purpose), (obs, ex, has_ex, withdrawn) in resolved.items():
        if (withdrawn and (symbol, purpose) in live) or (symbol, rec_or_ex, purpose) in moved:
            # Same symbol and purpose relisted with another date: the revised listing replaces it
            # (real cases: POWERMECH, INOXWIND, VSTIND bonuses, 2024).
            if stats is not None:
                stats["superseded"] += 1
            continue
        if withdrawn and stats is not None:
            stats["withdrawn"] += 1
        known_by = min(o[0] for o in obs)
        record = next((o[3] for o in obs if o[3] is not None), None)
        review = not has_ex or withdrawn
        for a in parse_purpose(
            expand_nse_abbreviations(purpose), symbol=symbol, series="EQ", ex_date=ex, record_date=record,
            # Only rights (issue price) and percentage dividends use the face value.
            face_value=fv_on(symbol, ex) if _NEEDS_FV.search(expand_nse_abbreviations(purpose)) else None,
        ):
            d = {**a.to_dict(), "purpose_raw": purpose, "known_by": known_by, "source": "nse_bc"}
            # "2,50" may be a decimal comma (2.50) or a split number: never guess an amount.
            if review or _AMBIGUOUS_NUMBER.search(purpose):
                d["parse_status"] = "needs_review"
            out.append(CorporateAction(**d))
    return out


def actions_from_bc(df: pd.DataFrame, file_date: date) -> list[CorporateAction]:
    """Structured actions from one Bc file (see ``resolve_actions``)."""
    return resolve_actions([(file_date, df)])
