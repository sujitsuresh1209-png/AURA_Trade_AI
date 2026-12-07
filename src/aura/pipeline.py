"""Phase 1 workflows: ingest, rebuild derived tables, query, validate.

These functions are what the CLI calls; notebooks can call them directly too.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import psycopg

from aura.calendar import eod_available_at, now_ist, weekdays_between
from aura.config import Settings, reference_path
from aura.data import bhavcopy
from aura.data.adjust import adjust_prices
from aura.data.continuity import classify_days
from aura.data.corporate_actions import CorporateAction
from aura.data.http import PoliteClient, sha256_file
from aura.data.membership import (
    Membership,
    MembershipError,
    read_change_events,
    read_constituent_snapshot,
    reconstruct,
)
from aura.data.quality_report import summarise, write_report
from aura.data.securities import SymbolResolver, build_security_master_from_spans
from aura.data.validation import (
    Issue,
    check_duplicate_actions,
    check_isin_changes,
    check_source_conflicts,
    check_unexplained_price_jumps,
    share_capital_issues,
    validate_prices,
)
from aura.db import repository as repo

log = logging.getLogger(__name__)

SERIES_PRIORITY = {"EQ": 0, "BE": 1, "BZ": 2}


@dataclass
class IngestSummary:
    ok: list[date] = field(default_factory=list)
    not_found: list[date] = field(default_factory=list)
    skipped: list[date] = field(default_factory=list)
    failed: list[tuple[date, str]] = field(default_factory=list)
    rows: int = 0

    def __str__(self) -> str:
        return (
            f"{len(self.ok)} day(s) loaded ({self.rows} rows), {len(self.not_found)} with no file "
            f"(classified by `aura quality`), {len(self.skipped)} already attempted, {len(self.failed)} failed"
        )


def _store_day(conn: psycopg.Connection, settings: Settings, d: date, df: pd.DataFrame, fmt: str,
               url: str | None, sha: str | None, published_at=None) -> int:
    if df.empty:
        raise bhavcopy.BhavcopyFormatError(f"bhavcopy for {d} has no rows")
    dates = set(df["trade_date"])
    if dates != {d}:
        raise bhavcopy.BhavcopyFormatError(f"file for {d} contains dates {sorted(dates)}")
    kept = bhavcopy.filter_series(df, settings.series_filter)
    n = repo.upsert_prices(conn, kept)
    repo.record_source_file(
        conn, trade_date=d, source="nse_bhavcopy", status="ok", source_format=fmt, url=url,
        sha256=sha, row_count=len(kept), available_at=eod_available_at(d, settings.eod_available_time),
        published_at=published_at,
    )
    return n


def ingest_bhavcopy_range(
    conn: psycopg.Connection,
    settings: Settings,
    start: date,
    end: date,
    *,
    include_weekends: bool = False,
    refresh: bool = False,
    client: PoliteClient | None = None,
) -> IngestSummary:
    """Download (or reuse cached) bhavcopies for ``start..end`` and load them. Resumable:
    dates already loaded are skipped unless ``refresh``. Each day commits separately."""
    from aura.sealed import guard_ingest_range

    guard_ingest_range(conn, start, end, "bhavcopies")
    client = client or PoliteClient(
        settings.request_delay_seconds, settings.request_timeout_seconds, settings.max_retries
    )
    done = repo.attempted_dates(conn)
    today = now_ist().date()
    summary = IngestSummary()
    for d in weekdays_between(start, end, include_weekends):
        if d > today:
            break
        if not refresh and d in done:
            summary.skipped.append(d)
            continue
        try:
            outcome = bhavcopy.download(client, settings.raw_dir, d, refresh=refresh)
            if outcome.status == "not_found":
                # Today's file may simply not be published yet: don't record it as a holiday.
                if d < today:
                    repo.record_source_file(conn, trade_date=d, source="nse_bhavcopy", status="not_found")
                    summary.not_found.append(d)
                conn.commit()
                continue
            df = bhavcopy.read_zip(outcome.fetch.path)
            summary.rows += _store_day(conn, settings, d, df, outcome.source_format,
                                       outcome.fetch.url, outcome.fetch.sha256, outcome.fetch.last_modified)
            conn.commit()
            summary.ok.append(d)
            log.info("loaded %s (%s)", d, outcome.source_format)
        except Exception as exc:  # keep going; report at the end
            conn.rollback()
            summary.failed.append((d, f"{type(exc).__name__}: {exc}"))
            log.error("failed %s: %s", d, exc)
    verify_calendar(conn, settings)
    return summary


def ingest_bhavcopy_files(conn: psycopg.Connection, settings: Settings, paths: list[Path]) -> IngestSummary:
    """Load bhavcopy zips (or CSVs) downloaded by hand, e.g. from the NSE website."""
    summary = IngestSummary()
    for path in sorted(paths):
        try:
            if path.suffix.lower() == ".zip":
                df = bhavcopy.read_zip(path)
            else:
                df = bhavcopy.parse_csv(path.read_bytes())
            d = df["trade_date"].iloc[0]
            summary.rows += _store_day(conn, settings, d, df, df["source_format"].iloc[0],
                                       f"file://{path.name}", sha256_file(path))
            conn.commit()
            summary.ok.append(d)
        except Exception as exc:
            conn.rollback()
            summary.failed.append((date.min, f"{path.name}: {type(exc).__name__}: {exc}"))
    verify_calendar(conn, settings)
    return summary


def verify_calendar(conn: psycopg.Connection, settings: Settings | None = None) -> dict[str, int]:
    """Rebuild the trading calendar, measure price continuity between consecutive sessions
    and classify every no-file date as a verified holiday, missing data or unverified."""
    repo.rebuild_calendar(conn)
    if settings is not None:
        repo.recompute_available_at(conn, settings.eod_available_time)
    continuity = repo.compute_continuity(conn)
    repo.replace_continuity(conn, continuity)
    classes = classify_days(repo.attempted_dates(conn), continuity)
    repo.set_day_classifications(conn, classes)
    conn.commit()
    counts: dict[str, int] = {}
    for c in classes.values():
        counts[c] = counts.get(c, 0) + 1
    return counts


class SecurityKeys:
    """Identify securities across symbol changes, from the security master.

    NSE's corporate-actions export names each company by its symbol *today* (TMPV, MONTEIL,
    HEGAM); the Bc files and the price data use the symbol of the day (TATAMOTORS, LAL,
    HEG). Actions are stored under the symbol of their ex-date."""

    def __init__(self, master: pd.DataFrame):
        self.master = master
        self.resolver = SymbolResolver(master) if not master.empty else None
        self._spans = {s: g for s, g in master.groupby("symbol")} if not master.empty else {}
        self._by_sec = master.groupby("security_id")["symbol"].apply(lambda x: list(dict.fromkeys(x))).to_dict() \
            if not master.empty else {}

    def key(self, symbol: str, d: date):
        sid = self.resolver.resolve(symbol, d) if self.resolver else None
        return int(sid) if sid is not None else f"symbol:{symbol}"

    def symbols_of(self, symbol: str, d: date) -> list[str]:
        sid = self.resolver.resolve(symbol, d) if self.resolver else None
        return [symbol] + [s for s in self._by_sec.get(sid, []) if s != symbol]

    def current_to_at(self, symbol: str, d: date) -> tuple[str, int | None]:
        """Today's symbol -> (symbol traded under on ``d``, security_id)."""
        spans = self._spans.get(symbol)
        if spans is None:
            return symbol, None
        sid = int(spans.sort_values("last_date").iloc[-1]["security_id"])  # the symbol's current holder
        return (self.resolver.symbol_on(sid, d) or symbol), sid


def session_lookup(conn: psycopg.Connection, keys: SecurityKeys):
    """``session_of(symbol, d)``: the security's first trading session on or after ``d``."""
    import bisect

    cache: dict[tuple, list] = {}

    def session_of(symbol: str, d: date):
        syms = tuple(keys.symbols_of(symbol, d))
        if syms not in cache:
            cache[syms] = sorted(r[0] for r in conn.execute(
                "SELECT DISTINCT trade_date FROM eod_prices_raw WHERE symbol = ANY(%s)", (list(syms),)))
        ss = cache[syms]
        i = bisect.bisect_left(ss, d)
        return ss[i] if i < len(ss) else None

    return session_of


def face_value_history(conn: psycopg.Connection, keys: SecurityKeys,
                       extra_actions: pd.DataFrame | None = None):
    """``FaceValueHistory`` from MCAP, every held split/consolidation (all sources), the
    stored export rows, and ``extra_actions`` (actions about to be stored)."""
    from aura.data.face_value import FaceValueHistory, fv_changes_from_actions

    held = repo.load_corporate_actions(conn)
    export_rows = conn.execute(
        "SELECT symbol_at_ex_date, ex_date, purpose FROM ca_export_rows "
        "WHERE disposition = 'actions' AND symbol_at_ex_date IS NOT NULL "
        "AND (purpose ILIKE '%%split%%' OR purpose ILIKE '%%consolidation%%')"
    ).fetchall()
    exp = pd.DataFrame(
        [(s, d, p, "split" if "split" in p.lower() else "consolidation", "nse_corporate_actions_export")
         for s, d, p in export_rows],
        columns=["symbol", "ex_date", "purpose_raw", "action_type", "source"])
    frames = [f for f in (held, exp, extra_actions) if f is not None and not f.empty]
    allacts = pd.concat([f[["symbol", "ex_date", "purpose_raw", "action_type", "source"]] for f in frames],
                        ignore_index=True) if frames else pd.DataFrame(
        columns=["symbol", "ex_date", "purpose_raw", "action_type", "source"])
    sc = repo.load_share_capital(conn)
    return FaceValueHistory(sc[["trade_date", "symbol", "face_value"]], fv_changes_from_actions(allacts),
                            symbols_of=keys.symbols_of)


def warn_if_no_face_value_evidence(conn: psycopg.Connection, actions) -> int:
    """Rights issues are priced only with an MCAP-backed face value, so loading actions
    before ``aura build securities`` and ``aura ingest mcap`` leaves them needs_review. Say
    so loudly; returns the number of rights issues left without an issue price."""
    unpriced = sum(a.action_type == "rights" and a.cash_amount is None for a in actions)
    empty = [name for name, sql in (("share_capital (aura ingest mcap)", "SELECT 1 FROM share_capital LIMIT 1"),
                                    ("security_listings (aura build securities)",
                                     "SELECT 1 FROM security_listings LIMIT 1"))
             if conn.execute(sql).fetchone() is None]
    if unpriced and empty:
        log.warning("%d rights issue(s) have no issue price because %s is empty: load it, then re-run "
                    "this ingest", unpriced, " and ".join(empty))
    return unpriced


def ingest_corporate_actions(conn: psycopg.Connection, path: Path, settings: Settings) -> dict:
    """Validate, parse and reconcile an NSE corporate-actions export (CF-CA-equities*.csv).

    * The file is never modified; a pristine copy is archived. Nothing is stored unless
      validation passes.
    * Every row of the file is stored in ``ca_export_rows`` with its disposition (actions,
      meeting/buyback, non-equity series, exact duplicate, unusable) and, for actions, how it
      reconciled with the held sources (Bc, MCAP, announcements).
    * Export symbols are today's symbols; each action is matched, and stored, under the
      symbol its security traded under on the ex-date.
    * Only export actions that add something go into ``corporate_actions``: events no other
      source holds, confirmations of events held as needs_review, and conflicts (stored as
      needs_review, never applied unless prices confirm them). An event already held is not
      inserted again, so nothing is adjusted twice.
    * Rights issues are priced with the face value on the ex-date from MCAP, never the
      export's FACE VALUE column (today's value).

    Reports: reports/ca_export_validation.txt, ca_export_reconciliation.csv,
    ca_export_rows.csv."""
    from aura.data import nse_export

    reports = settings.reports_dir
    reports.mkdir(parents=True, exist_ok=True)
    v = nse_export.validate_export(path)
    (reports / "ca_export_validation.txt").write_text("\n".join(v.lines()) + "\n")
    result: dict = {"valid": v.ok, "sha256": v.sha256, "rows": v.rows, "validation": v}
    if not v.ok:
        return result
    archived = nse_export.archive_copy(path, settings.raw_dir)
    keys = SecurityKeys(repo.load_security_master(conn))

    # Pass 1 (no face values): the export's own splits and consolidations, under the
    # symbol of their ex-date, so rights after them are priced with the right face value.
    first = nse_export.parse_export(path)
    fv_acts = pd.DataFrame([
        {**a.to_dict(), "symbol": keys.current_to_at(a.symbol, a.ex_date)[0]}
        for a in first.actions if a.action_type in ("split", "consolidation")
    ])
    history = face_value_history(conn, keys, fv_acts)

    def fv_on(symbol: str, d: date):
        return history.on(keys.current_to_at(symbol, d)[0], d)

    parsed = nse_export.parse_export(path, face_value_on=fv_on)
    warn_if_no_face_value_evidence(conn, parsed.actions)
    actions: list[CorporateAction] = []
    line_of: dict[int, int] = {}
    for a, line in zip(parsed.actions, parsed.action_lines):
        at, _ = keys.current_to_at(a.symbol, a.ex_date)
        b = CorporateAction(**{**a.to_dict(), "symbol": at})
        actions.append(b)
        line_of[id(b)] = line
    lo, hi = v.ex_date_range
    held = repo.load_corporate_actions(conn)
    # Re-ingesting an export replaces earlier export rows in its date range only.
    removed = conn.execute(
        "DELETE FROM corporate_actions WHERE source = %s AND ex_date BETWEEN %s AND %s",
        (nse_export.SOURCE, lo, hi),
    ).rowcount if lo else 0
    report, insert = nse_export.reconcile_export(actions, held, key_of=keys.key, line_of=line_of,
                                                 session_of=session_lookup(conn, keys))
    inserted = repo.insert_corporate_actions(conn, insert)

    # Every row of the file, with its disposition and reconciliation.
    rec_by_line: dict[int, dict] = {}
    for r in report:
        for ln in r.get("export_lines", []):
            rec_by_line.setdefault(ln, r)
    stored = []
    for r in parsed.rows:
        try:
            exd = nse_export._parse_date(r["ex_date"])
        except ValueError:
            exd = None
        at, sid = keys.current_to_at(r["symbol"], exd) if exd else (None, None)
        rr = rec_by_line.get(r["line"], {})
        stored.append(dict(
            file_sha256=v.sha256, line=r["line"], symbol=r["symbol"], symbol_at_ex_date=at, security_id=sid,
            company_name=r.get("company_name"), series=r["series"], purpose=r["purpose"],
            face_value_current=r["face_value_current"], ex_date=exd, record_date=r.get("record_date"),
            disposition=r["disposition"], actions=r["actions"], reconciliation=rr.get("status"),
            held_source=rr.get("held_source"), held_ex_date=rr.get("held_ex_date"), note=r["note"]))
    conn.execute("DELETE FROM ca_export_rows WHERE file_sha256 = %s", (v.sha256,))
    with conn.cursor() as cur:
        cols = list(stored[0]) if stored else []
        for d in stored:
            cur.execute(f"INSERT INTO ca_export_rows ({', '.join(cols)}) VALUES ({', '.join(['%s'] * len(cols))})",
                        [None if (isinstance(x, float) and pd.isna(x)) else x for x in d.values()])
    conn.commit()
    rep = pd.DataFrame(report)
    rep.to_csv(reports / "ca_export_reconciliation.csv", index=False)
    pd.DataFrame(stored).to_csv(reports / "ca_export_rows.csv", index=False)
    if parsed.unusable:
        pd.DataFrame(parsed.unusable, columns=["line", "reason"]).to_csv(reports / "ca_export_unusable_rows.csv",
                                                                         index=False)
    dispositions = pd.Series([r["disposition"] for r in parsed.rows]).value_counts().to_dict()
    result.update(
        archived=str(archived), actions=len(parsed.actions), non_equity_rows=parsed.non_equity_rows,
        unusable_rows=len(parsed.unusable), duplicate_rows=parsed.duplicate_rows_dropped,
        previous_rows_replaced=removed, inserted=inserted, rows_by_disposition=dispositions,
        needs_review=sum(a.parse_status == "needs_review" for a in insert),
        **(rep["status"].value_counts().to_dict() if not rep.empty else {}),
    )
    return result


def ingest_corporate_actions_archive(
    conn: psycopg.Connection, settings: Settings, start: date, end: date, client: PoliteClient | None = None,
) -> dict[str, int]:
    """Corporate actions from NSE's daily book-closure files (official archive).

    Downloads any missing Bc file for the weekdays in ``start..end``, then resolves actions
    over every cached Bc file, so an ex-date revised in a later file replaces the earlier one
    and is never kept as a second action."""
    import re as _re

    from aura.data import nse_pr

    client = client or PoliteClient(
        settings.request_delay_seconds, settings.request_timeout_seconds, settings.max_retries
    )
    fetched = 0
    for d in weekdays_between(start, end):
        if nse_pr.fetch_bc(client, settings.raw_dir, d) is not None:
            fetched += 1
    frames = []
    for path in sorted((settings.raw_dir / "nse" / "pr_bc").glob("*/Bc*.csv")):
        m = _re.fullmatch(r"Bc(\d{2})(\d{2})(\d{2})\.csv", path.name)
        if m:
            frames.append((date(2000 + int(m[3]), int(m[2]), int(m[1])), nse_pr.read_bc(path)))
    try:
        face_values = nse_pr.read_equity_list(nse_pr.fetch_equity_list(client, settings.raw_dir, date.today()))
    except Exception as e:  # rights then stay needs_review; say so rather than fail the ingest
        log.warning("NSE equity list unavailable (%s): rights issue prices unknown", e)
        face_values = {}
    stats: dict = {}
    # Pass 1 finds the Bc splits and consolidations; pass 2 prices rights issues with the face
    # value on the ex-date, backed by MCAP (never today's face value; see aura.data.face_value).
    first = nse_pr.resolve_actions(frames, {}, face_values)
    keys = SecurityKeys(repo.load_security_master(conn))
    history = face_value_history(conn, keys, pd.DataFrame([a.to_dict() for a in first
                                                           if a.action_type in ("split", "consolidation")]))
    actions = nse_pr.resolve_actions(frames, stats, face_values, face_value_on=history.on)
    warn_if_no_face_value_evidence(conn, actions)
    # Bc-derived rows are rebuilt from scratch, so a listing superseded or revised since the
    # last run cannot linger as a second action. Rows from other sources are untouched.
    removed = conn.execute("DELETE FROM corporate_actions WHERE source = 'nse_bc'").rowcount
    inserted = repo.insert_corporate_actions(conn, actions)
    conn.commit()
    return {
        "files_in_range": fetched, "files_read": len(frames), "actions": len(actions), "inserted": inserted,
        "needs_review": sum(a.parse_status == "needs_review" for a in actions), "previous_rows_replaced": removed,
        "superseded": stats["superseded"], "withdrawn": stats["withdrawn"],
        "rights_without_issue_price": sum(a.action_type == "rights" and a.cash_amount is None for a in actions),
    }


SUPPLEMENT_PATH = Path(__file__).resolve().parents[2] / "reference" / "corporate_actions_supplement.csv"
SUPPLEMENT_COLUMNS = ["symbol", "ex_date", "record_date", "action_type", "price_ratio", "purpose",
                      "ex_date_basis", "evidence"]
_SUPPLEMENT_TYPES = {"split", "bonus", "consolidation"}


def ingest_supplement(conn: psycopg.Connection, path: Path | None = None) -> dict:
    """Share-count actions missing from the Bc files (and, for these dates, from MCAP),
    each documented by hand from NSE files: reference/corporate_actions_supplement.csv.

    Each row states the action type and price ratio explicitly, with its evidence. Rows
    whose ex-date is the announced record date are ``parsed``; rows whose ex-date or ratio
    had to be inferred (price move, first session with a new ISIN) are ``needs_review``:
    applied only when the prices confirm them, and listed in the quality report."""
    path = path or reference_path("corporate_actions_supplement.csv", SUPPLEMENT_PATH)
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    if list(df.columns) != SUPPLEMENT_COLUMNS:
        raise ValueError(f"{path}: expected columns {SUPPLEMENT_COLUMNS}, got {list(df.columns)}")
    actions = []
    for r in df.itertuples(index=False):
        if not r.evidence.strip():
            raise ValueError(f"{path}: {r.symbol} {r.ex_date} has no evidence")
        if r.action_type not in _SUPPLEMENT_TYPES:
            raise ValueError(f"{path}: {r.symbol}: action_type must be one of {sorted(_SUPPLEMENT_TYPES)}")
        ratio = float(r.price_ratio)
        if not ratio > 0 or (r.action_type == "consolidation") != (ratio < 1):
            raise ValueError(f"{path}: {r.symbol}: implausible price_ratio {r.price_ratio} for {r.action_type}")
        ex = date.fromisoformat(r.ex_date)
        record = date.fromisoformat(r.record_date) if r.record_date else None
        status = "parsed" if r.ex_date_basis == "record_date_announced" and record == ex else "needs_review"
        actions.append(CorporateAction(
            symbol=r.symbol, series="EQ", ex_date=ex, action_type=r.action_type, purpose_raw=r.purpose,
            record_date=record, price_ratio=ratio, parse_status=status, source="nse_announcement"))
    removed = conn.execute("DELETE FROM corporate_actions WHERE source = 'nse_announcement'").rowcount
    inserted = repo.insert_corporate_actions(conn, actions)
    conn.commit()
    return {"rows": len(df), "actions": len(actions), "inserted": inserted, "previous_rows_replaced": removed,
            "needs_review": sum(a.parse_status == "needs_review" for a in actions)}


def ingest_share_capital(conn: psycopg.Connection, settings: Settings, start: date | None = None,
                         end: date | None = None, client: PoliteClient | None = None) -> dict:
    """Face value and issue size from the MCAP files in NSE's PR bundles.

    With ``start``/``end`` (and network access), any missing MCAP file for a loaded session in
    that range is downloaded first. Every cached file is then (re)loaded."""
    from aura.data import nse_pr

    fetched = absent = 0
    if start is not None and end is not None:
        client = client or PoliteClient(
            settings.request_delay_seconds, settings.request_timeout_seconds, settings.max_retries
        )
        for d in repo.load_calendar(conn):
            if start <= d <= end:
                if nse_pr.fetch_mcap(client, settings.raw_dir, d) is None:
                    absent += 1
                else:
                    fetched += 1
    paths = sorted((settings.raw_dir / "nse" / "pr_mcap").glob("*/MCAP*.csv.gz"))
    rows = 0
    first = last = None
    for path in paths:
        df = nse_pr.read_mcap(path)
        rows += repo.upsert_share_capital(conn, df)
        if not df.empty:
            d0 = df["trade_date"].min()
            first = d0 if first is None else min(first, d0)
            last = d0 if last is None else max(last, d0)
    conn.commit()
    return {"files_available": fetched, "sessions_without_mcap": absent, "files_loaded": len(paths),
            "rows": rows, "first_date": first, "last_date": last}


def ingest_index_levels(conn: psycopg.Connection, settings: Settings, start: date, end: date,
                        client: PoliteClient | None = None, download: bool = True) -> dict:
    """NSE's daily index file for every loaded session in start..end (downloaded if missing and
    ``download``), validated and stored. A session with no file is listed, never filled in."""
    from aura.sealed import guard_ingest_range

    guard_ingest_range(conn, start, end, "index levels")
    from aura.data import index_levels

    client = client or PoliteClient(settings.request_delay_seconds, settings.request_timeout_seconds,
                                    settings.max_retries)
    exceptions = index_levels.read_exceptions()
    row_exceptions = index_levels.read_row_exceptions()
    loaded, missing, invalid, rejected_rows, rows = [], [], [], [], 0
    for d in repo.load_calendar(conn):
        if not start <= d <= end:
            continue
        path = index_levels.cache_path(settings.raw_dir, d)
        if not path.is_file() and download:
            path = index_levels.fetch(client, settings.raw_dir, d)
        if path is None or not path.is_file():
            missing.append(d)
            continue
        try:
            df = index_levels.read(path, expected=d, written_as=exceptions.get(d),
                                   drop_rows=row_exceptions.get(d))
        except index_levels.IndexFileError as e:
            invalid.append((d, str(e)))
            continue
        rejected_rows += [(d, r) for r in df.attrs.get("rejected_rows", [])]
        rows += repo.upsert_index_levels(conn, df, sha256_file(path))
        loaded.append(d)
    conn.commit()
    breaks = pd.DataFrame()
    if loaded:
        nifty = repo.load_index_levels(conn, index_levels.FILE_NAMES["NIFTY 50"], min(loaded), max(loaded))
        breaks = index_levels.points_change_breaks(nifty, explained=index_levels.read_change_exceptions())
    return {"sessions_loaded": len(loaded), "sessions_without_file": missing, "invalid_files": invalid,
            "rejected_rows": rejected_rows, "nifty50_points_change_breaks": breaks, "rows": rows}


def reconcile_share_capital(conn: psycopg.Connection, settings: Settings) -> dict:
    """Compare MCAP share-count changes with recorded actions; store nse_mcap actions.

    nse_mcap rows are rebuilt from scratch each run. Writes the full reconciliation to
    reports/share_capital_reconciliation.csv."""
    from aura.data import share_capital as shc

    sc = repo.load_share_capital(conn)
    if sc.empty:
        return {"changes": 0, "report": None}
    lo, hi = sc["trade_date"].min(), sc["trade_date"].max()
    changes = shc.detect_share_changes(sc)
    actions = repo.load_corporate_actions(conn)
    symbols = sorted({c.symbol for c in changes})
    prices = repo.load_prices(conn, symbols=symbols, start=lo - timedelta(days=15), end=hi) if symbols else pd.DataFrame()
    report, new = shc.reconcile(changes, actions, prices, coverage=(lo, hi), present_symbols=set(sc["symbol"]))
    removed = conn.execute("DELETE FROM corporate_actions WHERE source = %s", (shc.SOURCE,)).rowcount
    inserted = repo.insert_corporate_actions(conn, new)
    conn.commit()
    out = settings.reports_dir / "share_capital_reconciliation.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    rep = pd.DataFrame(report)
    rep.to_csv(out, index=False)
    counts = rep["status"].value_counts().to_dict() if not rep.empty else {}
    return {"coverage": (lo, hi), "changes": len(changes), "previous_rows_replaced": removed,
            "inserted": inserted, **counts, "report": str(out)}


# Share-count actions the adjuster can resolve. Only these explain a price jump (or an
# adjusted PREVCLOSE); an unparsed "other" (merger, capital reduction, ...) must not silence it.
_RESOLVABLE = {"split", "bonus", "consolidation"}
_FALLBACK_RESOLVABLE = {"rights", "demerger"}  # adjusted via TERP / the Special Pre-Open price


def explained_action_dates(actions: pd.DataFrame) -> set:
    if actions.empty:
        return set()
    ok = (actions["action_type"].isin(_RESOLVABLE) & (actions["parse_status"] == "parsed")) | \
        actions["action_type"].isin(_FALLBACK_RESOLVABLE)
    a = actions[ok]
    return set(zip(a["symbol"], a["ex_date"]))


def rebuild_securities(conn: psycopg.Connection) -> int:
    master = build_security_master_from_spans(repo.price_listing_spans(conn))
    n = repo.replace_security_listings(conn, master)
    conn.commit()
    return n


def load_index_inputs(
    conn: psycopg.Connection, index_name: str, snapshot_path: Path | None, as_of: date | None,
    changes_path: Path | None,
) -> None:
    if snapshot_path is not None:
        if as_of is None:
            raise ValueError("--as-of is required with a snapshot file")
        repo.replace_snapshot(conn, index_name, as_of, read_constituent_snapshot(snapshot_path))
    if changes_path is not None:
        events = [e for e in read_change_events(changes_path) if e.index_name == index_name]
        repo.insert_change_events(conn, events)
    conn.commit()


def rebuild_membership(
    conn: psycopg.Connection, index_name: str, coverage_start: date, expected_size: int | None = None
) -> list[str]:
    snap = repo.latest_snapshot(conn, index_name)
    if snap is None:
        raise MembershipError(f"no constituent snapshot loaded for {index_name}")
    as_of, symbols = snap
    master = repo.load_security_master(conn)
    if master.empty:
        raise MembershipError("security master is empty: load prices and run `aura build securities` first")
    resolver = SymbolResolver(master)
    intervals, warnings = reconstruct(
        index_name, symbols, as_of, repo.load_change_events(conn, index_name), coverage_start,
        resolver=resolver.resolve, expected_size=expected_size,
    )
    repo.replace_membership(conn, index_name, intervals, coverage_start, as_of)
    conn.commit()
    return warnings


DEFAULT_SIZE_EXCEPTIONS = Path("reference/nifty50_size_exceptions.csv")


def load_membership_object(conn: psycopg.Connection, index_name: str) -> Membership:
    loaded = repo.load_membership(conn, index_name)
    if loaded is None:
        raise MembershipError(f"membership for {index_name} not built yet")
    return Membership(*loaded)


def check_universe(
    conn: psycopg.Connection, index_name: str, start: date, end: date, expected_size: int = 50,
    exceptions_path: Path = DEFAULT_SIZE_EXCEPTIONS, adjust: str = "total",
) -> list:
    """Run the backtest gate for ``start..end``; returns the size periods checked.

    Raises MembershipError when membership is not fully verified, PriceDiscontinuityError
    when a member's prices span a listed discontinuity, and UnverifiedAdjustmentError when
    a member's ``adjust``-mode prices would span a corporate action whose adjustment is not
    verified (aura.data.event_verification), and PriceCoverageError when a listed member
    has no price on a session."""
    from aura.data.membership import (
        assert_universe_verified,
        read_size_exceptions,
        size_periods,
    )

    m = load_membership_object(conn, index_name)
    exceptions = read_size_exceptions(exceptions_path) if exceptions_path.is_file() else []
    assert_universe_verified(m, start, end, expected_size, exceptions)
    assert_no_member_discontinuity(conn, m, start, end)
    assert_no_member_unverified_event(conn, m, start, end, adjust)
    assert_member_price_coverage(conn, m, start, end)
    return [p for p in size_periods(m, expected_size, exceptions)
            if p.start_date <= end and (p.end_date is None or p.end_date > start)]


def assert_no_member_discontinuity(conn: psycopg.Connection, membership, start: date, end: date,
                                   path: Path | None = None) -> None:
    """Refuse a backtest range in which an index member's prices span a discontinuity
    that has no valid adjustment (reference/price_discontinuities.csv)."""
    from aura.data.discontinuities import PriceDiscontinuityError, read_discontinuities

    discs = read_discontinuities(path)
    if not discs:
        return
    resolver = SymbolResolver(repo.load_security_master(conn))
    bad = []
    for d in discs:
        if not d.crossed_by(start, end):
            continue
        # The security on each side: a relisting can be a new security under a new symbol.
        sides = [(d.symbol_before, d.last_before), (d.symbol, d.first_after)]
        if any(start <= x <= end and (sid := resolver.resolve(sym, x)) is not None
               and sid in membership.members_on(x) for sym, x in sides):
            bad.append(d.describe())
    if bad:
        raise PriceDiscontinuityError(
            f"index members have unadjustable price breaks in {start}..{end}: {'; '.join(bad)}")


def member_spans(membership, start: date, end: date) -> dict:
    """For each security that is an index member at some date in ``start..end``: the part of
    the range whose prices a backtest may use, from ``start`` (look-back included) to the
    last date of membership in the range."""
    out: dict = {}
    for iv in membership.intervals:
        if iv.start_date > end or (iv.end_date is not None and iv.end_date <= start):
            continue
        last = end if iv.end_date is None else min(end, iv.end_date)
        out[iv.key] = max(out.get(iv.key, start), last)
    return out


def member_events(conn: psycopg.Connection, membership, start: date, end: date, adjust: str = "total",
                  evidence: _Evidence | None = None) -> pd.DataFrame:
    """Classified events of every member security whose usable span in ``start..end``
    contains them; ``restricts`` marks the ones a backtest may not span."""
    from aura.data.event_verification import restricts, spans

    evidence = evidence or _Evidence(conn)
    master = repo.load_security_master(conn)
    frames = []
    for sid, last in member_spans(membership, start, end).items():
        _, raw, actions = _security_inputs(conn, sid, master)
        raw = raw[raw["trade_date"] <= last]
        ev = classify_events(raw, actions, evidence, sid)
        if ev.empty:
            continue
        first = raw.loc[raw["trade_date"] >= start, "trade_date"].min() if not raw.empty else None
        ev = ev[[first is not None and not pd.isna(first) and spans(first, last, x) for x in ev["session"]]]
        if ev.empty:
            continue
        frames.append(ev.assign(span_end=last, restricts=[restricts(s, adjust) for s in ev["status"]]))
    cols = EVENT_COLUMNS + ["span_end", "restricts"]
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame(columns=cols)


class PriceCoverageError(ValueError):
    """An index member that was listed has no price on a session of a backtest range."""


def member_price_gaps(conn: psycopg.Connection, membership, start: date, end: date,
                      sessions: list | None = None) -> tuple[list, list]:
    """(missing, not_yet_listed): (session, security_id) pairs where a member has no price.
    A member whose first trading session is after the date (a demerged company that NSE
    Indices carries at a fixed price until it lists) is not tradable then, not missing."""
    sessions = sessions if sessions is not None else [d for d in repo.load_calendar(conn) if start <= d <= end]
    master = repo.load_security_master(conn)
    traded = {}
    for sid in member_spans(membership, start, end):
        _, raw, _ = _security_inputs(conn, sid, master)
        traded[sid] = set(raw["trade_date"])
    missing, pre = [], []
    for d in sessions:
        for sid in membership.members_on(d):
            days = traded.get(sid, set())
            if d in days:
                continue
            (pre if not days or min(days) > d else missing).append((d, sid))
    return missing, pre


def assert_member_price_coverage(conn: psycopg.Connection, membership, start: date, end: date) -> None:
    missing, _ = member_price_gaps(conn, membership, start, end)
    if missing:
        resolver = SymbolResolver(repo.load_security_master(conn))
        shown = "; ".join(f"{d} {resolver.symbol_on(sid, d) or sid}" for d, sid in missing[:20])
        raise PriceCoverageError(f"{len(missing)} member-sessions in {start}..{end} have no price: {shown}")


def assert_no_member_unverified_event(conn: psycopg.Connection, membership, start: date, end: date,
                                      adjust: str = "total") -> None:
    """Refuse a backtest range in which an index member's prices span a corporate action whose
    adjustment is not verified, or one that could not be applied."""
    from aura.data.event_verification import UnverifiedAdjustmentError

    if adjust == "none":
        return
    ev = member_events(conn, membership, start, end, adjust)
    bad = ev[ev["restricts"]] if not ev.empty else ev
    if not bad.empty:
        raise UnverifiedAdjustmentError(
            f"index members' {adjust}-adjusted prices in {start}..{end} span unverified corporate actions: "
            + "; ".join(f"{r.symbol} {r.action_type} {r.ex_date} ({r.status})" for r in bad.itertuples()))


@dataclass
class Eligibility:
    days: pd.DataFrame  # one row per session: membership, price coverage, problems
    events: pd.DataFrame  # classified events of member securities in the range
    windows: list  # maximal (start, end) ranges the backtest gate accepts, in order
    full_range_ok: bool
    full_range_error: str


def backtest_eligibility(
    conn: psycopg.Connection, index_name: str, start: date, end: date, expected_size: int = 50,
    exceptions_path: Path = DEFAULT_SIZE_EXCEPTIONS, adjust: str = "total",
) -> Eligibility:
    """Check every session in ``start..end`` for backtest use.

    Per session: membership is verified (expected size or an explained exception), every
    listed member has a price that day (a member not yet listed is reported, and is not
    tradable), and no member is inside a listed discontinuity. For the range: no member's prices span a listed discontinuity or
    an unverified corporate action. Returns the per-session table, the member events, and
    the maximal sub-ranges that ``check_universe`` accepts (each one re-checked by it).
    """
    from aura.data.discontinuities import PriceDiscontinuityError, read_discontinuities
    from aura.data.event_verification import UnverifiedAdjustmentError
    from aura.data.membership import assert_universe_verified, read_size_exceptions

    m = load_membership_object(conn, index_name)
    exceptions = read_size_exceptions(exceptions_path) if exceptions_path.is_file() else []
    sessions = [d for d in repo.load_calendar(conn) if start <= d <= end]
    master = repo.load_security_master(conn)
    resolver = SymbolResolver(master)
    discs = read_discontinuities()
    missing, pre = member_price_gaps(conn, m, start, end, sessions)
    missing_on: dict = {}
    pre_on: dict = {}
    for d, sid in missing:
        missing_on.setdefault(d, []).append(sid)
    for d, sid in pre:
        pre_on.setdefault(d, []).append(sid)
    rows = []
    for d in sessions:
        problems = []
        try:
            assert_universe_verified(m, d, d, expected_size, exceptions)
            membership_ok = True
        except MembershipError as exc:
            membership_ok, problems = False, [str(exc)]
        members = sorted(m.members_on(d))
        unpriced = [resolver.symbol_on(sid, d) or str(sid) for sid in missing_on.get(d, [])]
        not_listed = [resolver.symbol_on(sid, d) or str(sid) for sid in pre_on.get(d, [])]
        in_gap = [x.describe() for x in discs for sid in members
                  if x.last_before < d < x.first_after and resolver.resolve(x.symbol, x.first_after) == sid]
        if unpriced:
            problems.append("no price: " + ", ".join(unpriced))
        if in_gap:
            problems.append("inside a listed discontinuity: " + ", ".join(in_gap))
        rows.append({"trade_date": d, "members": len(members),
                     "priced": len(members) - len(unpriced) - len(not_listed),
                     "not_yet_listed": ", ".join(not_listed), "membership_verified": membership_ok,
                     "eligible": not problems, "problems": "; ".join(problems)})
    days = pd.DataFrame(rows, columns=["trade_date", "members", "priced", "not_yet_listed",
                                       "membership_verified", "eligible", "problems"])
    evidence = _Evidence(conn)
    events = member_events(conn, m, start, end, adjust, evidence)

    def gate(a: date, b: date) -> str:
        try:
            check_universe(conn, index_name, a, b, expected_size, exceptions_path, adjust)
            return ""
        except (MembershipError, PriceDiscontinuityError, UnverifiedAdjustmentError, PriceCoverageError) as exc:
            return f"{type(exc).__name__}: {exc}"

    full_error = gate(start, end) if sessions else "no sessions"
    # Candidate cut points: sessions of restricting member events. The longest window from
    # each start that the gate accepts is taken (greedy), so each window is re-checked by
    # the same code a backtest runs.
    cuts = sorted({x for x in events.loc[events["restricts"], "session"]} if not events.empty else set())
    bounds = [sessions[0]] + [c for c in cuts if sessions[0] < c <= sessions[-1]] if sessions else []
    windows = []
    i = 0
    while sessions and i < len(bounds):
        a = bounds[i]
        accepted = None
        for j in range(len(bounds), i, -1):
            b = sessions[-1] if j == len(bounds) else max(x for x in sessions if x < bounds[j])
            if b >= a and not gate(a, b):
                accepted = (a, b, j)
                break
        if accepted is None:
            i += 1
            continue
        windows.append((accepted[0], accepted[1]))
        i = accepted[2]
    return Eligibility(days, events, windows, not full_error, full_error)


def audit_corporate_actions(conn: psycopg.Connection, types=("rights", "demerger")) -> pd.DataFrame:
    """Every corporate action of the given types, one row per held event, with what the
    engine does with it and its verification status (written by `aura report events`)."""
    acts = repo.load_corporate_actions(conn)
    if acts.empty:
        return pd.DataFrame(columns=EVENT_COLUMNS)
    master = repo.load_security_master(conn)
    resolver = SymbolResolver(master)
    wanted = acts[acts["action_type"].isin(types)]
    sids = sorted({resolver.resolve(s, d) for s, d in zip(wanted["symbol"], wanted["ex_date"])} - {None})
    evidence = _Evidence(conn)
    frames = []
    for sid in sids:
        _, raw, actions = _security_inputs(conn, sid, master)
        ev = classify_events(raw, actions, evidence, sid)
        frames.append(ev[ev["action_type"].isin(types)])
    out = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame(columns=EVENT_COLUMNS)
    # Account for every held event, including those the engine never sees.
    seen = set(zip(out["symbol"], out["ex_date"], out["action_type"]))
    first_price = conn.execute("SELECT min(trade_date) FROM eod_prices_raw").fetchone()[0]
    for _, a in wanted.iterrows():
        if (a["symbol"], a["ex_date"], a["action_type"]) in seen:
            continue
        sid = resolver.resolve(a["symbol"], a["ex_date"])
        if sid is None or (first_price is not None and a["ex_date"] <= first_price):
            status, detail = "no_effect", (f"ex-date before the price history (from {first_price})"
                                           if sid is not None or a["ex_date"] <= first_price
                                           else "no listing on the ex-date")
        else:
            status, detail = "unresolved_not_applied", "not reached by the engine (outside the listing's span)"
        out.loc[len(out)] = [sid, a["symbol"], a["action_type"], a["ex_date"], None, False, "none", None, None,
                             status, detail, a.get("source"), a.get("parse_status"), a.get("purpose_raw")]
        seen.add((a["symbol"], a["ex_date"], a["action_type"]))
    return out.sort_values(["action_type", "ex_date", "symbol"]).reset_index(drop=True)


def universe(conn: psycopg.Connection, index_name: str, on: date) -> pd.DataFrame:
    """Members of ``index_name`` on ``on``, with the symbol each traded under that day and
    whether it had a price that day (``tradable``)."""
    loaded = repo.load_membership(conn, index_name)
    if loaded is None:
        raise MembershipError(f"membership for {index_name} not built yet")
    intervals, coverage_start, as_of = loaded
    members = Membership(intervals, coverage_start, as_of).members_on(on)
    resolver = SymbolResolver(repo.load_security_master(conn))
    rows = [(sid, resolver.symbol_on(sid, on)) for sid in sorted(members)]
    out = pd.DataFrame(rows, columns=["security_id", "symbol"])
    master = repo.load_security_master(conn)
    traded_today = set()
    for sid in out["security_id"]:
        listings = master[master["security_id"] == sid]
        if conn.execute("SELECT 1 FROM eod_prices_raw WHERE trade_date = %s AND symbol = ANY(%s) LIMIT 1",
                        (on, list(listings["symbol"]))).fetchone():
            traded_today.add(sid)
    # A member with no price that day is not tradable (e.g. a demerged company that NSE
    # Indices carries at a fixed price until it lists).
    out["tradable"] = out["security_id"].isin(traded_today)
    return out


def _security_inputs(conn: psycopg.Connection, sid, master: pd.DataFrame):
    """Raw prices and corporate actions of one security, across all its listings."""
    listings = master[master["security_id"] == sid]
    symbols = sorted(set(listings["symbol"]))
    raw = repo.load_prices(conn, symbols=symbols)
    # Keep rows belonging to this security's (symbol, isin) listings only.
    keys = set(zip(listings["symbol"], listings["isin"]))
    raw = raw[[k in keys for k in zip(raw["symbol"], raw["isin"])]]
    raw = (
        raw.assign(_prio=raw["series"].map(SERIES_PRIORITY).fillna(9))
        .sort_values(["trade_date", "_prio"])
        .drop_duplicates("trade_date")
        .drop(columns="_prio")
    )
    actions = repo.load_corporate_actions(conn, symbols)
    if not actions.empty:
        spans = listings.groupby("symbol").agg(first=("first_date", "min"), last=("last_date", "max"))
        keep = [
            spans.loc[s, "first"] <= ex <= spans.loc[s, "last"] + timedelta(days=30)
            for s, ex in zip(actions["symbol"], actions["ex_date"])
        ]
        actions = actions[keep]
    return symbols, raw.reset_index(drop=True), actions


class _Evidence:
    """Reference files and listing prices used to classify events (loaded once)."""

    def __init__(self, conn: psycopg.Connection, rights_path: Path | None = None,
                 demerger_path: Path | None = None):
        from aura.data.event_verification import (
            read_demerger_entitlements,
            read_rights_announcements,
        )

        self.conn = conn
        self.announcements = read_rights_announcements(rights_path)
        self.entitlements = read_demerger_entitlements(demerger_path)
        self._listing: dict[str, float | None] = {}

    def listing_open(self, symbol: str) -> float | None:
        if symbol not in self._listing:
            row = self.conn.execute(
                "SELECT open FROM eod_prices_raw WHERE symbol = %s ORDER BY trade_date, "
                "CASE series WHEN 'EQ' THEN 0 WHEN 'BE' THEN 1 ELSE 2 END LIMIT 1", (symbol,)).fetchone()
            self._listing[symbol] = None if row is None or row[0] is None else float(row[0])
        return self._listing[symbol]


EVENT_COLUMNS = ["security_id", "symbol", "action_type", "ex_date", "session", "applied", "method",
                 "price_ratio", "observed_ratio", "status", "detail", "source", "parse_status", "purpose_raw"]


def _first_on_or_after(sessions: list, d):
    later = [x for x in sessions if x >= d]
    return later[0] if later else None


def _known(v):
    return date.min if v is None or pd.isna(v) else v


def _judge_same_session_together(p: pd.DataFrame, pairs: list) -> list:
    """Several share-count actions on one session (BAJFINANCE 2025-06-16: split 2:1 and
    bonus 4:1) are confirmed by the price move of their combined ratio, as the engine
    applies them; each one alone cannot match it."""
    from dataclasses import replace

    from aura.data.adjust import _agrees_with_move

    by_session: dict = {}
    for i, (dec, _) in enumerate(pairs):
        if dec.applied and dec.action_type != "dividend" and dec.session is not None:
            by_session.setdefault(dec.session, []).append(i)
    out = list(pairs)
    idx = p.set_index("trade_date")
    for session, ids in by_session.items():
        if len(ids) < 2:
            continue
        ratio = 1.0
        for i in ids:
            ratio *= out[i][0].price_ratio
        prev = out[ids[0]][0].prev_close
        moves = [prev / float(idx.loc[session, c]) for c in ("close", "open")
                 if prev and c in idx and pd.notna(idx.loc[session, c]) and idx.loc[session, c] > 0]
        verdicts = [_agrees_with_move(ratio, m) for m in moves]
        agrees = True if True in verdicts else (False if False in verdicts else None)
        observed = next((m for m, v in zip(moves, verdicts) if v), moves[0] if moves else None)
        for i in ids:
            dec, act = out[i]
            out[i] = (replace(dec, agrees_with_prices=agrees, observed_ratio=observed), act)
    return out


def classify_events(raw: pd.DataFrame, actions: pd.DataFrame, evidence: _Evidence, sid=None) -> pd.DataFrame:
    """Every share-count action, and every dividend needing review, of one security: what the
    engine does with it and whether that is verified (aura.data.event_verification)."""
    from aura.data.adjust import (
        SHARE_COUNT_TYPES,
        EventDecision,
        dedupe_across_sources,
        share_count_decisions,
    )
    from aura.data.event_verification import classify

    if actions.empty or raw.empty:
        return pd.DataFrame(columns=EVENT_COLUMNS)
    p = raw.sort_values("trade_date").reset_index(drop=True)
    sessions = list(p["trade_date"])
    acts = dedupe_across_sources(actions, sessions=sorted(sessions))
    sc = acts[acts["action_type"].isin(SHARE_COUNT_TYPES)]
    pairs = list(zip(share_count_decisions(p, sc), (r for _, r in sc.iterrows())))
    divs = acts[(acts["action_type"] == "dividend") & (acts.get("parse_status") == "needs_review")] \
        if "parse_status" in acts else acts.iloc[0:0]
    confirmed = acts[(acts["action_type"] == "dividend") & (acts["parse_status"] != "needs_review")] \
        if "parse_status" in acts else acts.iloc[0:0]
    for _, d in divs.iterrows():
        later = p.loc[p["trade_date"] >= d["ex_date"], "trade_date"]
        session = None if later.empty else later.iloc[0]
        # A listing NSE replaced by a later one for the same session (real cases: TRENT
        # 2026-06-12 Rs 6, re-listed as Rs 4 and confirmed by the export) is not applied and
        # leaves nothing unresolved.
        newer = confirmed[[_first_on_or_after(sessions, x) == session and _known(k) >= _known(d.get("known_by"))
                           for x, k in zip(confirmed["ex_date"], confirmed.get("known_by", confirmed["ex_date"]))]]
        if session is not None and not newer.empty:
            d = d.copy()
            d["superseded"] = True
        before = p.loc[p["trade_date"] < d["ex_date"], "close"]
        pairs.append((EventDecision(d.get("symbol"), "dividend", d["ex_date"],
                                    None if later.empty or before.empty else later.iloc[0], False,
                                    "needs_review", None, "dividend", d.get("parse_status"), d.get("source"),
                                    None if before.empty else float(before.iloc[-1]), None, None, None, None,
                                    None), d))
    pairs = _judge_same_session_together(p, pairs)
    # A needs-review share-count listing that NSE replaced by a later, applied listing of
    # the same action for the same session (real case: SKIPPER rights 2024-01-12, issue
    # price 194 then 193) leaves nothing unresolved.
    for i, (dec, act) in enumerate(pairs):
        if dec.applied or dec.reason != "unconfirmed_needs_review":
            continue
        if any(o.applied and o.session == dec.session and o.action_type == dec.action_type
               and _known(oa.get("known_by")) >= _known(act.get("known_by")) for o, oa in pairs if o is not dec):
            act = act.copy()
            act["superseded"] = True
            pairs[i] = (dec, act)
    rows = []
    for dec, act in pairs:
        status, detail = classify(dec, act, evidence.announcements, evidence.entitlements, evidence.listing_open)
        rows.append([sid, dec.symbol, dec.action_type, dec.ex_date, dec.session, dec.applied, dec.method,
                     dec.price_ratio, dec.observed_ratio, status, detail, act.get("source"),
                     act.get("parse_status"), act.get("purpose_raw")])
    return pd.DataFrame(rows, columns=EVENT_COLUMNS)


def get_prices(
    conn: psycopg.Connection, symbol: str, start: date | None = None, end: date | None = None,
    adjust: str = "split", as_of: date | None = None, allow_discontinuities: bool = False,
    discontinuities_path: Path | None = None, allow_unverified: bool = False,
) -> pd.DataFrame:
    """Daily prices for the company that traded as ``symbol`` on ``as_of`` (default: its
    latest listing), following it across renames and ISIN changes.

    ``adjust``: "none" (raw), "split" (share-count events) or "total" (plus dividends).
    Adjustments are anchored at ``end``: an event after ``end`` changes nothing returned
    (point in time), so the last returned price is the raw price.

    Raises ``PriceDiscontinuityError`` when the returned range would span a discontinuity
    listed in reference/price_discontinuities.csv (a break with no valid adjustment, e.g. a
    capital reduction under an insolvency plan); request a range on one side of it. Pass
    ``allow_discontinuities=True`` only for diagnostics.

    Raises ``UnverifiedAdjustmentError`` when an adjusted range would span a corporate
    action whose adjustment is not verified, or one that could not be applied (see
    aura.data.event_verification). Pass ``allow_unverified=True`` only for diagnostics.
    """
    master = repo.load_security_master(conn)
    if master.empty:
        raise LookupError("security master is empty: run `aura build securities`")
    resolver = SymbolResolver(master)
    sid = resolver.resolve(symbol, as_of or date.max)
    if sid is None:
        raise LookupError(f"unknown symbol {symbol}")
    return _prices_for_security(conn, master, sid, symbol, start, end, adjust, allow_discontinuities,
                                discontinuities_path, allow_unverified)


def _prices_for_security(
    conn: psycopg.Connection, master: pd.DataFrame, sid, label: str, start: date | None, end: date | None,
    adjust: str, allow_discontinuities: bool, discontinuities_path: Path | None, allow_unverified: bool,
) -> pd.DataFrame:
    """get_prices for a known security id (shared by get_prices and the backtest gateway)."""
    from aura.sealed import guard_price_access

    guard_price_access(conn, start, end)
    symbol = label
    symbols, raw, actions = _security_inputs(conn, sid, master)
    if end:
        raw = raw[raw["trade_date"] <= end]
    out = adjust_prices(raw, actions, mode=adjust)
    out.insert(0, "security_id", sid)
    if start:
        out = out[out["trade_date"] >= start]
    if not out.empty:
        guard_price_access(conn, out["trade_date"].min(), out["trade_date"].max())
    if not allow_discontinuities and not out.empty:
        from aura.data.discontinuities import (
            PriceDiscontinuityError,
            crossing,
            read_discontinuities,
        )

        hit = crossing(read_discontinuities(discontinuities_path), symbols,
                       out["trade_date"].min(), out["trade_date"].max())
        if hit:
            raise PriceDiscontinuityError(
                f"{symbol}: prices from {out['trade_date'].min()} to {out['trade_date'].max()} span "
                + "; ".join(d.describe() for d in hit)
                + ", which has no valid adjustment (reference/price_discontinuities.csv). "
                  "Request a range on one side of it.")
    if not allow_unverified and adjust != "none" and not out.empty:
        from aura.data.event_verification import (
            UnverifiedAdjustmentError,
            restricts,
            spans,
        )

        first, last = out["trade_date"].min(), out["trade_date"].max()
        ev = classify_events(raw, actions, _Evidence(conn), sid)
        bad = ev[[restricts(s, adjust) and spans(first, last, x) for s, x in zip(ev["status"], ev["session"])]]
        if not bad.empty:
            raise UnverifiedAdjustmentError(
                f"{symbol}: {adjust}-adjusted prices from {first} to {last} span "
                + "; ".join(f"{r.action_type} {r.ex_date} ({r.status}: {r.detail})" for r in bad.itertuples())
                + ". Request a range on one side of it.")
    return out.reset_index(drop=True)


def run_quality(
    conn: psycopg.Connection, settings: Settings, start: date | None = None, end: date | None = None
) -> tuple[dict, Path]:
    prices = repo.load_prices(conn, start, end)
    calendar = [d for d in repo.load_calendar(conn) if (not start or d >= start) and (not end or d <= end)]
    actions = repo.load_corporate_actions(conn)
    known = explained_action_dates(actions)
    issues = validate_prices(prices, calendar, known)
    # Checks across sessions also need each symbol's last session before the range, so that a
    # move across a long suspension is not missed at the start of a range.
    with_prior = pd.concat([repo.last_rows_before(conn, start), prices], ignore_index=True) if start else prices
    issues += [i for i in check_unexplained_price_jumps(with_prior, actions, repo.first_sessions(conn))
               if _in_range(i.trade_date, start, end)]
    issues += [i for i in check_isin_changes(with_prior, actions) if _in_range(i.trade_date, start, end)]
    issues += [i for i in check_duplicate_actions(actions) if _in_range(i.trade_date, start, end)]
    issues += [i for i in check_source_conflicts(actions) if _in_range(i.trade_date, start, end)]
    issues += [i for i in share_capital_issues(_share_capital_report(conn, actions))
               if _in_range(i.trade_date, start, end)]
    review = actions[actions["parse_status"] == "needs_review"] if not actions.empty else actions
    if not review.empty:
        review = review[[(not start or d >= start) and (not end or d <= end) for d in review["ex_date"]]]
    issues += [
        Issue("corporate_action_needs_review", "warning", r.ex_date, r.symbol, f"{r.action_type}: {r.purpose_raw}")
        for r in review.itertuples()
    ]
    issues += calendar_issues(conn, start, end)
    issues = annotate_discontinuities(issues)
    summary = summarise(issues)
    context = {
        "Date range": f"{start or (calendar[0] if calendar else '-')} to {end or (calendar[-1] if calendar else '-')}",
        "Trading days": len(calendar),
        "Price rows": len(prices),
        "Symbols": prices["symbol"].nunique() if not prices.empty else 0,
        "Corporate actions": len(actions),
    }
    md, _ = write_report(issues, settings.reports_dir, context)
    repo.record_quality_run(conn, issues, start, end, summary, str(md))
    conn.commit()
    return summary, md


def annotate_discontinuities(issues: list[Issue], path: Path | None = None) -> list[Issue]:
    """Note on each issue at a listed price discontinuity (same symbol, on its first session
    after) that backtests are barred from spanning it. Severity is left unchanged: the data
    problem is still there; the note only says how it is contained."""
    from aura.data.discontinuities import read_discontinuities

    at = {(d.symbol, d.first_after): d for d in read_discontinuities(path)}
    out = []
    for i in issues:
        d = at.get((i.symbol, i.trade_date))
        if d is not None:
            i = Issue(i.check, i.severity, i.trade_date, i.symbol,
                      f"{i.detail} [listed in reference/price_discontinuities.csv as {d.kind}: "
                      "get_prices and check_universe refuse ranges that span it]")
        out.append(i)
    return out


def _in_range(d, start: date | None, end: date | None) -> bool:
    return (not start or d >= start) and (not end or d <= end)


def _share_capital_report(conn: psycopg.Connection, actions: pd.DataFrame) -> list[dict]:
    """Read-only MCAP reconciliation for the quality report (nothing is stored)."""
    from aura.data import share_capital as shc

    sc = repo.load_share_capital(conn)
    if sc.empty:
        return []
    lo, hi = sc["trade_date"].min(), sc["trade_date"].max()
    changes = shc.detect_share_changes(sc)
    symbols = sorted({c.symbol for c in changes})
    prices = repo.load_prices(conn, symbols=symbols, start=lo - timedelta(days=15), end=hi) if symbols else pd.DataFrame()
    report, _ = shc.reconcile(changes, actions, prices, coverage=(lo, hi), present_symbols=set(sc["symbol"]))
    return report


def calendar_issues(conn: psycopg.Connection, start: date | None = None, end: date | None = None) -> list[Issue]:
    """Issues about missing sessions and data published later than assumed."""
    files = repo.load_source_files(conn)
    if start:
        files = files[files["trade_date"] >= start]
    if end:
        files = files[files["trade_date"] <= end]
    out: list[Issue] = []
    for r in files.itertuples():
        if r.day_classification == "missing_suspected":
            out.append(Issue("missing_session", "error", r.trade_date, None,
                             "no file for this date, but the next session's prev_close shows a session "
                             "happened between the neighbouring loaded sessions: this date, or a special "
                             "weekend session (retry the gap with --include-weekends)"))
        elif r.day_classification == "unverified":
            out.append(Issue("unverified_non_trading_day", "warning", r.trade_date, None,
                             "no file found and no later session yet to verify a holiday"))
        if r.status == "ok" and r.published_at is not None and r.available_at is not None \
                and pd.notna(r.published_at) and r.published_at > r.available_at:
            pub = pd.Timestamp(r.published_at).tz_convert("Asia/Kolkata")
            if pub.date() != r.trade_date:
                # Last-Modified records the last write: a later date means the archive file was
                # re-uploaded and its original publication time is unknown.
                out.append(Issue("archive_reupload", "info", r.trade_date, None,
                                 f"archive file rewritten {pub:%Y-%m-%d %H:%M} IST; original publication time unknown"))
            else:
                out.append(Issue("late_publication", "warning", r.trade_date, None,
                                 f"file last modified {pub:%Y-%m-%d %H:%M} IST, after the assumed availability time"))
    # Discontinuities with no attempted date in between: an unattempted session (e.g. a
    # special weekend session) or a gap in the download range.
    not_found = set(files.loc[files["status"] == "not_found", "trade_date"])
    for c in repo.load_continuity(conn):
        if (start and c.trade_date < start) or (end and c.trade_date > end):
            continue
        if c.judgeable and not c.continuous and not any(c.prev_date < d < c.trade_date for d in not_found):
            out.append(Issue("missing_session", "error", c.trade_date, None,
                             f"only {c.match_rate:.0%} of prev_close values match closes on {c.prev_date}: "
                             "a session between them is missing (weekend session or download gap?)"))
    return out


def publication_times(conn: psycopg.Connection, settings: Settings) -> pd.DataFrame:
    """Server publication time (IST) of each loaded file, vs. the assumed availability time."""
    f = repo.load_source_files(conn)
    f = f[(f["status"] == "ok") & f["published_at"].notna()].copy()
    if f.empty:
        return f
    pub = pd.to_datetime(f["published_at"], utc=True).dt.tz_convert("Asia/Kolkata")
    f["published_ist"] = pub.dt.strftime("%Y-%m-%d %H:%M")
    f["same_day"] = pub.dt.date == f["trade_date"]
    f["minutes_after_midnight"] = pub.dt.hour * 60 + pub.dt.minute
    assumed = settings.eod_available_time.hour * 60 + settings.eod_available_time.minute
    f["after_assumption"] = (~f["same_day"]) | (f["minutes_after_midnight"] > assumed)
    return f[["trade_date", "published_ist", "same_day", "minutes_after_midnight", "after_assumption"]]
