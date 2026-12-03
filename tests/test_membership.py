from datetime import date

import pytest

from aura.data.membership import (
    ChangeEvent, Membership, MembershipError, read_change_events, read_constituent_snapshot, reconstruct,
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
