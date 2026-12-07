"""Sealed holdout (2019-2022): access boundary, write separation, manifest, configuration
rejection, API conversion and membership logic. Synthetic data only; no prices of the
sealed period are read and no model or backtest is run."""
import json
from datetime import date
from pathlib import Path

import pandas as pd
import pytest

from aura import sealed
from aura.sealed import SealedDataError

ROOT = Path(__file__).resolve().parents[1]


# ---------------------------------------------------------------- pure logic

def test_sealed_period_and_no_approved_protocol():
    ds = sealed.SEALED_DATASETS["phase1_2019_2022"]
    assert (ds.start, ds.end) == (date(2019, 1, 1), date(2022, 12, 31))
    assert sealed.APPROVED_EVALUATION_PROTOCOLS == {}  # nothing may open the sealed data
    assert not sealed.authorised("phase1_2019_2022")


@pytest.mark.parametrize("start,end,hit", [
    (date(2023, 1, 2), date(2024, 1, 9), False), (date(2022, 12, 31), date(2023, 1, 5), True),
    (date(2018, 1, 1), date(2019, 1, 1), True), (date(2018, 1, 1), date(2018, 12, 31), False),
    (None, None, True), (date(2023, 1, 1), None, False), (None, date(2018, 12, 31), False),
])
def test_overlap(start, end, hit):
    assert bool(sealed.sealed_overlap(start, end)) is hit


def test_gateway_has_no_bypass_parameter():
    import inspect

    from aura.backtest_data import load_backtest_data
    from aura.pipeline import get_prices

    assert not [p for p in inspect.signature(load_backtest_data).parameters if "seal" in p or "allow" in p]
    assert not [p for p in inspect.signature(get_prices).parameters if "seal" in p]
    src = inspect.getsource(sealed)
    assert "os.environ.get(\"AURA_SEALED" not in src  # no environment switch opens access


@pytest.mark.parametrize("loader", ["load", "load_phase3"])
@pytest.mark.parametrize("rng", [("2019-01-01", "2019-12-31"), ("2020-03-02", "2021-03-31"),
                                 ("2022-01-03", "2023-01-09"), ("2019-01-01", "2022-12-30")])
def test_ordinary_configurations_reject_sealed_ranges(tmp_path, loader, rng):
    from aura.experiments import configuration

    base = (ROOT / "experiments" / ("phase3.toml" if loader == "load_phase3" else "phase2.toml")).read_text()
    text = base.replace('["2023-01-02", "2024-01-09"]', f'["{rng[0]}", "{rng[1]}"]', 1)
    assert text != base
    p = tmp_path / "c.toml"
    p.write_text(text)
    with pytest.raises(ValueError, match="accepted ranges"):
        getattr(configuration, loader)(p)
    assert all(not sealed.sealed_overlap(a, b) for a, b in configuration.ACCEPTED_RANGES)


def test_reference_path_override(tmp_path, monkeypatch):
    from aura.config import reference_path

    default = ROOT / "reference" / "price_discontinuities.csv"
    monkeypatch.delenv("AURA_REFERENCE_DIR", raising=False)
    assert reference_path("price_discontinuities.csv", default) == default
    monkeypatch.setenv("AURA_REFERENCE_DIR", str(tmp_path))
    assert reference_path("price_discontinuities.csv", default) == tmp_path / "price_discontinuities.csv"
    assert sealed.reference_is_sealed() is None
    (tmp_path / sealed.REFERENCE_MARKER).write_text("phase1_2019_2022\n")
    assert sealed.reference_is_sealed() == "phase1_2019_2022"


def test_manifest_round_trip_and_tamper_detection(tmp_path):
    root = tmp_path / "sealed"
    (root / "raw").mkdir(parents=True)
    (root / "raw" / "a.csv").write_text("x\n1\n")
    (root / "b.json").write_text("{}")
    path, digest = sealed.write_manifest(root, "phase1_2019_2022", git_commit="abc", schema_version=6,
                                         ingestion_version="t", audit_status="CONDITIONAL",
                                         source_inventory=[{"source": "synthetic"}])
    m = json.loads(path.read_text())
    for k in ("dataset_id", "coverage", "source_inventory", "files", "manifest_schema_version",
              "ingestion_version", "audit_status", "sealed_at_utc", "git_commit"):
        assert k in m
    assert m["coverage"] == {"start": "2019-01-01", "end": "2022-12-31"}
    assert {f["path"] for f in m["files"]} == {"raw/a.csv", "b.json"}
    assert len(digest) == 64 and sealed.verify_manifest(root) == []
    (root / "raw" / "a.csv").write_text("x\n2\n")
    (root / "new.txt").write_text("late")
    probs = sealed.verify_manifest(root)
    assert "checksum mismatch: raw/a.csv" in probs and "not in manifest: new.txt" in probs
    path.write_text(path.read_text().replace('"abc"', '"abd"'))
    assert "manifest.json does not match manifest.json.sha256" in sealed.verify_manifest(root)


def test_api_rows_convert_to_the_export_layout(tmp_path):
    from aura.data import nse_ca_api, nse_export

    rows = [  # synthetic API rows (layout of the NSE endpoint; values invented)
        {"symbol": "ABC", "comp": "ABC Limited", "series": "EQ", "subject": " Bonus 1:3", "faceVal": "2",
         "exDate": "06-Mar-2019", "recDate": "07-Mar-2019", "bcStartDate": "-", "bcEndDate": "-",
         "ndStartDate": "-", "ndEndDate": "-", "isin": "INE000A01011", "caBroadcastDate": None, "ind": "-"},
        {"symbol": "DEF", "comp": "DEF Ltd", "series": "EQ",
         "subject": " Face Value Split (Sub-Division) - From Rs 10/- Per Share To Rs 2/- Per Share",
         "faceVal": "10", "exDate": "10-Jul-2020", "recDate": "-", "bcStartDate": "-", "bcEndDate": "-",
         "ndStartDate": "-", "ndEndDate": "-", "isin": "INE000B01011", "caBroadcastDate": None, "ind": "-"},
        {"symbol": "697GS2026", "comp": "GOI", "series": "GS", "subject": " Interest Payment", "faceVal": "100",
         "exDate": "01-Mar-2019", "recDate": "05-Mar-2019", "bcStartDate": "-", "bcEndDate": "-",
         "ndStartDate": "-", "ndEndDate": "-", "isin": "IN0020160035", "caBroadcastDate": None, "ind": "-"},
    ]
    p = tmp_path / "m.json"
    p.write_text(json.dumps(rows))
    text = nse_ca_api.to_export_csv([p])
    assert text.splitlines()[0] == ",".join(f'"{h}"' for h in nse_ca_api.HEADER)
    out = tmp_path / "CF-CA-equities-api.csv"
    out.write_text(text)
    v = nse_export.validate_export(out)
    assert not v.missing_required and not v.unexpected
    parsed = nse_export.parse_export(out)
    assert parsed.non_equity_rows == 1 and not parsed.unusable
    actions = parsed.actions
    kinds = {(a.symbol, a.action_type) for a in actions}
    assert ("ABC", "bonus") in kinds and ("DEF", "split") in kinds and all(a.symbol != "697GS2026" for a in actions)
    assert nse_ca_api.month_ranges(date(2019, 1, 15), date(2019, 3, 2)) == [
        (date(2019, 1, 15), date(2019, 1, 31)), (date(2019, 2, 1), date(2019, 2, 28)),
        (date(2019, 3, 1), date(2019, 3, 2))]


def test_membership_walk_back_with_publication_dates():
    """Additions and removals with separate publication dates, a two-for-two change, an
    accelerated change, and a contradiction (change list incomplete) raising."""
    from aura.data.membership import (
        Membership,
        MembershipError,
        read_change_events,
        reconstruct,
    )

    csv = ("index_name,effective_date,symbol,change,source,publication_date\n"
           "NIFTY 50,2020-03-19,OLD1,REMOVE,s1,2020-03-16\nNIFTY 50,2020-03-19,NEW1,ADD,s1,2020-03-16\n"
           "NIFTY 50,2020-09-25,OLD2,REMOVE,s2,2020-08-20\nNIFTY 50,2020-09-25,OLD3,REMOVE,s2,2020-08-20\n"
           "NIFTY 50,2020-09-25,NEW2,ADD,s2,2020-08-20\nNIFTY 50,2020-09-25,NEW3,ADD,s2,2020-08-20\n")
    ev = read_change_events(csv)
    assert len(ev) == 6 and ev[0].effective_date == date(2020, 3, 19)
    snap = ["A", "NEW1", "NEW2", "NEW3"]
    iv, warn = reconstruct("NIFTY 50", snap, date(2022, 12, 31), ev, date(2019, 1, 1), expected_size=4)
    m = Membership(iv, date(2019, 1, 1), date(2022, 12, 31))
    assert warn == []
    assert m.members_on(date(2019, 1, 1)) == {"A", "OLD1", "OLD2", "OLD3"}
    assert m.members_on(date(2020, 3, 18)) == {"A", "OLD1", "OLD2", "OLD3"}  # publication date is not effective
    assert m.members_on(date(2020, 3, 19)) == {"A", "NEW1", "OLD2", "OLD3"}
    assert m.members_on(date(2020, 9, 25)) == set(snap)
    with pytest.raises(MembershipError):
        m.members_on(date(2018, 12, 31))
    with pytest.raises(MembershipError, match="ADD NEW1"):
        reconstruct("NIFTY 50", ["A", "NEW2", "NEW3", "X"], date(2022, 12, 31), ev, date(2019, 1, 1))


def test_sealed_change_file_is_consistent_if_present():
    """The real sealed change list (gitignored; skipped in a clean clone): every effective
    date has as many ADDs as REMOVEs and publication precedes effectiveness."""
    p = ROOT / "data" / "sealed" / "phase1_2019_2022" / "reference" / "nifty50_changes.csv"
    if not p.is_file():
        pytest.skip("sealed reference files not present")
    df = pd.read_csv(p, comment="#")
    for d, g in df.groupby("effective_date"):
        assert (g["change"] == "ADD").sum() == (g["change"] == "REMOVE").sum(), d
    assert (pd.to_datetime(df["publication_date"]) < pd.to_datetime(df["effective_date"])).all()
    assert df["effective_date"].between("2019-01-01", "2022-12-31").all()
    assert df["source"].str.match(r"ind_prs\d{8}(_\d)?\.pdf").all()


# ---------------------------------------------------------------- database

@pytest.fixture
def conn(db_url):
    from aura.db.connection import connect, init_schema

    with connect(db_url) as c:
        c.execute("DROP SCHEMA public CASCADE; CREATE SCHEMA public;")
        c.commit()
        init_schema(c)
        init_schema(c)  # as in test_pipeline_db: the second call applies the migrations
        yield c


def _price_rows(days):
    from aura.db import repository as repo

    df = pd.DataFrame({"trade_date": days, "symbol": "ABC", "series": "EQ", "isin": "INE000A01011",
                       "open": 10.0, "high": 11.0, "low": 9.0, "close": 10.0, "prev_close": 10.0,
                       "volume": 100, "turnover": 1000.0, "trades": 5, "source_format": "legacy"})
    for c in repo.PRICE_COLUMNS:
        if c not in df:
            df[c] = None
    return df


@pytest.mark.db
def test_ordinary_database_refuses_sealed_rows(conn):
    from aura import pipeline
    from aura.config import Settings
    from aura.db import repository as repo

    with pytest.raises(SealedDataError, match="sealed period"):
        repo.upsert_prices(conn, _price_rows([date(2022, 12, 30)]))
    conn.rollback()
    with pytest.raises(SealedDataError, match="ordinary database"):
        pipeline.ingest_bhavcopy_range(conn, Settings(request_delay_seconds=0), date(2022, 12, 1),
                                       date(2023, 1, 5))
    assert conn.execute("SELECT count(*) FROM source_files").fetchone()[0] == 0  # nothing recorded
    repo.upsert_prices(conn, _price_rows([date(2023, 1, 2)]))  # accepted period still loads
    with pytest.raises(SealedDataError, match="sealed period"):
        repo.record_source_file(conn, trade_date=date(2021, 5, 3), source="nse_bhavcopy", status="ok")
    conn.rollback()
    repo.upsert_prices(conn, _price_rows([date(2023, 1, 2)]))
    repo.record_source_file(conn, trade_date=date(2023, 1, 2), source="nse_bhavcopy", status="ok")
    conn.commit()
    with pytest.raises(SealedDataError, match="already holds data"):
        sealed.mark_database(conn, "phase1_2019_2022")
    assert sealed.database_dataset(conn) is None


@pytest.mark.db
def test_marked_database_refuses_all_price_access(conn, monkeypatch):
    from aura import pipeline
    from aura.backtest_data import load_backtest_data
    from aura.db import repository as repo

    sealed.mark_database(conn, "phase1_2019_2022")
    sealed.mark_database(conn, "phase1_2019_2022")  # idempotent
    assert sealed.database_dataset(conn) == "phase1_2019_2022"
    with pytest.raises(SealedDataError, match="outside the sealed period"):
        repo.upsert_prices(conn, _price_rows([date(2023, 1, 2)]))
    conn.rollback()
    with pytest.raises(SealedDataError, match="sealed database"):
        sealed.guard_ingest_range(conn, date(2022, 12, 1), date(2023, 1, 5), "bhavcopies")
    repo.upsert_prices(conn, _price_rows([date(2019, 1, 1), date(2019, 1, 2)]))
    conn.commit()
    pipeline.rebuild_securities(conn)
    for start, end in [(date(2019, 1, 1), date(2019, 1, 2)), (date(2023, 1, 2), date(2024, 1, 9))]:
        with pytest.raises(SealedDataError, match="none is approved"):
            load_backtest_data(conn, start, end)
    for adjust in ("none", "split", "total"):
        with pytest.raises(SealedDataError):
            pipeline.get_prices(conn, "ABC", adjust=adjust)
    # Integrity checks that hand out no prices still work on the sealed store.
    # Only a reviewed code entry (none exists) would open it.
    monkeypatch.setitem(sealed.APPROVED_EVALUATION_PROTOCOLS, "phase1_2019_2022", {"protocol": "test"})
    assert len(pipeline.get_prices(conn, "ABC", adjust="none")) == 2


@pytest.mark.db
def test_ordinary_database_refuses_sealed_reference_and_dates(conn, tmp_path, monkeypatch):
    from aura import pipeline
    from aura.backtest_data import load_backtest_data
    from aura.db import repository as repo

    repo.upsert_prices(conn, _price_rows([date(2023, 1, 2), date(2023, 1, 3)]))
    conn.commit()
    pipeline.rebuild_securities(conn)
    assert len(pipeline.get_prices(conn, "ABC", adjust="none")) == 2
    with pytest.raises(SealedDataError, match="overlap the sealed period"):
        pipeline.get_prices(conn, "ABC", start=date(2022, 6, 1), end=date(2023, 1, 3), adjust="none")
    with pytest.raises(SealedDataError, match="overlap the sealed period"):
        load_backtest_data(conn, date(2022, 6, 1), date(2023, 1, 3))
    (tmp_path / sealed.REFERENCE_MARKER).write_text("phase1_2019_2022")
    monkeypatch.setenv("AURA_REFERENCE_DIR", str(tmp_path))
    with pytest.raises(SealedDataError, match="AURA_REFERENCE_DIR"):
        pipeline.get_prices(conn, "ABC", adjust="none")


# ---------------------------------------------------------------- 2019-2022 data handling (synthetic)

def _legacy_on(d):
    """The synthetic legacy file of tests/synthetic.py, re-dated to ``d`` (2019-2022)."""
    from synthetic import TRADING_DAYS, legacy_csv

    t = TRADING_DAYS[0]
    return legacy_csv(t).replace(t.strftime("%d-%b-%Y").upper(), d.strftime("%d-%b-%Y").upper())


def test_legacy_2019_files_parse_with_old_date_format():
    from aura.data import bhavcopy

    d = date(2019, 1, 2)
    assert bhavcopy.legacy_url(d).endswith("/historical/EQUITIES/2019/JAN/cm02JAN2019bhav.csv.zip")
    assert bhavcopy.candidate_urls(d)[0][0] == "legacy"
    text = _legacy_on(d)
    assert "02-JAN-2019" in text
    df = bhavcopy.parse_csv(text)
    assert df["trade_date"].unique().tolist() == [d] and list(df.columns[:-1]) == bhavcopy.CANONICAL_COLUMNS
    # NSE's 2019 files used mixed-case months in some years: same date either way.
    assert bhavcopy.parse_csv(text.replace("02-JAN-2019", "02-Jan-2019"))["trade_date"].unique().tolist() == [d]
    # NSE's cm13JUL2020bhav.csv writes a two-digit year (13-Jul-20) and has no trailing comma.
    d2 = date(2020, 7, 13)
    t2 = _legacy_on(d2).replace("13-JUL-2020", "13-Jul-20").replace(",\n", "\n")
    assert bhavcopy.parse_csv(t2)["trade_date"].unique().tolist() == [d2]
    with pytest.raises(ValueError):  # a mix of formats is not guessed
        bhavcopy.parse_csv(t2.replace("13-Jul-20", "13-Jul-2020", 1))


def test_duplicates_invalid_prices_and_missing_sessions_are_detected():
    from aura.data import bhavcopy, validation

    days = [date(2020, 3, 2), date(2020, 3, 3), date(2020, 3, 4)]
    df = pd.concat([bhavcopy.parse_csv(_legacy_on(d)) for d in days], ignore_index=True)
    sym = df["symbol"].iloc[0]
    dup = pd.concat([df, df.iloc[[0]]], ignore_index=True)
    assert [i.check for i in validation.check_duplicates(dup)] == ["duplicate_row"]
    bad = df.copy()
    bad.loc[0, "high"] = bad.loc[0, "low"] - 1
    bad.loc[1, "close"] = 0
    checks = {i.check for i in validation.check_ohlc(bad)}
    assert checks == {"ohlc_inconsistent", "non_positive_price"}
    gap = df[~((df["symbol"] == sym) & (df["trade_date"] == days[1]))]
    miss = [i for i in validation.check_gaps(gap, days) if i.symbol == sym]
    assert len(miss) == 1 and "1 missing session" in miss[0].detail


def test_official_holiday_comparison(tmp_path):
    from aura.data import official_holidays as oh

    p = tmp_path / "h.json"
    p.write_text(json.dumps({"CM": [  # synthetic list in NSE's layout
        {"tradingDate": "21-Feb-2020", "weekDay": "Friday", "description": "Mahashivratri"},
        {"tradingDate": "14-Nov-2020", "weekDay": "Saturday", "description": "Diwali-Laxmi Pujan*\r"},
        {"tradingDate": "10-Mar-2020", "weekDay": "Tuesday", "description": "Holi"},
        {"tradingDate": "26-Jan-2020", "weekDay": "Sunday", "description": "Republic Day"}]}))
    h = oh.read_holiday_master(p)
    assert h.loc[h["date"] == date(2020, 11, 14), "muhurat"].item()
    assert h.loc[h["date"] == date(2020, 11, 14), "description"].item() == "Diwali-Laxmi Pujan"
    start, end = date(2020, 1, 25), date(2020, 3, 13)
    sessions = [d for d in pd.bdate_range(start, end).date if d not in (date(2020, 2, 21), date(2020, 3, 12))]
    sessions += [date(2020, 2, 1)]  # Saturday budget session
    sessions.append(date(2020, 3, 10))  # traded on a listed holiday (not Muhurat)
    c = oh.compare_calendar(sessions, h, start, end)
    kinds = dict(zip(c["date"], c["kind"]))
    assert kinds[date(2020, 2, 21)] == "official_holiday"
    assert kinds[date(2020, 1, 26)] == "weekend_holiday"
    assert kinds[date(2020, 2, 1)] == "weekend_session"
    assert kinds[date(2020, 3, 12)] == "weekday_without_session"
    assert kinds[date(2020, 3, 10)] == "holiday_but_traded"
    assert set(oh.unexplained(c)["date"]) == {date(2020, 3, 12), date(2020, 3, 10)}
    c2 = oh.compare_calendar([date(2020, 11, 13), date(2020, 11, 14)], h, date(2020, 11, 13), date(2020, 11, 14))
    assert c2["kind"].tolist() == ["weekend_session"] and oh.unexplained(c2).empty


def test_index_row_exception_drops_only_the_listed_row(tmp_path):
    from aura.data import index_levels

    head = ("Index Name,Index Date,Open Index Value,High Index Value,Low Index Value,Closing Index Value,"
            "Points Change,Change(%),Volume,Turnover (Rs. Cr.),P/E,P/B,Div Yield\n")
    body = ("Nifty 50,04-04-2019,100,101,99,100.5,0.5,0.5,1,1,1,1,1\n"   # synthetic values
            "Nifty 50 Futures TR Index,04-04-2019,-,-,-,0.0,0.0,,-,-,-,-,-\n")
    p = tmp_path / "ind_close_all_04042019.csv"
    p.write_text(head + body)
    d = date(2019, 4, 4)
    with pytest.raises(index_levels.IndexFileError, match="non-positive"):
        index_levels.read(p, expected=d)
    df = index_levels.read(p, expected=d, drop_rows={"Nifty 50 Futures TR Index": "zero close"})
    assert df["index_name"].tolist() == ["Nifty 50"]
    assert df.attrs["rejected_rows"] == ["Nifty 50 Futures TR Index: excluded (zero close)"]
    with pytest.raises(index_levels.IndexFileError, match="not in the file"):
        index_levels.read(p, expected=d, drop_rows={"Nifty Bank": "x"})
    ex = tmp_path / "ex.csv"
    ex.write_text("file_date,index_name,reason\n2019-04-04,Nifty 50 Futures TR Index,\n")
    with pytest.raises(ValueError, match="reason"):
        index_levels.read_row_exceptions(ex)
    assert index_levels.read_row_exceptions(ROOT / "reference" / "index_row_exceptions.csv") == {}
