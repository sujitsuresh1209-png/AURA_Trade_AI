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
import re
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
RELIST_WINDOW_DAYS = 10  # as nse_pr.RELIST_WINDOW: a relisting with a new date within this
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
    # One entry per data row of the file, so no row is ever dropped silently:
    # line, symbol, series, purpose, ex_date, face_value_current, disposition, actions, note.
    rows: list[dict] = field(default_factory=list)
    action_lines: list[int] = field(default_factory=list)  # file line of each action


# Dispositions of export rows (``ExportParse.rows``).
ROW_ACTIONS = "actions"  # produced one or more actions (including unparsed 'other')
ROW_NO_PRICE_EFFECT = "no_price_effect"  # AGM, buyback: no change to the price per share
ROW_NON_EQUITY = "non_equity_series"  # GS (government securities), IV (InvITs), RR (REITs)
ROW_DUPLICATE = "exact_duplicate"
ROW_UNUSABLE = "unusable"


def parse_export(path: Path, face_value_on=None) -> ExportParse:
    """Parse a validated export. The file is opened read-only and verified unchanged.

    The export's FACE VALUE column is the face value *today*, not on the ex-date (real
    file: SHRIRAMFIN's 2023 dividend rows say 2; it was 10 until 2025-01-10), so it is never
    used to price a rights issue. ``face_value_on(symbol, ex_date)`` returns a
    ``FaceValueAt``; a rights issue gets an issue price (face value + premium) only when
    that face value is reliable (MCAP-backed), otherwise it is needs_review."""
    before = sha256_bytes(path.read_bytes())
    raw = path.read_bytes()
    df, _ = _read(raw)
    cols = {_norm(c): c for c in df.columns}
    missing = [n for k, n in REQUIRED.items() if k not in cols]
    if missing:
        raise ValueError(f"export is missing required columns {missing}; header {list(df.columns)}")
    dups = int(df.duplicated().sum())
    actions: list[CorporateAction] = []
    action_lines: list[int] = []
    unusable: list[tuple[int, str]] = []
    rows: list[dict] = []
    non_equity = 0
    seen: dict[tuple, int] = {}
    for i, row in enumerate(df.itertuples(index=False), start=2):
        rec = dict(zip(df.columns, row))
        symbol = rec[cols["SYMBOL"]].strip()
        purpose = rec[cols["PURPOSE"]].strip()
        series = rec[cols["SERIES"]].strip().upper() if "SERIES" in cols else "EQ"
        info = dict(line=i, symbol=symbol, series=series, purpose=purpose, ex_date=rec[cols["EXDATE"]],
                    company_name=rec[cols["COMPANYNAME"]] if "COMPANYNAME" in cols else None,
                    record_date=None,
                    face_value_current=rec[cols["FACEVALUE"]] if "FACEVALUE" in cols else None,
                    disposition=None, actions=0, note="")
        rows.append(info)
        key = tuple(row)
        if key in seen:
            info.update(disposition=ROW_DUPLICATE, note=f"identical to line {seen[key]}")
            continue
        seen[key] = i
        if series not in EQUITY_SERIES:
            non_equity += 1
            info.update(disposition=ROW_NON_EQUITY, note=f"series {series}: not an equity share")
            continue
        if not symbol or not purpose:
            unusable.append((i, "blank symbol or purpose"))
            info.update(disposition=ROW_UNUSABLE, note="blank symbol or purpose")
            continue
        try:
            ex = _parse_date(rec[cols["EXDATE"]])
            record = _parse_date(rec[cols["RECORDDATE"]]) if "RECORDDATE" in cols else None
        except ValueError as e:
            unusable.append((i, str(e)))
            info.update(disposition=ROW_UNUSABLE, note=str(e))
            continue
        review = False
        if ex is None:
            if record is None:
                reason = f"no ex-date and no record date: {symbol} {purpose!r}"
                unusable.append((i, reason))
                info.update(disposition=ROW_UNUSABLE, note=reason)
                continue
            ex, review = record, True
        info["record_date"] = record
        text = expand_nse_abbreviations(purpose)
        fv, fv_note = None, ""
        if "right" in text.lower():
            at = face_value_on(symbol, ex) if face_value_on else None
            if at is not None and at.reliable:
                fv = at.value
            fv_note = f"face value on ex-date: {at.value if at else None} ({at.basis if at else 'not looked up'}"\
                      f"{'; ' + at.detail if at else ''})"
        produced = parse_purpose(text, symbol=symbol, series="EQ", ex_date=ex, record_date=record, face_value=fv)
        for a in produced:
            d = {**a.to_dict(), "purpose_raw": purpose, "source": SOURCE}
            if review:
                d["parse_status"] = "needs_review"
            actions.append(CorporateAction(**d))
            action_lines.append(i)
        info.update(disposition=ROW_ACTIONS if produced else ROW_NO_PRICE_EFFECT, actions=len(produced),
                    note=fv_note or ("" if produced else "meeting or buyback: no price adjustment"))
    if sha256_bytes(path.read_bytes()) != before:
        raise RuntimeError(f"{path} changed while it was being read")
    return ExportParse(actions, non_equity, unusable, dups, rows, action_lines)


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


_CAPITAL_REDUCTION = re.compile(r"cap(?:ital)?\.?\s*red", re.IGNORECASE)
UNADJUSTED_RECORD_WINDOW_DAYS = 31


def _same_unadjusted_record(sym, a: CorporateAction, held: pd.DataFrame, by_key: dict) -> int | None:
    """The held record of the same capital reduction, if any (both are 'other' actions).

    Candidates are found by security and also by symbol: a capital reduction falls in a
    trading gap, where the security of a date is ambiguous (real: EASTSILK last traded on
    2024-03-06 and relisted under a new ISIN on 2025-08-18; Bc dates the reduction
    2024-11-30, the export 2024-11-22)."""
    if a.action_type != "other" or not _CAPITAL_REDUCTION.search(a.purpose_raw or ""):
        return None
    same_symbol = [] if held.empty else \
        list(held.index[(held["symbol"] == a.symbol) & (held["action_type"] == "other")])
    for i in dict.fromkeys(by_key.get((sym, "other"), []) + same_symbol):
        if _CAPITAL_REDUCTION.search(str(held.at[i, "purpose_raw"])) \
                and abs((held.at[i, "ex_date"] - a.ex_date).days) <= UNADJUSTED_RECORD_WINDOW_DAYS:
            return i
    return None


def reconcile_export(export: list[CorporateAction], held: pd.DataFrame,
                     aliases: dict[str, str] | None = None,
                     key_of=None, line_of: dict[int, int] | None = None,
                     session_of=None) -> tuple[list[dict], list[CorporateAction]]:
    """Compare export actions with held actions (other sources). Returns (report, to_insert).

    ``key_of(symbol, ex_date)`` identifies the security, so the export's current symbol
    (e.g. TMPV) meets the Bc file's symbol at the time (TATAMOTORS). Without it,
    ``aliases`` maps symbols, else symbols are compared as written.

    Dividends are compared per security and ex-date as totals: the export lists an interim
    and a final dividend on one date as two rows, the Bc file sometimes as one.

    ``session_of(symbol, date)`` gives the first trading session of the security on or after
    ``date``. Two records whose dates differ but fall before the same session are one event:
    NSE suspends trading around a split, so the official ex-date can fall in the gap and a
    record inferred from prices carries the first session after it (real: DOLPHIN split,
    export ex-date 2024-01-25, no trade on 25-26 January, new ISIN on 2024-01-29)."""
    aliases = aliases or {}
    line_of = line_of or {}
    if key_of is None:
        def key_of(sym, _d):
            return aliases.get(sym, sym)
    held = held[held["source"] != SOURCE] if "source" in held and not held.empty else held
    held = held.reset_index(drop=True).copy()
    held["_key"] = [key_of(s, d) for s, d in zip(held["symbol"], held["ex_date"])] if not held.empty else []

    # Collapse dividends to one row per (security, ex-date) on both sides.
    def collapse_held(h: pd.DataFrame) -> pd.DataFrame:
        if h.empty:
            return h
        div = h[h["action_type"] == "dividend"]
        rest = h[h["action_type"] != "dividend"]
        parts = []
        for (_, _), g in div.groupby(["_key", "ex_date"], sort=False):
            # Only the confirmed rows count: a Bc listing NSE withdrew (needs_review) is never
            # applied, so it is not part of the amount actually used.
            ok = g[g["parse_status"] != "needs_review"]
            use = ok if not ok.empty else g
            r = use.iloc[0].copy()
            r["cash_amount"] = use["cash_amount"].sum(min_count=len(use))  # any unknown -> unknown
            r["purpose_raw"] = " | ".join(use["purpose_raw"].astype(str))
            r["parse_status"] = "needs_review" if ok.empty else "parsed"
            r["_amounts"] = [None if pd.isna(x) else float(x) for x in use["cash_amount"]]
            parts.append(r)
        out = pd.concat([rest, pd.DataFrame(parts)], ignore_index=True) if parts else rest.reset_index(drop=True)
        return out
    held = collapse_held(held)
    export_keyed = [(key_of(a.symbol, a.ex_date), a) for a in export]
    div_groups: dict[tuple, list[CorporateAction]] = {}
    items: list[tuple] = []  # (key, representative action, members)
    for k, a in export_keyed:
        if a.action_type == "dividend":
            div_groups.setdefault((k, a.ex_date), []).append(a)
        else:
            items.append((k, a, [a]))
    for (k, _), members in div_groups.items():
        cash = [m.cash_amount for m in members]
        total = sum(cash) if all(c is not None for c in cash) else None
        rep_ = CorporateAction(**{**members[0].to_dict(), "cash_amount": total,
                                  "purpose_raw": " | ".join(m.purpose_raw for m in members),
                                  "parse_status": "needs_review" if any(m.parse_status == "needs_review"
                                                                       for m in members) else "parsed"})
        items.append((k, rep_, members))

    by_key: dict[tuple, list[int]] = {}
    for i, r in held.iterrows():
        by_key.setdefault((r["_key"], r["action_type"]), []).append(i)
    used: set[int] = set()
    report: list[dict] = []
    insert: list[CorporateAction] = []
    def same_session(i, a) -> bool:
        if session_of is None or a.action_type not in ("split", "bonus", "consolidation", "rights", "demerger"):
            return False
        s1, s2 = session_of(a.symbol, a.ex_date), session_of(held.at[i, "symbol"], held.at[i, "ex_date"])
        return s1 is not None and s1 == s2

    def candidates(sym, a) -> list[int]:
        return [i for i in by_key.get((sym, a.action_type), [])
                if abs((held.at[i, "ex_date"] - a.ex_date).days) <= EX_DATE_WINDOW or same_session(i, a)]

    # Match in stages over all records, so that a nearby record cannot take a held event
    # whose exact counterpart comes later in the file (real: DVL's export lists Rs 3 on
    # 2023-09-12, which is Dhunseri Tea's dividend, and Rs 5 on 2023-09-13, which matches Bc).
    picks: dict[int, int] = {}
    for stage in ("exact", "same_session", "same_value", "nearby"):
        for n, (sym, a, _members) in enumerate(items):
            if n in picks:
                continue
            c = [i for i in candidates(sym, a) if i not in used]
            sv = [i for i in c if _same_value(_value(held.loc[i].to_dict()), _value(a))]
            sel = {"exact": [i for i in sv if held.at[i, "ex_date"] == a.ex_date],
                   "same_session": [i for i in sv if same_session(i, a)],
                   "same_value": sv, "nearby": c}[stage]
            if sel:
                picks[n] = sel[0]
                used.add(sel[0])

    for n, (sym, a, members) in enumerate(items):
        row = dict(symbol=a.symbol, security=sym, action_type=a.action_type, export_ex_date=a.ex_date,
                   export_value=_value(a), export_purpose=a.purpose_raw, export_status=a.parse_status,
                   export_rows=len(members), export_lines=[line_of[id(m)] for m in members if id(m) in line_of])
        pick = picks.get(n)
        same_val = [pick] if pick is not None and _same_value(_value(held.loc[pick].to_dict()), _value(a)) else []
        exact = [i for i in same_val if held.at[i, "ex_date"] == a.ex_date]
        gap = [i for i in same_val if i not in exact and same_session(i, a)]
        if pick is not None:
            h = held.loc[pick]
            row.update(held_symbol=h["symbol"], held_source=h["source"], held_ex_date=h["ex_date"],
                       held_value=_value(h.to_dict()), held_purpose=h["purpose_raw"],
                       held_status=h.get("parse_status"))
            status = "matched" if exact else ("ex_date_conflict" if same_val else "value_conflict")
            if not exact and pick in gap:
                # Same event, dated differently across a trading suspension. The export's
                # official ex-date is stored; the adjuster applies the event once, on the first
                # session (see dedupe_across_sources).
                status = "matched_same_session"
                insert += members
                row["status"] = status
                report.append(row)
                continue
            if status == "value_conflict" and a.action_type == "dividend" and a.cash_amount is not None \
                    and a.parse_status != "needs_review" and held.at[pick, "ex_date"] == a.ex_date:
                amounts = held.at[pick, "_amounts"] if "_amounts" in held else None
                amounts = amounts if isinstance(amounts, list) else [_value(h.to_dict())]
                if any(x is None for x in amounts):
                    # The held text has no readable amount (e.g. Bc "SPDV/DIVRS-525/160"): the
                    # export supplies it.
                    status = "export_completes_held"
                elif len(amounts) > 1 and any(_same_value(x, a.cash_amount) for x in amounts):
                    # The held source lists one dividend twice, once restated (real: INDIAGLYCO
                    # Rs 10 and Rs 5 per share across a 10->5 split; KOTYARK Rs 5 and Rs 0.4545
                    # across a 10:1 bonus). The export's single, final row is used.
                    status = "held_restated"
            if status in ("export_completes_held", "held_restated"):
                insert += members  # applied in place of the held rows (see dedupe_across_sources)
                row["status"] = status
                report.append(row)
                continue
            if status == "matched" and h.get("parse_status") == "needs_review" and a.parse_status != "needs_review":
                # The export confirms an action held only as needs_review (e.g. a Bc listing with
                # no ex-date). Store the confirmed row; the adjuster applies the event once.
                status = "confirms_held_needs_review"
                insert += members
            row["status"] = status
            if status in ("ex_date_conflict", "value_conflict") and a.action_type not in IGNORED:
                insert += [CorporateAction(**{**m.to_dict(), "parse_status": "needs_review"}) for m in members]
        elif (same := _same_unadjusted_record(sym, a, held, by_key)) is not None:
            # A capital reduction recorded by both sources, dated differently (the export's
            # first date vs the Bc file's revised one: EASTSILK 22-Nov vs 30-Nov-2024, MELSTAR
            # 16-Aug vs 30-Aug-2024). Neither is ever applied (no valid factor; see
            # reference/price_discontinuities.csv); the export row is attributed, not stored twice.
            h = held.loc[same]
            used.add(same)
            row.update(status="matched_unadjusted_record", held_symbol=h["symbol"], held_source=h["source"],
                       held_ex_date=h["ex_date"], held_purpose=h["purpose_raw"], held_status=h.get("parse_status"))
        else:
            near = [b for m, (k2, b, _) in enumerate(items) if m != n and m in picks and k2 == sym
                    and b.action_type == a.action_type
                    and (abs((b.ex_date - a.ex_date).days) <= EX_DATE_WINDOW
                         or (abs((b.ex_date - a.ex_date).days) <= RELIST_WINDOW_DAYS
                             and _same_value(_value(b), _value(a))))]
            if near:
                # The export keeps superseded records: AXITA's interim dividend under both its
                # first record date (13-Nov-2023) and the revised one (17-Nov-2023, NSE notice
                # An101123), and a Dhunseri Tea dividend filed under DVL next to DVL's own. An
                # export-only record beside a matched one of the same security is held for
                # review, never applied.
                row["status"] = "export_only_beside_matched"
                row["note"] = "; ".join(f"matched export record {b.ex_date} {b.purpose_raw!r}" for b in near)
                insert += [CorporateAction(**{**m.to_dict(), "parse_status": "needs_review"}) for m in members]
            else:
                row["status"] = "export_only"
                insert += members
        report.append(row)
    if export:
        lo, hi = min(a.ex_date for a in export), max(a.ex_date for a in export)
        export_keys = {k for k, _ in export_keyed}
        for i, h in held.iterrows():
            if i in used or not (lo <= h["ex_date"] <= hi) or h["action_type"] in IGNORED:
                continue
            report.append(dict(symbol=h["symbol"], security=h["_key"], action_type=h["action_type"],
                               held_symbol=h["symbol"], held_ex_date=h["ex_date"],
                               held_value=_value(h.to_dict()), held_source=h["source"],
                               held_purpose=h["purpose_raw"], held_status=h.get("parse_status"),
                               symbol_in_export=h["_key"] in export_keys, status="held_only"))
    return report, insert
