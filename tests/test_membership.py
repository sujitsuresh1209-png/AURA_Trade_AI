from datetime import date

import pytest

from aura.data.membership import (
    ChangeEvent, Membership, MembershipError, SizeException, assert_universe_verified,
    read_change_events, read_constituent_snapshot, read_size_exceptions, reconstruct, size_periods,
)
from synthetic import NIFTY_CHANGES_CSV, NIFTY_SNAPSHOT_CSV

AS_OF = date(2024, 7, 12)
COVER = date(2024, 7, 1)
RENAMES = {"XYZ": "NEWXYZ"}


def resolver(sym, on):
    return RENAMES.get(sym, sym)


def build():
    snap = read_constituent_snapshot(NIFTY_SNAPSHOT_CSV)
    events = read_change_events(NIFTY_CHANGES_CSV)
    iv, warns = reconstruct("NIFTY 50", snap, AS_OF, events, COVER, resolver=resolver)
    return Membership(iv, COVER, AS_OF), warns


def test_point_in_time_members():
    m, _ = build()
    assert m.members_on(date(2024, 7, 2)) == {"RELIANCE", "ABC"}
    assert m.members_on(date(2024, 7, 3)) == {"RELIANCE", "ABC", "NEWXYZ"}
    assert m.members_on(date(2024, 7, 9)) == {"RELIANCE", "ABC", "NEWXYZ"}
    assert m.members_on(date(2024, 7, 10)) == {"RELIANCE", "NEWXYZ", "DEF"}
    assert m.was_member("ABC", date(2024, 7, 9)) and not m.was_member("ABC", date(2024, 7, 10))


def test_refuses_dates_outside_verified_window():
    m, _ = build()
    with pytest.raises(MembershipError, match="before"):
        m.members_on(date(2024, 6, 28))
    with pytest.raises(MembershipError, match="after"):
        m.members_on(date(2024, 7, 15))  # later than the snapshot: never assume it is unchanged
    assert m.members_on(AS_OF)  # the snapshot date itself is known


def test_size_warnings():
    snap = read_constituent_snapshot(NIFTY_SNAPSHOT_CSV)
    _, warns = reconstruct("NIFTY 50", snap, AS_OF, read_change_events(NIFTY_CHANGES_CSV), COVER,
                           resolver=resolver, expected_size=3)
    assert any("2024-07-03" in w for w in warns)  # only 2 members before XYZ joined


def test_contradictions_raise():
    with pytest.raises(MembershipError, match="ADD"):
        reconstruct("NIFTY 50", ["A"], AS_OF, [ChangeEvent("NIFTY 50", date(2024, 7, 5), "B", "ADD")], COVER)
    with pytest.raises(MembershipError, match="REMOVE"):
        reconstruct("NIFTY 50", ["A"], AS_OF, [ChangeEvent("NIFTY 50", date(2024, 7, 5), "A", "REMOVE")], COVER)
    with pytest.raises(MembershipError, match="coverage_start"):
        reconstruct("NIFTY 50", ["A"], AS_OF, [ChangeEvent("NIFTY 50", date(2024, 6, 5), "A", "ADD")], COVER)


# --- backtest membership gate ---------------------------------------------------------------

def gated():
    """3-member index; a temporary 4th member 2024-07-03..2024-07-10 (like a demerger)."""
    events = [ChangeEvent("NIFTY 50", date(2024, 7, 3), "D", "ADD"),
              ChangeEvent("NIFTY 50", date(2024, 7, 10), "D", "REMOVE")]
    iv, _ = reconstruct("NIFTY 50", ["A", "B", "C"], AS_OF, events, COVER)
    return Membership(iv, COVER, AS_OF)


EXC = [SizeException("NIFTY 50", date(2024, 7, 3), date(2024, 7, 10), 4, "official release X")]


def test_size_periods_explain_announced_exceptions():
    periods = size_periods(gated(), 3, EXC)
    assert [(p.start_date, p.size, p.ok) for p in periods] == [
        (date(2024, 7, 1), 3, True), (date(2024, 7, 3), 4, True), (date(2024, 7, 10), 3, True)]
    assert periods[1].explained_by == "official release X"
    assert not size_periods(gated(), 3, [])[1].ok


def test_gate_rejects_unexplained_size_and_dates_outside_coverage():
    m = gated()
    assert_universe_verified(m, date(2024, 7, 1), date(2024, 7, 12), 3, EXC)  # passes
    assert_universe_verified(m, date(2024, 7, 10), date(2024, 7, 12), 3, [])  # range avoids the 4-member period
    with pytest.raises(MembershipError, match="unexplained"):
        assert_universe_verified(m, date(2024, 7, 1), date(2024, 7, 12), 3, [])
    with pytest.raises(MembershipError, match="before"):
        assert_universe_verified(m, date(2024, 6, 28), date(2024, 7, 12), 3, EXC)
    with pytest.raises(MembershipError, match="after"):
        assert_universe_verified(m, date(2024, 7, 1), date(2024, 7, 15), 3, EXC)
    # An exception with the wrong size, or not covering the whole period, does not explain it.
    wrong = [SizeException("NIFTY 50", date(2024, 7, 3), date(2024, 7, 9), 4, "too short")]
    with pytest.raises(MembershipError):
        assert_universe_verified(m, date(2024, 7, 1), date(2024, 7, 12), 3, wrong)


def test_repository_exception_file_parses():
    from pathlib import Path

    exc = read_size_exceptions(Path(__file__).parents[1] / "reference" / "nifty50_size_exceptions.csv")
    assert len(exc) == 4 and all(e.size == 51 and e.end_date > e.start_date and e.source for e in exc)
