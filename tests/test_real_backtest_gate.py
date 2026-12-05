"""Integration tests of the backtest gate against the genuine NSE database.

They run only when AURA_REAL_DATABASE_URL points at a database built from the real NSE
files ("Commands to reproduce" in docs/PHASE1_VERIFICATION.md). They only read. CI has no
such database (the data is not in the repository), so they are skipped there; their
results are recorded in docs/PHASE1_VERIFICATION.md, section 8b.

    AURA_REAL_DATABASE_URL=postgresql://.../aura_real pytest -m realdata
"""
import os
from datetime import date

import pytest

from aura import pipeline
from aura.backtest_data import load_backtest_data
from aura.data import discontinuities
from aura.data.discontinuities import PriceDiscontinuityError
from aura.data.event_verification import UnverifiedAdjustmentError
from aura.db import repository as repo
from aura.db.connection import connect

pytestmark = pytest.mark.realdata

ACCEPTED = [
    (date(2023, 1, 2), date(2024, 1, 9)),
    (date(2024, 1, 10), date(2025, 1, 3)),
    (date(2025, 1, 6), date(2025, 10, 13)),
    (date(2025, 10, 14), date(2025, 11, 14)),
    (date(2025, 11, 17), date(2025, 12, 4)),
    (date(2025, 12, 5), date(2026, 12, 3)),
]
NOT_YET_LISTED = {"JIOFIN", "ITCHOTELS", "TMCV", "KWIL"}


@pytest.fixture(scope="module")
def conn():
    url = os.environ.get("AURA_REAL_DATABASE_URL")
    if not url:
        pytest.skip("AURA_REAL_DATABASE_URL not set (genuine NSE database)")
    with connect(url) as c:
        c.read_only = True
        yield c


@pytest.mark.parametrize("adjust", ["total", "split"])
@pytest.mark.parametrize("start, end", ACCEPTED)
def test_each_accepted_range_loads_through_the_backtest_entry_point(conn, start, end, adjust):
    b = load_backtest_data(conn, start, end, adjust=adjust)  # NIFTY 50
    sessions = [d for d in repo.load_calendar(conn) if start <= d <= end]
    m = b.members
    assert sorted(set(m["trade_date"])) == sessions
    assert m.groupby("trade_date").size().isin([50, 51]).all()
    # Tradable means a price exists that day; only not-yet-listed demerged companies are not.
    priced = set(zip(b.prices["trade_date"], b.prices["security_id"]))
    assert all(((d, s) in priced) == t for d, s, t in zip(m["trade_date"], m["security_id"], m["tradable"]))
    assert set(m.loc[~m["tradable"], "symbol"]) <= NOT_YET_LISTED
    # Nothing after the range end is applied: every series ends unadjusted.
    assert (b.prices.groupby("security_id")["adj_factor"].last() == 1).all()
    assert b.prices["trade_date"].max() <= end and b.prices["trade_date"].min() >= start


@pytest.mark.parametrize("start, end, symbol, event", [
    (date(2023, 6, 1), date(2024, 6, 28), "GRASIM", "GRASIM rights 2024-01-10"),
    (date(2024, 10, 1), date(2025, 3, 31), "ITC", "ITC demerger 2025-01-06"),
    (date(2025, 9, 1), date(2025, 10, 31), "TMPV", "TATAMOTORS demerger 2025-10-14"),
])
def test_ranges_crossing_unverified_member_events_are_refused(conn, start, end, symbol, event):
    for adjust in ("total", "split"):
        with pytest.raises(UnverifiedAdjustmentError, match=event):
            load_backtest_data(conn, start, end, adjust=adjust)
        with pytest.raises(UnverifiedAdjustmentError):
            pipeline.get_prices(conn, symbol, start, end, adjust=adjust)


def test_range_crossing_a_documented_discontinuity_is_refused(conn):
    # BESTAGRO: one security, no NSE trades 2023-07-27..2024-04-09, then a 1.72x fall that no
    # NSE record explains (reference/price_discontinuities.csv).
    for adjust in ("none", "split", "total"):
        with pytest.raises(PriceDiscontinuityError, match="BESTAGRO 2023-07-26 -> 2024-04-10"):
            pipeline.get_prices(conn, "BESTAGRO", date(2023, 1, 2), date(2024, 12, 31), adjust=adjust)
    assert pipeline.get_prices(conn, "BESTAGRO", date(2024, 4, 10), date(2024, 12, 31))["trade_date"].min() \
        == date(2024, 4, 10)
    with pytest.raises(PriceDiscontinuityError, match="UEL"):
        pipeline.get_prices(conn, "UEL", adjust="none")
    # Capital-reduction relistings come back under a new ISIN, so the security master already
    # keeps them as separate securities: no single series spans the break.
    old = pipeline.get_prices(conn, "MELSTAR", as_of=date(2024, 8, 1), adjust="none")
    new = pipeline.get_prices(conn, "MELSTAR", adjust="none")
    assert old["trade_date"].max() <= date(2024, 9, 2) and new["trade_date"].min() >= date(2026, 11, 4)
    assert old["security_id"].iloc[0] != new["security_id"].iloc[0]


def test_member_discontinuity_is_refused_by_the_entry_point(conn, tmp_path, monkeypatch):
    # No NIFTY 50 member has a listed discontinuity, so one row is injected for this test only
    # (the committed rows plus RELIANCE), to show the entry point enforces the list.
    path = tmp_path / "price_discontinuities.csv"
    path.write_text(discontinuities.DEFAULT_PATH.read_text()
                    + "RELIANCE,,2024-03-01,2024-03-04,unexplained_suspension_jump,injected test row\n")
    monkeypatch.setattr(discontinuities, "DEFAULT_PATH", path)
    with pytest.raises(PriceDiscontinuityError, match="RELIANCE"):
        load_backtest_data(conn, date(2024, 1, 10), date(2024, 6, 28))


def test_not_yet_listed_constituents_are_never_tradable(conn):
    b = load_backtest_data(conn, date(2025, 12, 5), date(2026, 12, 3))
    kwil = b.members[b.members["symbol"] == "KWIL"]
    untradable = kwil.loc[~kwil["tradable"], "trade_date"]
    assert (untradable.min(), untradable.max(), len(untradable)) == (date(2025, 12, 5), date(2026, 2, 13), 49)
    assert kwil.loc[kwil["tradable"], "trade_date"].min() == date(2026, 2, 16)  # first session
    for d in untradable:
        assert kwil["security_id"].iloc[0] not in b.tradable_on(d)
    u = pipeline.universe(conn, "NIFTY 50", date(2023, 7, 20)).set_index("symbol")
    assert not u.loc["JIOFIN", "tradable"] and u["tradable"].sum() == 50


def test_adjusted_prices_never_use_actions_after_the_requested_end(conn):
    # HDFCBANK bonus 1:1 on 2025-08-26.
    before = pipeline.get_prices(conn, "HDFCBANK", date(2025, 1, 1), date(2025, 8, 25), adjust="split")
    assert (before["adj_factor"] == 1).all() and (before["adj_close"] == before["close"]).all()
    across = pipeline.get_prices(conn, "HDFCBANK", date(2025, 1, 1), date(2025, 8, 26), adjust="split")
    assert across.loc[across["trade_date"] < date(2025, 8, 26), "adj_factor"].eq(0.5).all()
    # Through the entry point: RELIANCE in the first accepted range carries its 2023 demerger
    # factor (2580 / 2841.85) and not its 2024 bonus (0.5).
    b = load_backtest_data(conn, date(2023, 1, 2), date(2024, 1, 9), adjust="split")
    rel = b.prices[b.prices["symbol"] == "RELIANCE"]
    pre = rel.loc[rel["trade_date"] < date(2023, 7, 20), "adj_factor"].unique()
    assert len(pre) == 1 and pre[0] == pytest.approx(2580 / 2841.85)
    assert (rel.loc[rel["trade_date"] >= date(2023, 7, 20), "adj_factor"] == 1).all()


@pytest.mark.parametrize("start, end", ACCEPTED[:-1])
def test_each_accepted_range_is_maximal_at_the_entry_point(conn, start, end):
    # One more session crosses the next restricted event and is refused.
    nxt = min(d for d in repo.load_calendar(conn) if d > end)
    with pytest.raises(UnverifiedAdjustmentError):
        load_backtest_data(conn, start, nxt)
