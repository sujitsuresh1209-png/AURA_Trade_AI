"""CF-CA export validation, parsing and reconciliation.

These are format and logic tests on hand-written CSV text, not evidence about the real
export. Tests built from rows of the real file (CF-CA-equities.csv, 9,283 rows) are in
test_real_export_cases.py; the real-data results are in docs/PHASE1_VERIFICATION.md."""
from datetime import date

import pandas as pd
import pytest

from aura.data import nse_export as nx
from aura.data.corporate_actions import CorporateAction, parse_nse_export

HEADER = '"SYMBOL","COMPANY NAME","SERIES","PURPOSE","FACE VALUE","EX-DATE","RECORD DATE","BC START DATE","BC END DATE","ND START DATE","ND END DATE","ACTUAL PAYMENT DATE"\n'


def row(sym, purpose, ex, rec="-", series="EQ", fv="10"):
    return f'"{sym}","{sym} Ltd","{series}","{purpose}","{fv}","{ex}","{rec}","-","-","-","-","-"\n'


def write(tmp_path, text, name="CF-CA-equities.csv"):
    p = tmp_path / name
    p.write_bytes(("﻿" + text).encode("utf-8"))
    return p


def test_valid_export_and_file_left_unchanged(tmp_path):
    p = write(tmp_path, HEADER + row("SHRIRAMFIN", "Face Value Split (Sub-Division) - From Rs 10/- Per Share To Rs 2/- Per Share", "10-Jan-2025", "10-Jan-2025")
              + row("ABCBOND", "Interest Payment", "10-Jan-2025", series="N1"))
    before = p.read_bytes()
    v = nx.validate_export(p)
    assert v.ok and v.rows == 2 and not v.missing_required and not v.unexpected
    assert v.series_counts == {"EQ": 1, "N1": 1}
    parsed = nx.parse_export(p)
    assert p.read_bytes() == before
    (a,) = parsed.actions
    assert (a.symbol, a.action_type, a.ex_date, a.price_ratio, a.source) == \
        ("SHRIRAMFIN", "split", date(2025, 1, 10), 5.0, "nse_corporate_actions_export")
    assert parsed.non_equity_rows == 1


def test_missing_required_column_fails_validation(tmp_path):
    p = write(tmp_path, '"SYMBOL","SERIES","PURPOSE","RECORD DATE"\n"X","EQ","Bonus 1:1","10-Jan-2025"\n')
    v = nx.validate_export(p)
    assert not v.ok and v.missing_required == ["EX-DATE"]
    with pytest.raises(ValueError, match="missing required"):
        nx.parse_export(p)


def test_unexpected_columns_and_bad_dates_are_reported(tmp_path):
    p = write(tmp_path, HEADER.rstrip("\n") + ',"NEW COL"\n'
              + row("X", "Bonus 1:1", "31-Feb-2025").rstrip("\n") + ',"y"\n')
    v = nx.validate_export(p)
    assert v.unexpected == ["NEW COL"]
    assert v.bad_dates == [(2, "EX-DATE", "31-Feb-2025")] and not v.ok


def test_blank_ex_date_is_never_skipped(tmp_path):
    p = write(tmp_path, HEADER + row("X", "Bonus 1:1", "-", "14-Jan-2025") + row("Y", "Bonus 1:1", "-", "-"))
    v = nx.validate_export(p)
    assert v.blank_ex_date == 1 and v.no_date_at_all == 1
    parsed = nx.parse_export(p)
    (a,) = parsed.actions
    assert a.ex_date == date(2025, 1, 14) and a.parse_status == "needs_review"
    assert len(parsed.unusable) == 1 and "no ex-date and no record date" in parsed.unusable[0][1]


def test_legacy_parser_no_longer_drops_blank_ex_dates():
    acts = parse_nse_export(HEADER + row("X", "Bonus 1:1", "-", "14-Jan-2025"))
    assert [(a.ex_date, a.parse_status) for a in acts] == [(date(2025, 1, 14), "needs_review")]
    with pytest.raises(ValueError, match="no ex-date or record date"):
        parse_nse_export(HEADER + row("X", "Bonus 1:1", "-", "-"))


def test_duplicate_rows_are_counted_and_dropped(tmp_path):
    r = row("X", "Bonus 1:1", "14-Jan-2025")
    p = write(tmp_path, HEADER + r + r)
    assert nx.validate_export(p).duplicate_rows == 1
    parsed = nx.parse_export(p)
    assert len(parsed.actions) == 1 and parsed.duplicate_rows_dropped == 1


def test_archive_copy_never_overwrites(tmp_path):
    p = write(tmp_path, HEADER + row("X", "Bonus 1:1", "14-Jan-2025"))
    dest = nx.archive_copy(p, tmp_path / "raw")
    assert dest.read_bytes() == p.read_bytes()
    assert nx.archive_copy(p, tmp_path / "raw") == dest


def held(rows):
    return pd.DataFrame(rows, columns=["symbol", "ex_date", "action_type", "price_ratio", "cash_amount",
                                       "purpose_raw", "source", "parse_status"])


def act(sym, typ, ex, ratio=None, cash=None):
    return CorporateAction(symbol=sym, series="EQ", ex_date=ex, action_type=typ, purpose_raw=f"{typ} {sym}",
                           price_ratio=ratio, cash_amount=cash, source="nse_corporate_actions_export")


def test_reconcile_statuses_and_no_duplicates():
    d = date(2025, 1, 10)
    h = held([
        ("A", d, "bonus", 2.0, None, "BONUS 1:1", "nse_bc", "parsed"),
        ("B", d, "dividend", None, 5.0, "DIV RS 5", "nse_bc", "parsed"),
        ("C", d, "split", 5.0, None, "MCAP fv 10 -> 2", "nse_mcap", "parsed"),
        ("D", date(2025, 1, 13), "bonus", 2.0, None, "BONUS 1:1", "nse_bc", "parsed"),
        ("E", d, "bonus", 3.0, None, "BONUS 2:1", "nse_bc", "parsed"),
        ("F", d, "split", 2.0, None, "FV SPLT", "nse_bc", "parsed"),  # not in the export
    ])
    export = [act("A", "bonus", d, ratio=2.0), act("B", "dividend", d, cash=5.0), act("C", "split", d, ratio=5.0),
              act("D", "bonus", d, ratio=2.0), act("E", "bonus", d, ratio=2.0), act("G", "bonus", d, ratio=2.0)]
    report, insert = nx.reconcile_export(export, h)
    status = {(r["symbol"], r["status"]) for r in report}
    assert status == {("A", "matched"), ("B", "matched"), ("C", "matched"), ("D", "ex_date_conflict"),
                      ("E", "value_conflict"), ("G", "export_only"), ("F", "held_only")}
    # Matched actions (including the MCAP-supplied split) are not inserted again;
    # conflicts are inserted only as needs_review, so they are never applied twice.
    assert [(a.symbol, a.parse_status) for a in insert] == [("D", "needs_review"), ("E", "needs_review"),
                                                            ("G", "parsed")]


def test_reconcile_withdrawn_held_action_is_not_reapplied():
    # A Bc action withdrawn by NSE is held as needs_review; the export lists it with a new date.
    h = held([("A", date(2025, 1, 10), "bonus", 2.0, None, "BONUS 1:1", "nse_bc", "needs_review")])
    report, insert = nx.reconcile_export([act("A", "bonus", date(2025, 1, 20), ratio=2.0)], h)
    assert report[0]["status"] == "export_only" and len(insert) == 1


def test_export_confirming_a_needs_review_action_is_stored_and_applied_once():
    from aura.data.adjust import dedupe_across_sources

    d = date(2026, 10, 13)
    h = held([("CCAVENUE", d, "consolidation", 0.1, None, "CNSLDATNRE1 TO RS10", "nse_bc", "needs_review")])
    report, insert = nx.reconcile_export([act("CCAVENUE", "consolidation", d, ratio=0.1)], h)
    assert report[0]["status"] == "confirms_held_needs_review" and len(insert) == 1
    both = pd.concat([h, pd.DataFrame([insert[0].to_dict()])], ignore_index=True)
    assert len(dedupe_across_sources(both)) == 1
