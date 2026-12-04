"""NSE corporate-actions website export (CF-CA-equities*.csv): validate, parse, reconcile.

The export is downloaded by hand from nseindia.com (Corporate Filings -> Corporate
Actions). Its exact layout has not yet been seen in this project, so it is validated
strictly before use and every deviation is reported instead of guessed around:

* the file is only read, never modified; its SHA-256 is taken before and after parsing
  and a pristine copy is archived under ``raw/nse/ca_export/`` (never overwritten);
* required columns (SYMBOL, PURPOSE, EX-DATE) must be present; missing optional and
  unexpected columns are listed;
* every row is accounted for: parsed, outside the equity series, or unusable (with the
  reason). A blank ex-date is never skipped silently: the record date is used and the
  action is marked needs_review, and a row with neither date is reported as unusable;
* unparseable dates fail validation and are listed.

Reconciliation (``reconcile_export``) compares the export with the actions already held
(Bc book-closure files and MCAP share-capital changes). Per action, keyed by symbol and
action type with ex-dates up to ``EX_DATE_WINDOW`` days apart:

* ``matched`` - same ex-date and same ratio/amount: nothing is inserted (no duplicate);
* ``confirms_held_needs_review`` - matched, but the held action awaited review: the
  export row is stored too, and the adjuster applies the event once;
* ``ex_date_conflict`` - same ratio/amount, different ex-date;
* ``value_conflict`` - same ex-date window, different ratio/amount;
* ``export_only`` - inserted as source ``nse_corporate_actions_export``;
* ``held_only`` - a held action inside the export's date range missing from the export.
Conflicting export rows are inserted as needs_review (never applied) so they stay visible.
"""
from __future__ import annotations

import csv
import hashlib
import io
import shutil
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

import pandas as pd

from aura.data.corporate_actions import (
    CorporateAction,
    _norm,
    _parse_date,
    _parse_float,
    expand_nse_abbreviations,
    parse_purpose,
)

SOURCE = "nse_corporate_actions_export"
REQUIRED = {"SYMBOL": "SYMBOL", "PURPOSE": "PURPOSE", "EXDATE": "EX-DATE"}
OPTIONAL = {
    "COMPANYNAME": "COMPANY NAME", "SERIES": "SERIES", "FACEVALUE": "FACE VALUE", "RECORDDATE": "RECORD DATE",
    "BCSTARTDATE": "BC START DATE", "BCENDDATE": "BC END DATE",
    "BOOKCLOSURESTARTDATE": "BOOK CLOSURE START DATE", "BOOKCLOSUREENDDATE": "BOOK CLOSURE END DATE",
    "NDSTARTDATE": "ND START DATE", "NDENDDATE": "ND END DATE", "ACTUALPAYMENTDATE": "ACTUAL PAYMENT DATE",
}
DATE_COLUMNS = ("EXDATE", "RECORDDATE", "BCSTARTDATE", "BCENDDATE", "BOOKCLOSURESTARTDATE",
                "BOOKCLOSUREENDDATE", "NDSTARTDATE", "NDENDDATE", "ACTUALPAYMENTDATE")
EQUITY_SERIES = ("EQ", "BE", "BZ")
EX_DATE_WINDOW = 3
VALUE_TOLERANCE = 0.005


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


@dataclass
class ExportValidation:
    path: str
    sha256: str
    size_bytes: int
    encoding: str
    header: list[str]
    missing_required: list[str]
    missing_optional: list[str]
    unexpected: list[str]
    rows: int
    bad_dates: list[tuple[int, str, str]] = field(default_factory=list)  # (line, column, value)
    blank_ex_date: int = 0
    no_date_at_all: int = 0
    duplicate_rows: int = 0
    series_counts: dict[str, int] = field(default_factory=dict)
    ex_date_range: tuple[date | None, date | None] = (None, None)

    @property
    def ok(self) -> bool:
        return not self.missing_required and not self.bad_dates and self.rows > 0

    def lines(self) -> list[str]:
        out = [
            f"file: {self.path}", f"sha256: {self.sha256}", f"size: {self.size_bytes} bytes, encoding {self.encoding}",
            f"header: {self.header}", f"data rows: {self.rows}",
            f"missing required columns: {self.missing_required or 'none'}",
            f"missing optional columns: {self.missing_optional or 'none'}",
            f"unexpected columns: {self.unexpected or 'none'}",
            f"series: {self.series_counts}", f"ex-date range: {self.ex_date_range[0]} .. {self.ex_date_range[1]}",
            f"rows with blank ex-date: {self.blank_ex_date} (record date used, needs_review)",
            f"rows with no ex-date and no record date: {self.no_date_at_all} (unusable, reported)",
            f"exact duplicate rows: {self.duplicate_rows}",
            f"unparseable dates: {len(self.bad_dates)}",
        ]
        out += [f"  line {ln} {col}: {val!r}" for ln, col, val in self.bad_dates[:50]]
        out.append(f"VALID: {self.ok}")
        return out


def _decode(raw: bytes) -> tuple[str, str]:
    for enc in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            return raw.decode(enc), enc
        except UnicodeDecodeError:
            continue
    raise ValueError("undecodable file")  # latin-1 never fails; kept for clarity


def _read(raw: bytes) -> tuple[pd.DataFrame, str]:
    text, enc = _decode(raw)
    rows = [r for r in csv.reader(io.StringIO(text)) if any(x.strip() for x in r)]
    if not rows:
        return pd.DataFrame(), enc
    header = [h.strip() for h in rows[0]]
    body = [[x.strip() for x in r] + [""] * (len(header) - len(r)) for r in rows[1:]]
    if any(len(r) > len(header) for r in body):
        bad = next(i for i, r in enumerate(body, start=2) if len(r) > len(header))
        raise ValueError(f"line {bad} has more fields than the header ({len(header)})")
    return pd.DataFrame(body, columns=header, dtype=str), enc


def validate_export(path: Path) -> ExportValidation:
    raw = path.read_bytes()
    df, enc = _read(raw)
    cols = {_norm(c): c for c in df.columns}
    known = set(REQUIRED) | set(OPTIONAL)
    v = ExportValidation(
        path=str(path), sha256=sha256_bytes(raw), size_bytes=len(raw), encoding=enc, header=list(df.columns),
        missing_required=[name for key, name in REQUIRED.items() if key not in cols],
        missing_optional=[name for key, name in OPTIONAL.items() if key not in cols
                          and not (key.startswith("BC") and "BOOKCLOSURE" + key[2:] in cols)
                          and not (key.startswith("BOOKCLOSURE") and "BC" + key[11:] in cols)],
        unexpected=[c for k, c in cols.items() if k not in known],
        rows=len(df),
    )
    if df.empty or v.missing_required:
        return v
    exs = []
    for i, row in enumerate(df.itertuples(index=False), start=2):
        rec = dict(zip(df.columns, row))
        parsed, failed = {}, set()
        for key in DATE_COLUMNS:
            if key in cols:
                try:
                    parsed[key] = _parse_date(rec[cols[key]])
                except ValueError:
                    failed.add(key)
                    v.bad_dates.append((i, cols[key], rec[cols[key]]))
        if parsed.get("EXDATE") is None and "EXDATE" not in failed:
            if parsed.get("RECORDDATE") is None:
                v.no_date_at_all += 1
            else:
                v.blank_ex_date += 1
        if parsed.get("EXDATE"):
            exs.append(parsed["EXDATE"])
    v.duplicate_rows = int(df.duplicated().sum())
    v.series_counts = (df[cols["SERIES"]].value_counts().to_dict() if "SERIES" in cols else {"(no column)": len(df)})
    if exs:
        v.ex_date_range = (min(exs), max(exs))
    return v


@dataclass
class ExportParse:
    actions: list[CorporateAction]
    non_equity_rows: int
    unusable: list[tuple[int, str]]  # (line, reason)
    duplicate_rows_dropped: int


def parse_export(path: Path) -> ExportParse:
    """Parse a validated export. The file is opened read-only and verified unchanged."""
    before = sha256_bytes(path.read_bytes())
    raw = path.read_bytes()
    df, _ = _read(raw)
    cols = {_norm(c): c for c in df.columns}
    missing = [n for k, n in REQUIRED.items() if k not in cols]
    if missing:
        raise ValueError(f"export is missing required columns {missing}; header {list(df.columns)}")
    dups = int(df.duplicated().sum())
    actions: list[CorporateAction] = []
    unusable: list[tuple[int, str]] = []
    non_equity = 0
    seen = set()
    for i, row in enumerate(df.itertuples(index=False), start=2):
        rec = dict(zip(df.columns, row))
        key = tuple(row)
        if key in seen:
            continue
        seen.add(key)
        series = rec[cols["SERIES"]].strip().upper() if "SERIES" in cols else "EQ"
        if series not in EQUITY_SERIES:
            non_equity += 1
            continue
        symbol = rec[cols["SYMBOL"]].strip()
        purpose = rec[cols["PURPOSE"]].strip()
        if not symbol or not purpose:
            unusable.append((i, "blank symbol or purpose"))
            continue
        try:
            ex = _parse_date(rec[cols["EXDATE"]])
            record = _parse_date(rec[cols["RECORDDATE"]]) if "RECORDDATE" in cols else None
        except ValueError as e:
            unusable.append((i, str(e)))
            continue
        review = False
        if ex is None:
            if record is None:
                unusable.append((i, f"no ex-date and no record date: {symbol} {purpose!r}"))
                continue
            ex, review = record, True
        fv = _parse_float(rec[cols["FACEVALUE"]]) if "FACEVALUE" in cols else None
        for a in parse_purpose(expand_nse_abbreviations(purpose), symbol=symbol, series="EQ", ex_date=ex,
                               record_date=record, face_value=fv):
            d = {**a.to_dict(), "purpose_raw": purpose, "source": SOURCE}
            if review:
                d["parse_status"] = "needs_review"
            actions.append(CorporateAction(**d))
    if sha256_bytes(path.read_bytes()) != before:
        raise RuntimeError(f"{path} changed while it was being read")
    return ExportParse(actions, non_equity, unusable, dups)


def archive_copy(path: Path, raw_dir: Path) -> Path:
    """Keep a pristine copy of the export under raw/nse/ca_export/; never overwrite."""
    digest = sha256_bytes(path.read_bytes())
    dest = raw_dir / "nse" / "ca_export" / f"{digest[:16]}_{path.name}"
    if not dest.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, dest)
    if sha256_bytes(dest.read_bytes()) != digest:
        raise RuntimeError(f"archived copy {dest} differs from {path}")
    return dest


IGNORED = ("other",)  # unparsed purposes: reported, never matched on value


def _value(a) -> float | None:
    for attr in ("price_ratio", "cash_amount"):
        v = a.get(attr) if isinstance(a, dict) else getattr(a, attr, None)
        if v is not None and not pd.isna(v):
            return float(v)
    return None


def _same_value(x: float | None, y: float | None) -> bool:
    if x is None or y is None:
        return x is None and y is None
    return abs(x - y) <= VALUE_TOLERANCE * max(abs(x), abs(y), 1e-9)


def reconcile_export(export: list[CorporateAction], held: pd.DataFrame,
                     aliases: dict[str, str] | None = None) -> tuple[list[dict], list[CorporateAction]]:
    """Compare export actions with held actions (other sources). Returns (report, to_insert)."""
    aliases = aliases or {}
    held = held[held["source"] != SOURCE] if "source" in held and not held.empty else held
    held = held.reset_index(drop=True)
    by_key: dict[tuple[str, str], list[int]] = {}
    for i, r in held.iterrows():
        by_key.setdefault((aliases.get(r["symbol"], r["symbol"]), r["action_type"]), []).append(i)
    used: set[int] = set()
    report: list[dict] = []
    insert: list[CorporateAction] = []
    for a in export:
        sym = aliases.get(a.symbol, a.symbol)
        cands = [i for i in by_key.get((sym, a.action_type), [])
                 if abs((held.at[i, "ex_date"] - a.ex_date).days) <= EX_DATE_WINDOW and i not in used]
        row = dict(symbol=a.symbol, action_type=a.action_type, export_ex_date=a.ex_date,
                   export_value=_value(a), export_purpose=a.purpose_raw, export_status=a.parse_status)
        same_val = [i for i in cands if _same_value(_value(held.loc[i].to_dict()), _value(a))]
        exact = [i for i in same_val if held.at[i, "ex_date"] == a.ex_date]
        pick = (exact or same_val or cands or [None])[0]
        if pick is not None:
            used.add(pick)
            h = held.loc[pick]
            row.update(held_source=h["source"], held_ex_date=h["ex_date"], held_value=_value(h.to_dict()),
                       held_purpose=h["purpose_raw"])
            status = "matched" if exact else ("ex_date_conflict" if same_val else "value_conflict")
            if status == "matched" and h.get("parse_status") == "needs_review" and a.parse_status != "needs_review":
                # The export confirms an action held only as needs_review (e.g. a Bc listing with
                # no ex-date). Store the confirmed row; the adjuster applies the event once.
                status = "confirms_held_needs_review"
                insert.append(a)
            row["status"] = status
            if status in ("ex_date_conflict", "value_conflict") and a.action_type not in IGNORED:
                insert.append(CorporateAction(**{**a.to_dict(), "parse_status": "needs_review"}))
        else:
            row["status"] = "export_only"
            insert.append(a)
        report.append(row)
    if export:
        lo, hi = min(a.ex_date for a in export), max(a.ex_date for a in export)
        export_symbols = {aliases.get(a.symbol, a.symbol) for a in export}
        for i, h in held.iterrows():
            if i in used or not (lo <= h["ex_date"] <= hi) or h["action_type"] in IGNORED:
                continue
            report.append(dict(symbol=h["symbol"], action_type=h["action_type"], held_ex_date=h["ex_date"],
                               held_value=_value(h.to_dict()), held_source=h["source"], held_purpose=h["purpose_raw"],
                               symbol_in_export=aliases.get(h["symbol"], h["symbol"]) in export_symbols,
                               status="held_only"))
    return report, insert
