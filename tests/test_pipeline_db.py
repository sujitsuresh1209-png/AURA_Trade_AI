"""End-to-end Phase 1 pipeline against a real PostgreSQL, with NSE replaced by a fake server.

Run with:  AURA_TEST_DATABASE_URL=postgresql://.../aura_test pytest -m db
"""

from datetime import date

import pandas as pd
import pytest
from synthetic import (
    CORPORATE_ACTIONS_CSV,
    HOLIDAY,
    NIFTY_CHANGES_CSV,
    NIFTY_SNAPSHOT_CSV,
    TRADING_DAYS,
    url_map,
)

from aura import pipeline
from aura.config import Settings
from aura.data.http import NotFound, PoliteClient
from aura.data.membership import MembershipError
from aura.db import repository as repo
from aura.db.connection import connect, init_schema

pytestmark = pytest.mark.db


class FakeNSE(PoliteClient):
    def __init__(self):
        super().__init__(delay_seconds=0)
        self.files = url_map()
        self.requests: list[str] = []

    def get_bytes(self, url):
        self.requests.append(url)
        if url not in self.files:
            raise NotFound(url)
        return self.files[url]


@pytest.fixture
def conn(db_url):
    with connect(db_url) as c:
        c.execute("DROP SCHEMA public CASCADE; CREATE SCHEMA public;")
        c.commit()
        init_schema(c)
        init_schema(c)  # idempotent
        yield c


@pytest.fixture
def loaded(conn, tmp_path):
    settings = Settings(data_dir=tmp_path / "data", reports_dir=tmp_path / "reports", request_delay_seconds=0)
    fake = FakeNSE()
    summary = pipeline.ingest_bhavcopy_range(conn, settings, date(2024, 7, 1), date(2024, 7, 12), client=fake)
    (tmp_path / "ca.csv").write_text(CORPORATE_ACTIONS_CSV)
    r = pipeline.ingest_corporate_actions(conn, tmp_path / "ca.csv", settings)
    assert r["valid"], r["validation"].lines()
    pipeline.rebuild_securities(conn)
    (tmp_path / "snap.csv").write_text(NIFTY_SNAPSHOT_CSV)
    (tmp_path / "chg.csv").write_text(NIFTY_CHANGES_CSV)
    pipeline.load_index_inputs(conn, "NIFTY 50", tmp_path / "snap.csv", date(2024, 7, 12), tmp_path / "chg.csv")
    pipeline.rebuild_membership(conn, "NIFTY 50", coverage_start=date(2024, 7, 1))
    add_index_levels(conn, TRADING_DAYS)
    return conn, settings, fake, summary


def add_index_levels(conn, days, name="Nifty 50"):
    """Synthetic NIFTY 50 levels (test data, not NSE's)."""
    df = pd.DataFrame({"index_name": name, "trade_date": days, "open": 100.0, "high": 101.0, "low": 99.0,
                       "close": [100.0 + i for i in range(len(days))]})
    for c in repo.INDEX_LEVEL_COLUMNS:
        if c not in df:
            df[c] = None
    repo.upsert_index_levels(conn, df, "synthetic")
    conn.commit()


def test_ingest_both_formats_and_holiday(loaded):
    conn, settings, fake, summary = loaded
    assert summary.ok == TRADING_DAYS
    assert summary.not_found == [HOLIDAY]
    assert not summary.failed
    assert repo.load_calendar(conn) == TRADING_DAYS
    fmts = dict(conn.execute("SELECT trade_date, source_format FROM source_files WHERE status='ok'").fetchall())
    assert fmts[date(2024, 7, 4)] == "legacy" and fmts[date(2024, 7, 8)] == "udiff"
    # The bond series was filtered out; raw zips are cached on disk.
    assert conn.execute("SELECT count(*) FROM eod_prices_raw WHERE series='GS'").fetchone()[0] == 0
    assert len(list((settings.raw_dir / "nse" / "bhavcopy" / "2024").glob("*.zip"))) == len(TRADING_DAYS)


def test_rerun_is_resumable_and_uses_no_network(loaded):
    conn, settings, _, _ = loaded
    fake = FakeNSE()
    again = pipeline.ingest_bhavcopy_range(conn, settings, date(2024, 7, 1), date(2024, 7, 12), client=fake)
    assert fake.requests == [] and len(again.skipped) == len(TRADING_DAYS) + 1
    before = conn.execute("SELECT count(*) FROM eod_prices_raw").fetchone()[0]
    pipeline.ingest_bhavcopy_range(conn, settings, date(2024, 7, 1), date(2024, 7, 12), client=fake, refresh=True)
    assert conn.execute("SELECT count(*) FROM eod_prices_raw").fetchone()[0] == before  # no duplicates


def test_prices_follow_split_with_isin_change(loaded):
    conn = loaded[0]
    df = pipeline.get_prices(conn, "ABC", adjust="split")
    assert len(df) == len(TRADING_DAYS)
    assert df["isin"].nunique() == 2
    # Raw jumps 10x at the split; adjusted series is continuous.
    pre, post = df.iloc[2], df.iloc[3]
    assert pre["close"] / post["close"] > 9
    assert pre["close"] == 1010 and post["close"] == 102.5
    assert pre["adj_close"] == pytest.approx(101.0) and post["adj_close"] == 102.5
    assert df["adj_volume"].iloc[0] == df["volume"].iloc[0] * 10
    raw = pipeline.get_prices(conn, "ABC", adjust="none")
    assert raw["close"].tolist() == df["close"].tolist()


def test_prices_follow_rename(loaded):
    conn = loaded[0]
    df = pipeline.get_prices(conn, "NEWXYZ", adjust="none")
    assert df["symbol"].tolist()[:4] == ["XYZ"] * 4 and df["symbol"].iloc[-1] == "NEWXYZ"
    assert len(df) == len(TRADING_DAYS)


def test_total_return_mode(loaded):
    conn = loaded[0]
    df = pipeline.get_prices(conn, "RELIANCE", adjust="total")
    before = df[df["trade_date"] < date(2024, 7, 9)]
    assert (before["adj_factor"] < 1).all() and df["adj_factor"].iloc[-1] == 1


def test_point_in_time_universe(loaded):
    conn = loaded[0]
    assert set(pipeline.universe(conn, "NIFTY 50", date(2024, 7, 2))["symbol"]) == {"RELIANCE", "ABC"}
    assert set(pipeline.universe(conn, "NIFTY 50", date(2024, 7, 4))["symbol"]) == {"RELIANCE", "ABC", "XYZ"}
    assert set(pipeline.universe(conn, "NIFTY 50", date(2024, 7, 12))["symbol"]) == {"RELIANCE", "NEWXYZ", "DEF"}
    with pytest.raises(MembershipError):
        pipeline.universe(conn, "NIFTY 50", date(2024, 6, 28))


def test_quality_report(loaded):
    conn, settings, _, _ = loaded
    summary, path = pipeline.run_quality(conn, settings)
    text = path.read_text()
    assert summary["passed"], text
    # Split and bonus days are explained by corporate actions, so not flagged.
    assert "unrecorded_corporate_action" not in text
    assert "No issues found" in text
    assert conn.execute("SELECT count(*) FROM data_quality_runs").fetchone()[0] == 1


def test_quality_flags_unrecorded_action(conn, tmp_path):
    settings = Settings(data_dir=tmp_path / "data", reports_dir=tmp_path / "reports", request_delay_seconds=0)
    pipeline.ingest_bhavcopy_range(conn, settings, date(2024, 7, 1), date(2024, 7, 12), client=FakeNSE())
    summary, path = pipeline.run_quality(conn, settings)  # no corporate actions loaded
    text = path.read_text()
    assert "unrecorded_corporate_action" in text and "DEF" in text


# --- holiday vs. missing data, publication times, migrations ------------------------------

def settings_for(tmp_path, **kw):
    return Settings(data_dir=tmp_path / "data", reports_dir=tmp_path / "reports", request_delay_seconds=0, **kw)


def classifications(conn):
    return dict(conn.execute(
        "SELECT trade_date, day_classification FROM source_files WHERE source='nse_bhavcopy'").fetchall())


def test_holiday_is_verified_by_prices(loaded):
    conn = loaded[0]
    cls = classifications(conn)
    assert cls[HOLIDAY] == "holiday_verified"
    assert all(cls[d] == "trading" for d in TRADING_DAYS)


def test_sql_continuity_matches_python(loaded):
    from aura.data.continuity import compute_continuity

    conn = loaded[0]
    assert repo.compute_continuity(conn) == compute_continuity(repo.load_prices(conn))


def test_missing_file_is_not_treated_as_holiday(conn, tmp_path):
    fake = FakeNSE()
    lost = date(2024, 7, 10)
    fake.files = {u: b for u, b in fake.files.items() if "20240710" not in u}
    s = settings_for(tmp_path)
    summary = pipeline.ingest_bhavcopy_range(conn, s, date(2024, 7, 1), date(2024, 7, 12), client=fake)
    assert lost in summary.not_found
    cls = classifications(conn)
    assert cls[lost] == "missing_suspected" and cls[HOLIDAY] == "holiday_verified"
    result, path = pipeline.run_quality(conn, s)
    assert not result["passed"]
    assert "missing_session" in path.read_text() and "2024-07-10" in path.read_text()


def test_session_never_attempted_is_detected(conn, tmp_path):
    # E.g. a special weekend session we never tried to download: simulated by a range gap.
    s = settings_for(tmp_path)
    pipeline.ingest_bhavcopy_range(conn, s, date(2024, 7, 1), date(2024, 7, 9), client=FakeNSE())
    pipeline.ingest_bhavcopy_range(conn, s, date(2024, 7, 11), date(2024, 7, 12), client=FakeNSE())
    result, path = pipeline.run_quality(conn, s)
    text = path.read_text()
    assert not result["passed"] and "missing_session" in text and "2024-07-11" in text


def test_trailing_no_file_day_is_unverified(conn, tmp_path):
    s = settings_for(tmp_path)
    pipeline.ingest_bhavcopy_range(conn, s, date(2024, 7, 1), date(2024, 7, 5), client=FakeNSE())
    assert classifications(conn)[HOLIDAY] == "unverified"
    # The synthetic prices include ABC's 10:1 split; without its action the run fails on it.
    result, _ = pipeline.run_quality(conn, s)
    assert not result["passed"]
    (tmp_path / "ca.csv").write_text(CORPORATE_ACTIONS_CSV)
    pipeline.ingest_corporate_actions(conn, tmp_path / "ca.csv", s)
    result, path = pipeline.run_quality(conn, s)
    assert result["passed"] and "unverified_non_trading_day" in path.read_text()
    # Once the next session arrives, the same date becomes a verified holiday.
    pipeline.ingest_bhavcopy_range(conn, s, date(2024, 7, 8), date(2024, 7, 8), client=FakeNSE())
    assert classifications(conn)[HOLIDAY] == "holiday_verified"


class TimestampedNSE(FakeNSE):
    """Serves files with a Last-Modified header of 18:35 IST on the trade date."""

    def get_bytes(self, url):
        import re
        from datetime import datetime

        content = super().get_bytes(url)
        if m := re.search(r"_(\d{8})_F_", url):
            d = datetime.strptime(m.group(1), "%Y%m%d").date()
        else:
            d = datetime.strptime(re.search(r"cm(\d{2}[A-Z]{3}\d{4})bhav", url).group(1), "%d%b%Y").date()
        self.last_headers = {"Last-Modified": f"{d:%a, %d %b %Y} 13:05:00 GMT"}
        return content


def test_publication_time_is_checked_against_assumption(conn, tmp_path):
    from datetime import time

    assert settings_for(tmp_path).eod_available_time == time(23, 59)  # conservative default
    s = settings_for(tmp_path, eod_available_time=time(18, 0))  # server says 18:35 IST
    pipeline.ingest_bhavcopy_range(conn, s, date(2024, 7, 1), date(2024, 7, 12), client=TimestampedNSE())
    pt = pipeline.publication_times(conn, s)
    assert len(pt) == len(TRADING_DAYS) and pt["after_assumption"].all()
    assert set(pt["published_ist"].str[-5:]) == {"18:35"}
    _, path = pipeline.run_quality(conn, s)
    assert "late_publication" in path.read_text()

    later = settings_for(tmp_path / "b", eod_available_time=time(19, 0))
    assert not pipeline.publication_times(conn, later)["after_assumption"].any()


def test_migration_upgrades_a_version_1_database(db_url):
    from importlib import resources

    from aura.db.connection import current_version

    with connect(db_url) as c:
        c.execute("DROP SCHEMA public CASCADE; CREATE SCHEMA public;")
        c.execute(resources.files("aura.db").joinpath("schema.sql").read_text())  # v1 only
        c.execute("INSERT INTO source_files (trade_date, source, status) VALUES ('2024-07-01', 'nse_bhavcopy', 'ok')")
        c.commit()
        assert current_version(c) == 1
        applied = init_schema(c)
        assert applied == ["0002_day_verification.sql", "0003_corporate_action_known_by.sql",
                           "0004_action_sources_share_capital.sql", "0005_ca_export_rows.sql",
                           "0006_index_levels.sql"]
        assert current_version(c) == 6
        assert c.execute("SELECT count(*) FROM source_files").fetchone()[0] == 1  # data kept
        assert init_schema(c) == []  # idempotent


class ReuploadedNSE(TimestampedNSE):
    """Every archive file was rewritten later (a bulk re-upload), as NSE did on 2024-10-31."""

    def get_bytes(self, url):
        content = super().get_bytes(url)
        self.last_headers = {"Last-Modified": "Thu, 31 Oct 2024 07:30:00 GMT"}
        return content


def test_archive_reupload_is_not_reported_as_late_publication(conn, tmp_path):
    from datetime import time

    s = settings_for(tmp_path, eod_available_time=time(18, 0))
    pipeline.ingest_bhavcopy_range(conn, s, date(2024, 7, 1), date(2024, 7, 12), client=ReuploadedNSE())
    issues = pipeline.calendar_issues(conn)
    kinds = {i.check for i in issues}
    assert "archive_reupload" in kinds and "late_publication" not in kinds
    assert all(i.severity == "info" for i in issues if i.check == "archive_reupload")


def test_available_at_follows_configured_time(conn, tmp_path):
    from datetime import time

    s = settings_for(tmp_path, eod_available_time=time(18, 0))
    pipeline.ingest_bhavcopy_range(conn, s, date(2024, 7, 1), date(2024, 7, 12), client=TimestampedNSE())
    pipeline.verify_calendar(conn, settings_for(tmp_path))  # default 23:59
    times = {r[0] for r in conn.execute(
        "SELECT to_char(available_at AT TIME ZONE 'Asia/Kolkata', 'HH24:MI') FROM source_files WHERE status='ok'")}
    assert times == {"23:59"}


class NoBundles:
    """Client for which NSE has no PR bundle: only cached Bc files are used."""

    def get_bytes(self, url):
        from aura.data.http import NotFound

        raise NotFound(url)


def test_bc_archive_ingest_rebuilds_and_drops_superseded_listings(conn, tmp_path):
    s = settings_for(tmp_path)
    head = "SERIES,SYMBOL,SECURITY,RECORD_DT,BC_STRT_DT,BC_END_DT,EX_DT,ND_STRT_DT,ND_END_DT,PURPOSE\n"
    old = head + "EQ,POWERMECH,Power Mech,28/09/2024, , ,27/09/2024, , ,BONUS 1:1\n"
    new = head + "EQ,POWERMECH,Power Mech,08/10/2024, , ,08/10/2024, , ,BONUS 1:1\n"

    def write(d, text):
        path = s.raw_dir / "nse" / "pr_bc" / str(d.year) / f"Bc{d:%d%m%y}.csv"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    write(date(2024, 8, 23), old)
    r1 = pipeline.ingest_corporate_actions_archive(conn, s, date(2024, 8, 23), date(2024, 8, 23), client=NoBundles())
    assert r1["actions"] == 1 and r1["inserted"] == 1
    # NSE later withdraws the listing and relists it with a new record date.
    write(date(2024, 9, 3), new)
    write(date(2024, 10, 7), new)
    r2 = pipeline.ingest_corporate_actions_archive(conn, s, date(2024, 9, 3), date(2024, 9, 3), client=NoBundles())
    assert r2["superseded"] == 1 and r2["previous_rows_replaced"] == 1
    rows = conn.execute("SELECT ex_date, parse_status, known_by FROM corporate_actions").fetchall()
    assert rows == [(date(2024, 10, 8), "parsed", date(2024, 9, 3))]


def test_supplement_file_loads_documented_actions(conn, tmp_path):
    # The committed supplement: each row cites the NSE files it was taken from.
    r = pipeline.ingest_supplement(conn)
    assert r == {"rows": 19, "actions": 19, "inserted": 19, "previous_rows_replaced": 0, "needs_review": 15}
    got = conn.execute("SELECT symbol, action_type, price_ratio, parse_status FROM corporate_actions "
                       "WHERE source = 'nse_announcement' ORDER BY symbol, action_type").fetchall()
    assert got[:2] == [("360ONE", "bonus", 2.0, "parsed"), ("360ONE", "split", 2.0, "parsed")]
    assert ("NINSYS", "bonus", 1.8, "needs_review") in got and ("HDFCNIFBAN", "split", 10.0, "needs_review") in got
    assert {g[0] for g in got} == {"360ONE", "KAMOPAINTS", "NINSYS", "ESSENTIA", "DOLPHIN", "HDFCNIFBAN",
                                   "HDFCSENSEX", "HDFCNIFIT", "HDFCPVTBAN", "AUTOIETF", "LOWVOLIETF",
                                   "NV20IETF", "PVTBANIETF", "HDFCLOWVOL", "HDFCMID150", "HDFCMOMENT",
                                   "HDFCNEXT50", "HDFCNIF100"}
    assert pipeline.ingest_supplement(conn)["previous_rows_replaced"] == 19  # rebuilt, not duplicated
    bad = tmp_path / "s.csv"
    bad.write_text("symbol,ex_date,record_date,action_type,price_ratio,purpose,ex_date_basis,evidence\n"
                   "X,2024-01-01,,bonus,2,BONUS 1:1,price_move,\n")
    with pytest.raises(ValueError, match="no evidence"):
        pipeline.ingest_supplement(conn, bad)


# --- NSE corporate-actions export: clean-database import ---------------------------------

REAL_EXPORT_ROWS = (
    '﻿"SYMBOL","COMPANY NAME","SERIES","PURPOSE","FACE VALUE","EX-DATE","RECORD DATE",'
    '"BOOK CLOSURE START DATE","BOOK CLOSURE END DATE"\n'
    # Rows copied from the real CF-CA-equities.csv (02-Jan-2023 .. 30-Nov-2026 export).
    '"833GS2026","GOVERNMENT OF INDIA","GS","Interest Payment","100","05-Jan-2023","07-Jan-2023","-","-"\n'
    '"AXITA","Axita Cotton Limited","EQ","Buy Back","1","02-Jun-2023","02-Jun-2023","-","-"\n'
    '"ABINFRA","A B Infrabuild Limited","EQ","Rights 1:5 @ Premium Rs 27.50/-","1","10-Mar-2025","10-Mar-2025","-","-"\n'
    '"MASFIN","MAS Financial Services Limited","EQ","Bonus 2:1","10","22-Feb-2024","22-Feb-2024","-","-"\n'
    '"MASFIN","MAS Financial Services Limited","EQ","Bonus 2:1","10","22-Feb-2024","22-Feb-2024","-","-"\n'
    '"PFIZER","Pfizer Limited","EQ","Dividend - Rs 35 Per Share","10","21-Aug-2024","21-Aug-2024","-","-"\n'
)


def raw_price_checksum(conn):
    return conn.execute("SELECT count(*), md5(string_agg(md5(t::text), '' ORDER BY trade_date, symbol, series)) "
                        "FROM eod_prices_raw t").fetchone()


def test_export_import_into_a_clean_database(conn, tmp_path):
    s = settings_for(tmp_path)
    path = tmp_path / "CF-CA-equities.csv"
    path.write_bytes(REAL_EXPORT_ROWS.encode("utf-8"))
    before = path.read_bytes()
    r = pipeline.ingest_corporate_actions(conn, path, s)
    assert r["valid"] and r["rows"] == 6
    assert path.read_bytes() == before  # the input is never modified
    assert r["rows_by_disposition"] == {"actions": 3, "no_price_effect": 1, "non_equity_series": 1,
                                        "exact_duplicate": 1}
    stored = conn.execute("SELECT line, disposition FROM ca_export_rows ORDER BY line").fetchall()
    assert [ln for ln, _ in stored] == [2, 3, 4, 5, 6, 7]  # every row kept, none dropped
    acts = conn.execute("SELECT symbol, action_type, cash_amount, price_ratio, parse_status FROM corporate_actions "
                        "ORDER BY symbol").fetchall()
    # No MCAP in a clean database: ABINFRA's face value on the ex-date is unknown, so the
    # rights issue has no issue price (the export's FACE VALUE column, today's 1, is not used).
    assert acts == [("ABINFRA", "rights", None, None, "needs_review"), ("MASFIN", "bonus", None, 3.0, "parsed"),
                    ("PFIZER", "dividend", 35.0, None, "parsed")]
    # Re-importing the same file replaces its rows instead of duplicating them.
    r2 = pipeline.ingest_corporate_actions(conn, path, s)
    assert conn.execute("SELECT count(*) FROM ca_export_rows").fetchone()[0] == 6
    assert conn.execute("SELECT count(*) FROM corporate_actions").fetchone()[0] == 3
    assert r2["previous_rows_replaced"] == 3


def test_export_import_leaves_raw_prices_unchanged(loaded, tmp_path):
    conn, settings, _, _ = loaded
    before = raw_price_checksum(conn)
    path = tmp_path / "CF-CA-equities.csv"
    path.write_bytes(REAL_EXPORT_ROWS.encode("utf-8"))
    pipeline.ingest_corporate_actions(conn, path, settings)
    for sym in ("RELIANCE", "ABC", "DEF"):
        pipeline.get_prices(conn, sym, adjust="total")
    assert raw_price_checksum(conn) == before


# --- Discontinuities with no valid adjustment (logic test on the synthetic DEF series) -----

def discontinuity_file(tmp_path, symbol="DEF"):
    p = tmp_path / "price_discontinuities.csv"
    p.write_text("symbol,symbol_before,last_session_before,first_session_after,kind,evidence\n"
                 f"{symbol},,2024-07-09,2024-07-10,unexplained_suspension_jump,test row\n")
    return p


def test_get_prices_refuses_a_range_across_a_listed_discontinuity(loaded, tmp_path):
    from aura.data.discontinuities import PriceDiscontinuityError

    conn = loaded[0]
    path = discontinuity_file(tmp_path)
    with pytest.raises(PriceDiscontinuityError, match="DEF 2024-07-09 -> 2024-07-10"):
        pipeline.get_prices(conn, "DEF", discontinuities_path=path)
    assert len(pipeline.get_prices(conn, "DEF", start=date(2024, 7, 10), discontinuities_path=path)) == 3
    assert len(pipeline.get_prices(conn, "DEF", end=date(2024, 7, 9), discontinuities_path=path)) == 6
    assert len(pipeline.get_prices(conn, "DEF", discontinuities_path=path, allow_discontinuities=True)) == 9
    assert len(pipeline.get_prices(conn, "RELIANCE", discontinuities_path=path)) == 9  # other stocks unaffected


def test_backtest_gate_refuses_a_member_with_a_listed_discontinuity(loaded, tmp_path):
    from aura.data.discontinuities import PriceDiscontinuityError

    conn = loaded[0]
    m = pipeline.load_membership_object(conn, "NIFTY 50")
    path = discontinuity_file(tmp_path)
    with pytest.raises(PriceDiscontinuityError, match="DEF"):
        pipeline.assert_no_member_discontinuity(conn, m, date(2024, 7, 1), date(2024, 7, 12), path)
    pipeline.assert_no_member_discontinuity(conn, m, date(2024, 7, 1), date(2024, 7, 9), path)
    # FILL00 is not an index member: its discontinuity does not block an index backtest.
    pipeline.assert_no_member_discontinuity(conn, m, date(2024, 7, 1), date(2024, 7, 12),
                                            discontinuity_file(tmp_path, "FILL00"))


# --- Unverified corporate actions and the NIFTY 50 eligibility gate (synthetic fixture) ---


def add_action(conn, symbol, ex, kind, num=None, den=None, cash=None, fv=None, status="parsed"):
    conn.execute(
        "INSERT INTO corporate_actions (symbol, series, ex_date, action_type, purpose_raw, ratio_num, ratio_den, "
        "cash_amount, face_value, parse_status, source, known_by) "
        "VALUES (%s, 'EQ', %s, %s, 'synthetic test', %s, %s, %s, %s, %s, 'nse_bc', %s)",
        (symbol, ex, kind, num, den, cash, fv, status, ex))
    conn.commit()


def test_get_prices_refuses_a_range_across_an_unverified_rights_issue(loaded):
    from aura.data.event_verification import UnverifiedAdjustmentError

    conn = loaded[0]
    # Rights 1:10 at 2900 against a 3030 close: TERP factor 1.004, too small to confirm from
    # prices, and no company announcement: unverified.
    add_action(conn, "RELIANCE", date(2024, 7, 8), "rights", 1, 10, 2900.0, 10.0)
    with pytest.raises(UnverifiedAdjustmentError, match="rights 2024-07-08"):
        pipeline.get_prices(conn, "RELIANCE")
    with pytest.raises(UnverifiedAdjustmentError):
        pipeline.get_prices(conn, "RELIANCE", adjust="total", start=date(2024, 7, 4))
    after = pipeline.get_prices(conn, "RELIANCE", start=date(2024, 7, 8))
    assert (after["adj_factor"] == 1).all()
    # Point in time: the event after `end` is not applied to the earlier range.
    before = pipeline.get_prices(conn, "RELIANCE", end=date(2024, 7, 4))
    assert len(before) == 4 and (before["adj_factor"] == 1).all()
    assert len(pipeline.get_prices(conn, "RELIANCE", adjust="none")) == 9  # raw prices are never refused
    diag = pipeline.get_prices(conn, "RELIANCE", allow_unverified=True)
    assert (diag.loc[diag["trade_date"] < date(2024, 7, 8), "adj_factor"] < 1).all()


def test_backtest_gate_refuses_a_member_with_an_unverified_event(loaded):
    from aura.data.event_verification import UnverifiedAdjustmentError

    conn = loaded[0]
    m = pipeline.load_membership_object(conn, "NIFTY 50")
    pipeline.assert_no_member_unverified_event(conn, m, date(2024, 7, 1), date(2024, 7, 12))
    add_action(conn, "RELIANCE", date(2024, 7, 8), "rights", 1, 10, 2900.0, 10.0)
    with pytest.raises(UnverifiedAdjustmentError, match="RELIANCE rights 2024-07-08"):
        pipeline.assert_no_member_unverified_event(conn, m, date(2024, 7, 1), date(2024, 7, 12))
    pipeline.assert_no_member_unverified_event(conn, m, date(2024, 7, 1), date(2024, 7, 4))
    pipeline.assert_no_member_unverified_event(conn, m, date(2024, 7, 8), date(2024, 7, 12))
    pipeline.assert_no_member_unverified_event(conn, m, date(2024, 7, 1), date(2024, 7, 12), adjust="none")


def test_backtest_gate_ignores_events_after_a_member_left(loaded):
    conn = loaded[0]
    m = pipeline.load_membership_object(conn, "NIFTY 50")
    # ABC left the index on 2024-07-10; an unresolved rights issue on 07-11 is outside the
    # part of its history a NIFTY 50 backtest can use.
    add_action(conn, "ABC", date(2024, 7, 11), "rights", fv=1.0, status="needs_review")
    pipeline.assert_no_member_unverified_event(conn, m, date(2024, 7, 1), date(2024, 7, 12))
    ev = pipeline.member_events(conn, m, date(2024, 7, 1), date(2024, 7, 12))
    assert "ABC" not in set(ev.loc[ev["action_type"] == "rights", "symbol"])


def test_price_coverage_gate_and_members_not_yet_listed(loaded):
    conn = loaded[0]
    m = pipeline.load_membership_object(conn, "NIFTY 50")
    # DEF joins on 2024-07-10 but first trades on 07-11 (like a demerged company that NSE
    # Indices carries at a fixed price until it lists): not tradable on 07-10, not missing.
    conn.execute("DELETE FROM eod_prices_raw WHERE symbol = 'DEF' AND trade_date < '2024-07-11'")
    conn.commit()
    missing, pre = pipeline.member_price_gaps(conn, m, date(2024, 7, 1), date(2024, 7, 12))
    sid = pipeline.universe(conn, "NIFTY 50", date(2024, 7, 10)).set_index("symbol").loc["DEF", "security_id"]
    assert missing == [] and pre == [(date(2024, 7, 10), sid)]
    u = pipeline.universe(conn, "NIFTY 50", date(2024, 7, 10)).set_index("symbol")
    assert not u.loc["DEF", "tradable"] and u.loc["RELIANCE", "tradable"]
    pipeline.assert_member_price_coverage(conn, m, date(2024, 7, 1), date(2024, 7, 12))
    # A listed member with no price on a session is refused.
    conn.execute("DELETE FROM eod_prices_raw WHERE symbol = 'RELIANCE' AND trade_date = '2024-07-09'")
    conn.commit()
    with pytest.raises(pipeline.PriceCoverageError, match="2024-07-09 RELIANCE"):
        pipeline.assert_member_price_coverage(conn, m, date(2024, 7, 1), date(2024, 7, 12))


def test_backtest_eligibility_checks_every_session_and_finds_accepted_ranges(loaded, tmp_path):
    conn = loaded[0]
    exc = tmp_path / "exceptions.csv"
    exc.write_text("index_name,start_date,end_date,size,source\n"
                   "NIFTY 50,2024-07-01,2024-07-03,2,synthetic test\n")
    e = pipeline.backtest_eligibility(conn, "NIFTY 50", date(2024, 7, 1), date(2024, 7, 12), 3, exc, "split")
    assert e.full_range_ok and e.windows == [(date(2024, 7, 1), date(2024, 7, 12))]
    assert len(e.days) == 9 and e.days["eligible"].all()
    add_action(conn, "RELIANCE", date(2024, 7, 8), "rights", 1, 10, 2900.0, 10.0)
    e = pipeline.backtest_eligibility(conn, "NIFTY 50", date(2024, 7, 1), date(2024, 7, 12), 3, exc, "split")
    assert not e.full_range_ok and "UnverifiedAdjustmentError" in e.full_range_error
    assert e.windows == [(date(2024, 7, 1), date(2024, 7, 4)), (date(2024, 7, 8), date(2024, 7, 12))]
    restricting = e.events[e.events["restricts"]]
    assert restricting[["symbol", "status"]].values.tolist() == [["RELIANCE", "unverified_not_checkable"]]
    with pytest.raises(Exception, match="RELIANCE rights"):
        pipeline.check_universe(conn, "NIFTY 50", date(2024, 7, 1), date(2024, 7, 12), 3, exc, "split")


# --- The backtest data gateway (synthetic fixture) ---


def _size_exceptions(tmp_path):
    exc = tmp_path / "exceptions.csv"
    exc.write_text("index_name,start_date,end_date,size,source\nNIFTY 50,2024-07-01,2024-07-03,2,synthetic test\n")
    return exc


def test_gateway_returns_gate_checked_point_in_time_data(loaded, tmp_path):
    from aura.backtest_data import load_backtest_data

    conn = loaded[0]
    exc = _size_exceptions(tmp_path)
    b = load_backtest_data(conn, date(2024, 7, 1), date(2024, 7, 12), adjust="total", expected_size=3,
                           exceptions_path=exc)
    assert set(b.members["trade_date"]) == set(TRADING_DAYS) and b.members["tradable"].all()
    by = {sym: g for sym, g in b.prices.groupby("symbol")}
    # ABC left the index on 07-10: its prices stop at its last membership date.
    abc = b.prices[b.prices["security_id"] == b.members.set_index("symbol").loc["ABC", "security_id"].iloc[0]]
    assert abc["trade_date"].max() == date(2024, 7, 10)
    assert (b.prices.groupby("security_id")["adj_factor"].last() == 1).all()
    assert (by["RELIANCE"].loc[by["RELIANCE"]["trade_date"] < date(2024, 7, 9), "adj_factor"] < 1).all()
    # Point in time: the RELIANCE dividend on 07-09 is after this range's end, so not applied.
    early = load_backtest_data(conn, date(2024, 7, 3), date(2024, 7, 8), adjust="total", expected_size=3,
                               exceptions_path=exc)
    rel = early.prices[early.prices["symbol"] == "RELIANCE"]
    assert (rel["adj_factor"] == 1).all() and (rel["adj_close"] == rel["close"]).all()


def test_gateway_refuses_raw_prices_and_unaccepted_ranges(loaded, tmp_path, monkeypatch):
    from aura.backtest_data import load_backtest_data
    from aura.data import discontinuities
    from aura.data.discontinuities import PriceDiscontinuityError
    from aura.data.event_verification import UnverifiedAdjustmentError

    conn = loaded[0]
    exc = _size_exceptions(tmp_path)
    with pytest.raises(ValueError, match="adjusted prices"):
        load_backtest_data(conn, date(2024, 7, 1), date(2024, 7, 12), adjust="none", expected_size=3,
                           exceptions_path=exc)
    add_action(conn, "RELIANCE", date(2024, 7, 8), "rights", 1, 10, 2900.0, 10.0)
    with pytest.raises(UnverifiedAdjustmentError, match="RELIANCE rights 2024-07-08"):
        load_backtest_data(conn, date(2024, 7, 1), date(2024, 7, 12), adjust="split", expected_size=3,
                           exceptions_path=exc)
    load_backtest_data(conn, date(2024, 7, 8), date(2024, 7, 12), adjust="split", expected_size=3,
                       exceptions_path=exc)
    # A listed discontinuity of a member (DEF, test row) is refused through the gateway too.
    monkeypatch.setattr(discontinuities, "DEFAULT_PATH", discontinuity_file(tmp_path))
    with pytest.raises(PriceDiscontinuityError, match="DEF"):
        load_backtest_data(conn, date(2024, 7, 8), date(2024, 7, 12), adjust="split", expected_size=3,
                           exceptions_path=exc)


def test_gateway_returns_index_levels_and_refuses_a_session_without_one(loaded, tmp_path):
    from aura.backtest_data import IndexLevelCoverageError, load_backtest_data

    conn = loaded[0]
    exc = _size_exceptions(tmp_path)
    b = load_backtest_data(conn, date(2024, 7, 1), date(2024, 7, 12), expected_size=3, exceptions_path=exc)
    assert list(b.index_levels["trade_date"]) == TRADING_DAYS
    assert list(b.index_levels.columns) == ["trade_date", "open", "high", "low", "close"]
    conn.execute("DELETE FROM index_levels WHERE trade_date = '2024-07-09'")
    conn.commit()
    with pytest.raises(IndexLevelCoverageError, match="2024-07-09"):
        load_backtest_data(conn, date(2024, 7, 1), date(2024, 7, 12), expected_size=3, exceptions_path=exc)
    load_backtest_data(conn, date(2024, 7, 10), date(2024, 7, 12), expected_size=3, exceptions_path=exc)


def test_gateway_never_marks_a_member_without_a_price_tradable(loaded, tmp_path):
    from aura.backtest_data import load_backtest_data

    conn = loaded[0]
    conn.execute("DELETE FROM eod_prices_raw WHERE symbol = 'DEF' AND trade_date < '2024-07-11'")
    conn.commit()
    b = load_backtest_data(conn, date(2024, 7, 1), date(2024, 7, 12), adjust="split", expected_size=3,
                           exceptions_path=_size_exceptions(tmp_path))
    m = b.members.set_index(["trade_date", "symbol"])
    assert not m.loc[(date(2024, 7, 10), "DEF"), "tradable"] and m.loc[(date(2024, 7, 11), "DEF"), "tradable"]
    sid = m.loc[(date(2024, 7, 10), "DEF"), "security_id"]
    assert sid not in b.tradable_on(date(2024, 7, 10)) and sid in b.tradable_on(date(2024, 7, 11))
    priced = set(zip(b.prices["trade_date"], b.prices["security_id"]))
    assert all((d, s) in priced for d, s, t in zip(b.members["trade_date"], b.members["security_id"],
                                                   b.members["tradable"]) if t)
