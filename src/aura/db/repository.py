"""Read/write helpers. All functions take an open psycopg connection; callers commit."""

from __future__ import annotations

from datetime import date, datetime

import pandas as pd
import psycopg

from aura.data.bhavcopy import CANONICAL_COLUMNS
from aura.data.continuity import PRICE_TOLERANCE, Continuity
from aura.data.corporate_actions import CorporateAction
from aura.data.membership import ChangeEvent, Interval
from aura.data.validation import Issue

PRICE_COLUMNS = CANONICAL_COLUMNS + ["source_format"]
NUMERIC_PRICE_COLUMNS = ["open", "high", "low", "close", "last", "prev_close", "turnover"]


def _none(v):
    if v is None:
        return None
    try:
        if pd.isna(v):
            return None
    except (TypeError, ValueError):
        pass
    return v


# --- source files and prices -------------------------------------------------------------

def record_source_file(
    conn: psycopg.Connection,
    *,
    trade_date: date,
    source: str,
    status: str,
    source_format: str | None = None,
    url: str | None = None,
    sha256: str | None = None,
    row_count: int | None = None,
    available_at: datetime | None = None,
    published_at: datetime | None = None,
) -> None:
    from aura.sealed import guard_write

    guard_write(conn, [trade_date], f"{source} file record")
    conn.execute(
        """
        INSERT INTO source_files (trade_date, source, status, source_format, url, sha256, row_count,
                                  available_at, published_at)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (source, trade_date) DO UPDATE SET
            status = EXCLUDED.status, source_format = EXCLUDED.source_format, url = EXCLUDED.url,
            sha256 = EXCLUDED.sha256, row_count = EXCLUDED.row_count,
            available_at = EXCLUDED.available_at,
            published_at = coalesce(EXCLUDED.published_at, source_files.published_at),
            day_classification = NULL, ingested_at = now()
        """,
        (trade_date, source, status, source_format, url, sha256, row_count, available_at, published_at),
    )


def attempted_dates(conn: psycopg.Connection, source: str = "nse_bhavcopy") -> dict[date, str]:
    rows = conn.execute("SELECT trade_date, status FROM source_files WHERE source = %s", (source,)).fetchall()
    return {d: s for d, s in rows}


def upsert_prices(conn: psycopg.Connection, df: pd.DataFrame) -> int:
    """Bulk upsert canonical price rows (replaces a day's rows for the same key)."""
    if df.empty:
        return 0
    from aura.sealed import guard_write

    guard_write(conn, pd.to_datetime(df["trade_date"]).dt.date.unique(), "prices")
    with conn.cursor() as cur:
        cur.execute("CREATE TEMP TABLE IF NOT EXISTS _prices_in (LIKE eod_prices_raw) ON COMMIT DROP")
        cur.execute("TRUNCATE _prices_in")
        with cur.copy(f"COPY _prices_in ({', '.join(PRICE_COLUMNS)}) FROM STDIN") as copy:
            for row in df[PRICE_COLUMNS].itertuples(index=False):
                copy.write_row([_none(v) for v in row])
        updates = ", ".join(f"{c} = EXCLUDED.{c}" for c in PRICE_COLUMNS if c not in ("trade_date", "symbol", "series"))
        cur.execute(
            f"""
            INSERT INTO eod_prices_raw ({', '.join(PRICE_COLUMNS)})
            SELECT {', '.join(PRICE_COLUMNS)} FROM _prices_in
            ON CONFLICT (trade_date, symbol, series) DO UPDATE SET {updates}
            """
        )
        return cur.rowcount


def load_prices(
    conn: psycopg.Connection,
    start: date | None = None,
    end: date | None = None,
    symbols: list[str] | None = None,
) -> pd.DataFrame:
    where, params = [], []
    if start:
        where.append("trade_date >= %s")
        params.append(start)
    if end:
        where.append("trade_date <= %s")
        params.append(end)
    if symbols is not None:
        where.append("symbol = ANY(%s)")
        params.append(list(symbols))
    sql = f"SELECT {', '.join(PRICE_COLUMNS)} FROM eod_prices_raw"
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY trade_date, symbol, series"
    with conn.cursor() as cur:
        cur.execute(sql, params)
        rows = cur.fetchall()
    df = pd.DataFrame(rows, columns=PRICE_COLUMNS)
    for c in NUMERIC_PRICE_COLUMNS:
        df[c] = pd.to_numeric(df[c]).astype("float64")
    for c in ("volume", "trades"):
        df[c] = pd.to_numeric(df[c]).astype("Int64")
    return df


def last_rows_before(conn: psycopg.Connection, before: date) -> pd.DataFrame:
    """Each symbol's last price row before a date (one row per symbol, any series)."""
    sql = (f"SELECT DISTINCT ON (symbol) {', '.join(PRICE_COLUMNS)} FROM eod_prices_raw "
           "WHERE trade_date < %s ORDER BY symbol, trade_date DESC")
    rows = conn.execute(sql, (before,)).fetchall()
    df = pd.DataFrame(rows, columns=PRICE_COLUMNS)
    for c in NUMERIC_PRICE_COLUMNS:
        df[c] = pd.to_numeric(df[c]).astype("float64")
    for c in ("volume", "trades"):
        df[c] = pd.to_numeric(df[c]).astype("Int64")
    return df


def rebuild_calendar(conn: psycopg.Connection, exchange: str = "NSE") -> int:
    conn.execute("DELETE FROM trading_calendar WHERE exchange = %s", (exchange,))
    cur = conn.execute(
        """
        INSERT INTO trading_calendar (exchange, trade_date)
        SELECT %s, trade_date FROM source_files WHERE source = 'nse_bhavcopy' AND status = 'ok'
        """,
        (exchange,),
    )
    return cur.rowcount


def recompute_available_at(conn: psycopg.Connection, at, source: str = "nse_bhavcopy") -> None:
    """Re-derive available_at for loaded files from the configured EOD availability time."""
    conn.execute(
        """UPDATE source_files SET available_at = (trade_date + %s::time) AT TIME ZONE 'Asia/Kolkata'
           WHERE source = %s AND status = 'ok'""",
        (at, source),
    )


def load_calendar(conn: psycopg.Connection, exchange: str = "NSE") -> list[date]:
    rows = conn.execute(
        "SELECT trade_date FROM trading_calendar WHERE exchange = %s ORDER BY trade_date", (exchange,)
    ).fetchall()
    return [r[0] for r in rows]


def compute_continuity(conn: psycopg.Connection, tolerance: float = PRICE_TOLERANCE) -> list[Continuity]:
    """SQL version of ``aura.data.continuity.compute_continuity`` over the trading calendar."""
    rows = conn.execute(
        """
        WITH days AS (
            SELECT trade_date, lag(trade_date) OVER (ORDER BY trade_date) AS prev_date
            FROM trading_calendar WHERE exchange = 'NSE'
        )
        SELECT d.prev_date, d.trade_date, count(*) AS compared,
               count(*) FILTER (WHERE abs(c.prev_close / p.close - 1) <= %s) AS matched
        FROM days d
        JOIN eod_prices_raw c ON c.trade_date = d.trade_date AND c.series = 'EQ'
        JOIN eod_prices_raw p ON p.trade_date = d.prev_date AND p.symbol = c.symbol AND p.series = 'EQ'
        WHERE d.prev_date IS NOT NULL AND p.close > 0 AND c.prev_close IS NOT NULL
        GROUP BY d.prev_date, d.trade_date
        ORDER BY d.trade_date
        """,
        (tolerance,),
    ).fetchall()
    return [Continuity(r[0], r[1], int(r[2]), int(r[3])) for r in rows]


def replace_continuity(conn: psycopg.Connection, items: list[Continuity]) -> None:
    conn.execute("DELETE FROM session_continuity")
    with conn.cursor() as cur:
        cur.executemany(
            """INSERT INTO session_continuity (trade_date, prev_date, compared, matched, match_rate)
               VALUES (%s, %s, %s, %s, %s)""",
            [(c.trade_date, c.prev_date, c.compared, c.matched, c.match_rate) for c in items],
        )


def load_continuity(conn: psycopg.Connection) -> list[Continuity]:
    rows = conn.execute(
        "SELECT prev_date, trade_date, compared, matched FROM session_continuity ORDER BY trade_date"
    ).fetchall()
    return [Continuity(*r) for r in rows]


def set_day_classifications(conn: psycopg.Connection, classes: dict[date, str], source: str = "nse_bhavcopy") -> None:
    with conn.cursor() as cur:
        cur.executemany(
            "UPDATE source_files SET day_classification = %s WHERE source = %s AND trade_date = %s",
            [(c, source, d) for d, c in classes.items()],
        )


def load_source_files(conn: psycopg.Connection, source: str = "nse_bhavcopy") -> pd.DataFrame:
    cols = ["trade_date", "status", "day_classification", "available_at", "published_at"]
    rows = conn.execute(
        f"SELECT {', '.join(cols)} FROM source_files WHERE source = %s ORDER BY trade_date", (source,)
    ).fetchall()
    return pd.DataFrame(rows, columns=cols)


# --- security master ---------------------------------------------------------------------

def replace_security_listings(conn: psycopg.Connection, master: pd.DataFrame) -> int:
    conn.execute("DELETE FROM security_listings")
    with conn.cursor() as cur:
        with cur.copy("COPY security_listings (security_id, symbol, isin, first_date, last_date) FROM STDIN") as copy:
            for r in master.itertuples(index=False):
                copy.write_row([int(r.security_id), r.symbol, r.isin, r.first_date, r.last_date])
    return len(master)


def load_security_master(conn: psycopg.Connection) -> pd.DataFrame:
    rows = conn.execute(
        "SELECT security_id, symbol, isin, first_date, last_date FROM security_listings ORDER BY security_id, first_date"
    ).fetchall()
    return pd.DataFrame(rows, columns=["security_id", "symbol", "isin", "first_date", "last_date"])


def price_listing_spans(conn: psycopg.Connection) -> pd.DataFrame:
    """(symbol, isin, first_date, last_date) computed in SQL, so we never load all prices."""
    rows = conn.execute(
        """
        SELECT symbol, isin, min(trade_date), max(trade_date)
        FROM eod_prices_raw WHERE isin IS NOT NULL AND isin <> ''
        GROUP BY symbol, isin
        """
    ).fetchall()
    return pd.DataFrame(rows, columns=["symbol", "isin", "first_date", "last_date"])


# --- corporate actions -------------------------------------------------------------------

def insert_corporate_actions(conn: psycopg.Connection, actions: list[CorporateAction]) -> int:
    cols = list(CorporateAction.__dataclass_fields__)
    inserted = 0
    with conn.cursor() as cur:
        for a in actions:
            d = a.to_dict()
            cur.execute(
                f"""
                INSERT INTO corporate_actions ({', '.join(cols)})
                VALUES ({', '.join(['%s'] * len(cols))})
                ON CONFLICT (symbol, series, ex_date, action_type, purpose_raw) DO UPDATE SET
                    known_by = LEAST(corporate_actions.known_by, EXCLUDED.known_by)
                RETURNING (xmax = 0) AS inserted
                """,
                [d[c] for c in cols],
            )
            inserted += bool(cur.fetchone()[0])
    return inserted


def upsert_share_capital(conn: psycopg.Connection, df: pd.DataFrame) -> int:
    """Store face value and issue size per (trade_date, symbol, series) from MCAP files."""
    if df.empty:
        return 0
    rows = [(r.trade_date, r.symbol, r.series, _none(r.face_value), _none(r.issue_size))
            for r in df.itertuples(index=False)]
    with conn.cursor() as cur:
        cur.executemany(
            """INSERT INTO share_capital (trade_date, symbol, series, face_value, issue_size)
               VALUES (%s, %s, %s, %s, %s)
               ON CONFLICT (trade_date, symbol, series) DO UPDATE SET
                   face_value = EXCLUDED.face_value, issue_size = EXCLUDED.issue_size""",
            rows,
        )
    return len(rows)


def load_share_capital(conn: psycopg.Connection, series: tuple[str, ...] = ("EQ", "BE", "BZ")) -> pd.DataFrame:
    rows = conn.execute(
        "SELECT trade_date, symbol, series, face_value, issue_size FROM share_capital WHERE series = ANY(%s)",
        (list(series),),
    ).fetchall()
    return pd.DataFrame(rows, columns=["trade_date", "symbol", "series", "face_value", "issue_size"])


def first_sessions(conn: psycopg.Connection) -> dict[str, object]:
    """First trade date of every symbol in the loaded prices."""
    return dict(conn.execute("SELECT symbol, min(trade_date) FROM eod_prices_raw GROUP BY symbol").fetchall())


def load_corporate_actions(conn: psycopg.Connection, symbols: list[str] | None = None) -> pd.DataFrame:
    cols = ["symbol", "series", "ex_date", "record_date", "action_type", "purpose_raw", "price_ratio",
            "ratio_num", "ratio_den", "cash_amount", "face_value", "parse_status", "known_by", "source"]
    sql = f"SELECT {', '.join(cols)} FROM corporate_actions"
    params: list = []
    if symbols is not None:
        sql += " WHERE symbol = ANY(%s)"
        params.append(list(symbols))
    rows = conn.execute(sql + " ORDER BY ex_date, symbol", params).fetchall()
    return pd.DataFrame(rows, columns=cols)


# --- index membership --------------------------------------------------------------------

def insert_change_events(conn: psycopg.Connection, events: list[ChangeEvent]) -> int:
    n = 0
    with conn.cursor() as cur:
        for e in events:
            cur.execute(
                """
                INSERT INTO index_change_events (index_name, effective_date, symbol, change, source)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (index_name, effective_date, symbol, change) DO UPDATE SET source = EXCLUDED.source
                """,
                (e.index_name, e.effective_date, e.symbol, e.change, e.source),
            )
            n += cur.rowcount
    return n


def load_change_events(conn: psycopg.Connection, index_name: str) -> list[ChangeEvent]:
    rows = conn.execute(
        "SELECT index_name, effective_date, symbol, change, source FROM index_change_events WHERE index_name = %s",
        (index_name,),
    ).fetchall()
    return [ChangeEvent(*r) for r in rows]


def replace_snapshot(conn: psycopg.Connection, index_name: str, as_of: date, symbols: list[str]) -> None:
    conn.execute("DELETE FROM index_snapshots WHERE index_name = %s AND as_of = %s", (index_name, as_of))
    with conn.cursor() as cur:
        cur.executemany(
            "INSERT INTO index_snapshots (index_name, as_of, symbol) VALUES (%s, %s, %s)",
            [(index_name, as_of, s) for s in symbols],
        )


def latest_snapshot(conn: psycopg.Connection, index_name: str) -> tuple[date, list[str]] | None:
    row = conn.execute("SELECT max(as_of) FROM index_snapshots WHERE index_name = %s", (index_name,)).fetchone()
    if not row or row[0] is None:
        return None
    syms = conn.execute(
        "SELECT symbol FROM index_snapshots WHERE index_name = %s AND as_of = %s ORDER BY symbol",
        (index_name, row[0]),
    ).fetchall()
    return row[0], [s[0] for s in syms]


def replace_membership(
    conn: psycopg.Connection, index_name: str, intervals: list[Interval], coverage_start: date, as_of: date
) -> None:
    conn.execute("DELETE FROM index_membership WHERE index_name = %s", (index_name,))
    with conn.cursor() as cur:
        cur.executemany(
            """INSERT INTO index_membership (index_name, security_id, symbol, start_date, end_date)
               VALUES (%s, %s, %s, %s, %s)""",
            [(index_name, int(i.key), i.symbol, i.start_date, i.end_date) for i in intervals],
        )
    conn.execute(
        """
        INSERT INTO index_coverage (index_name, coverage_start, as_of) VALUES (%s, %s, %s)
        ON CONFLICT (index_name) DO UPDATE SET coverage_start = EXCLUDED.coverage_start,
            as_of = EXCLUDED.as_of, rebuilt_at = now()
        """,
        (index_name, coverage_start, as_of),
    )


def load_membership(conn: psycopg.Connection, index_name: str) -> tuple[list[Interval], date, date] | None:
    cov = conn.execute(
        "SELECT coverage_start, as_of FROM index_coverage WHERE index_name = %s", (index_name,)
    ).fetchone()
    if cov is None:
        return None
    rows = conn.execute(
        "SELECT security_id, symbol, start_date, end_date FROM index_membership WHERE index_name = %s",
        (index_name,),
    ).fetchall()
    return [Interval(index_name, r[0], r[1], r[2], r[3]) for r in rows], cov[0], cov[1]


# --- data quality ------------------------------------------------------------------------

def record_quality_run(
    conn: psycopg.Connection, issues: list[Issue], start: date | None, end: date | None,
    summary: dict, report_path: str | None,
) -> int:
    run_id = conn.execute(
        """INSERT INTO data_quality_runs (start_date, end_date, errors, warnings, infos, passed, report_path)
           VALUES (%s, %s, %s, %s, %s, %s, %s) RETURNING run_id""",
        (start, end, summary["by_severity"]["error"], summary["by_severity"]["warning"],
         summary["by_severity"]["info"], summary["passed"], report_path),
    ).fetchone()[0]
    with conn.cursor() as cur:
        with cur.copy("COPY data_quality_issues (run_id, check_name, severity, trade_date, symbol, detail) FROM STDIN") as copy:
            for i in issues:
                copy.write_row([run_id, i.check, i.severity, _none(i.trade_date), i.symbol, i.detail])
    return run_id


INDEX_LEVEL_COLUMNS = ["index_name", "trade_date", "open", "high", "low", "close", "points_change", "pct_change",
                       "volume", "turnover_cr", "pe", "pb", "div_yield"]


def upsert_index_levels(conn: psycopg.Connection, df: pd.DataFrame, file_sha256: str) -> int:
    from aura.sealed import guard_write

    guard_write(conn, pd.to_datetime(df["trade_date"]).dt.date.unique(), "index levels")
    vals = df[INDEX_LEVEL_COLUMNS].astype(object)
    rows = [tuple(_none(v) for v in r) + (file_sha256,) for r in vals.itertuples(index=False)]
    cols = ", ".join(INDEX_LEVEL_COLUMNS)
    updates = ", ".join(f"{c} = EXCLUDED.{c}" for c in INDEX_LEVEL_COLUMNS[2:])
    with conn.cursor() as cur:
        cur.executemany(
            f"INSERT INTO index_levels ({cols}, file_sha256) VALUES ({', '.join(['%s'] * (len(INDEX_LEVEL_COLUMNS) + 1))}) "
            f"ON CONFLICT (index_name, trade_date) DO UPDATE SET {updates}, file_sha256 = EXCLUDED.file_sha256, "
            "loaded_at = now()", rows)
    return len(rows)


def load_index_levels(conn: psycopg.Connection, file_name: str, start: date, end: date) -> pd.DataFrame:
    """Daily values of one index (named as in NSE's file) for start..end."""
    cur = conn.execute(
        f"SELECT {', '.join(INDEX_LEVEL_COLUMNS)} FROM index_levels WHERE index_name = %s "
        "AND trade_date BETWEEN %s AND %s ORDER BY trade_date", (file_name, start, end))
    return pd.DataFrame(cur.fetchall(), columns=INDEX_LEVEL_COLUMNS)
