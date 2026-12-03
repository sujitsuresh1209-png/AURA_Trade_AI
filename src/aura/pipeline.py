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
from aura.config import Settings
from aura.data import bhavcopy
from aura.data.adjust import adjust_prices
from aura.data.continuity import classify_days
from aura.data.corporate_actions import parse_nse_export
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
from aura.data.validation import Issue, check_unexplained_price_jumps, validate_prices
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


def ingest_corporate_actions(conn: psycopg.Connection, path: Path) -> tuple[int, int, int]:
    """Returns (parsed actions, newly inserted, needing review)."""
    actions = parse_nse_export(path)
    inserted = repo.insert_corporate_actions(conn, actions)
    conn.commit()
    review = sum(a.parse_status == "needs_review" for a in actions)
    return len(actions), inserted, review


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
    actions = nse_pr.resolve_actions(frames, stats, face_values)
    # Bc-derived rows (the only ones with known_by) are rebuilt from scratch, so a listing
    # superseded or revised since the last run cannot linger as a second action.
    removed = conn.execute("DELETE FROM corporate_actions WHERE known_by IS NOT NULL").rowcount
    inserted = repo.insert_corporate_actions(conn, actions)
    conn.commit()
    return {
        "files_in_range": fetched, "files_read": len(frames), "actions": len(actions), "inserted": inserted,
        "needs_review": sum(a.parse_status == "needs_review" for a in actions), "previous_rows_replaced": removed,
        "superseded": stats["superseded"], "withdrawn": stats["withdrawn"],
    }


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
    exceptions_path: Path = DEFAULT_SIZE_EXCEPTIONS,
) -> list:
    """Run the backtest membership gate for ``start..end``; returns the size periods checked.
    Raises MembershipError when the range is not fully verified."""
    from aura.data.membership import assert_universe_verified, read_size_exceptions, size_periods

    m = load_membership_object(conn, index_name)
    exceptions = read_size_exceptions(exceptions_path) if exceptions_path.is_file() else []
    assert_universe_verified(m, start, end, expected_size, exceptions)
    return [p for p in size_periods(m, expected_size, exceptions)
            if p.start_date <= end and (p.end_date is None or p.end_date > start)]


def universe(conn: psycopg.Connection, index_name: str, on: date) -> pd.DataFrame:
    """Members of ``index_name`` on ``on``, with the symbol each traded under that day."""
    loaded = repo.load_membership(conn, index_name)
    if loaded is None:
        raise MembershipError(f"membership for {index_name} not built yet")
    intervals, coverage_start, as_of = loaded
    members = Membership(intervals, coverage_start, as_of).members_on(on)
    resolver = SymbolResolver(repo.load_security_master(conn))
    rows = [(sid, resolver.symbol_on(sid, on)) for sid in sorted(members)]
    return pd.DataFrame(rows, columns=["security_id", "symbol"])


def get_prices(
    conn: psycopg.Connection, symbol: str, start: date | None = None, end: date | None = None,
    adjust: str = "split", as_of: date | None = None,
) -> pd.DataFrame:
    """Daily prices for the company that traded as ``symbol`` on ``as_of`` (default: its
    latest listing), following it across renames and ISIN changes.

    ``adjust``: "none" (raw), "split" (share-count events) or "total" (plus dividends).
    """
    master = repo.load_security_master(conn)
    if master.empty:
        raise LookupError("security master is empty: run `aura build securities`")
    resolver = SymbolResolver(master)
    sid = resolver.resolve(symbol, as_of or date.max)
    if sid is None:
        raise LookupError(f"unknown symbol {symbol}")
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
    out = adjust_prices(raw, actions, mode=adjust)
    out.insert(0, "security_id", sid)
    if start:
        out = out[out["trade_date"] >= start]
    if end:
        out = out[out["trade_date"] <= end]
    return out.reset_index(drop=True)


def run_quality(
    conn: psycopg.Connection, settings: Settings, start: date | None = None, end: date | None = None
) -> tuple[dict, Path]:
    prices = repo.load_prices(conn, start, end)
    calendar = [d for d in repo.load_calendar(conn) if (not start or d >= start) and (not end or d <= end)]
    actions = repo.load_corporate_actions(conn)
    known = explained_action_dates(actions)
    issues = validate_prices(prices, calendar, known)
    issues += check_unexplained_price_jumps(prices, actions, repo.first_sessions(conn))
    review = actions[actions["parse_status"] == "needs_review"] if not actions.empty else actions
    if not review.empty:
        review = review[[(not start or d >= start) and (not end or d <= end) for d in review["ex_date"]]]
    issues += [
        Issue("corporate_action_needs_review", "warning", r.ex_date, r.symbol, f"{r.action_type}: {r.purpose_raw}")
        for r in review.itertuples()
    ]
    issues += calendar_issues(conn, start, end)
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
