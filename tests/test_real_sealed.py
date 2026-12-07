"""Integrity of the real sealed 2019-2022 store (skipped unless AURA_SEALED_DATABASE_URL is set).

Checks only structure, counts, membership and access refusal. It reads no price values,
computes no returns and runs no model or backtest.
"""
import os
from datetime import date
from pathlib import Path

import pytest

from aura import sealed

pytestmark = pytest.mark.realdata
ROOT = Path(__file__).resolve().parents[1]
SEALED_DIR = ROOT / "data" / "sealed" / "phase1_2019_2022"


@pytest.fixture(scope="module")
def conn():
    url = os.environ.get("AURA_SEALED_DATABASE_URL")
    if not url:
        pytest.skip("AURA_SEALED_DATABASE_URL not set")
    from aura.db.connection import connect

    with connect(url) as c:
        c.read_only = True
        yield c


def test_store_is_marked_and_refuses_price_access(conn):
    from aura import pipeline
    from aura.backtest_data import load_backtest_data

    assert sealed.database_dataset(conn) == "phase1_2019_2022"
    with pytest.raises(sealed.SealedDataError):
        load_backtest_data(conn, date(2019, 1, 1), date(2019, 3, 29))
    with pytest.raises(sealed.SealedDataError):
        pipeline.get_prices(conn, "INFY", adjust="none")


def test_dates_stay_inside_the_sealed_period(conn):
    lo, hi = conn.execute("SELECT min(trade_date), max(trade_date) FROM eod_prices_raw").fetchone()
    assert lo >= date(2019, 1, 1) and hi <= date(2022, 12, 31)
    lo, hi = conn.execute("SELECT min(trade_date), max(trade_date) FROM index_levels").fetchone()
    assert lo >= date(2019, 1, 1) and hi <= date(2022, 12, 31)
    dup = conn.execute("SELECT count(*) FROM (SELECT 1 FROM eod_prices_raw GROUP BY trade_date, symbol, series "
                       "HAVING count(*) > 1) x").fetchone()[0]
    assert dup == 0


def test_membership_is_fifty_on_every_session_and_every_member_has_a_row(conn):
    from aura.db import repository as repo
    from aura.pipeline import load_membership_object

    m = load_membership_object(conn, "NIFTY 50")
    cal = repo.load_calendar(conn)
    assert len(cal) == 993 and cal[0] == date(2019, 1, 1) and cal[-1] == date(2022, 12, 30)
    assert all(len(m.members_on(d)) == 50 for d in cal)
    assert len({i.key for i in m.intervals}) == 59
    levels = {r[0] for r in conn.execute("SELECT trade_date FROM index_levels WHERE index_name = 'Nifty 50'")}
    assert set(cal) <= levels


def test_manifest_checksums_if_sealed():
    if not (SEALED_DIR / sealed.MANIFEST_NAME).is_file():
        pytest.skip("sealed directory or manifest not present")
    assert sealed.verify_manifest(SEALED_DIR) == []
