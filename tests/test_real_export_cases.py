"""Regression tests for real cases found while reconciling NSE's corporate-actions export
(CF-CA-equities.csv, 9,283 rows, ex-dates 02-Jan-2023 .. 30-Nov-2026) with the Bc files,
MCAP share capital and NSE announcements.

Every row, purpose string, price and MCAP value below is copied from the genuine NSE file
named next to it. The tests pin the behaviour; the real-data evidence (counts, outcomes) is
recorded in docs/PHASE1_VERIFICATION.md.
"""
from datetime import date

import pandas as pd
import pytest

from aura.data import nse_export as nx
from aura.data.adjust import (
    _export_dividends_first,
    adjust_prices,
    dedupe_across_sources,
)
from aura.data.corporate_actions import expand_nse_abbreviations, parse_purpose
from aura.data.face_value import FaceValueAt, FaceValueHistory, fv_change_from_purpose
from aura.data.nse_pr import read_bc, resolve_actions

# The real export's header (9 columns, UTF-8 with BOM).
HEADER = ('"SYMBOL","COMPANY NAME","SERIES","PURPOSE","FACE VALUE","EX-DATE","RECORD DATE",'
          '"BOOK CLOSURE START DATE","BOOK CLOSURE END DATE"\n')
BC_HEADER = "SERIES,SYMBOL,SECURITY,RECORD_DT,BC_STRT_DT,BC_END_DT,EX_DT,ND_STRT_DT,ND_END_DT,PURPOSE\n"
EXPORT = "nse_corporate_actions_export"


def export_file(tmp_path, *lines):
    p = tmp_path / "CF-CA-equities.csv"
    p.write_bytes(("﻿" + HEADER + "".join(line + "\n" for line in lines)).encode("utf-8"))
    return p


def mcap(rows):
    return pd.DataFrame(rows, columns=["trade_date", "symbol", "face_value"])


def changes(rows):
    return pd.DataFrame(rows, columns=["symbol", "ex_date", "from_fv", "to_fv", "source"])


NO_CHANGES = changes([])


# --- Face value on the ex-date (rights issue price = face value + premium) -------------

def test_face_value_from_last_mcap_session_before_the_date():
    # Real MCAP: SHRIRAMFIN face value 10 on 2025-01-09, 2 from the split of 2025-01-10.
    sc = mcap([(date(2025, 1, 9), "SHRIRAMFIN", 10.0), (date(2025, 1, 10), "SHRIRAMFIN", 2.0)])
    h = FaceValueHistory(sc, NO_CHANGES)
    at = h.on("SHRIRAMFIN", date(2025, 1, 10))
    assert (at.value, at.basis, at.reliable) == (10.0, "mcap_before", True)
    assert h.on("SHRIRAMFIN", date(2025, 1, 13)).value == 2.0


def test_face_value_walks_back_through_a_consistent_chain_of_changes():
    # Before MCAP coverage (Feb 2024) SHRIRAMFIN's face value comes from the first MCAP
    # value (2) and the recorded split 10 -> 2 on 2025-01-10.
    sc = mcap([(date(2025, 1, 10), "SHRIRAMFIN", 2.0)])
    ch = changes([("SHRIRAMFIN", date(2025, 1, 10), 10.0, 2.0, "nse_bc")])
    at = FaceValueHistory(sc, ch).on("SHRIRAMFIN", date(2023, 1, 3))
    assert (at.value, at.basis, at.reliable) == (10.0, "mcap_back", True)
    # INDIAGLYCO: MCAP 10 on 2025-08-11, split 10 -> 5 on 2025-08-12; a 2023 date has no change
    # before the first MCAP value, so the MCAP value itself is the answer.
    sc2 = mcap([(date(2025, 8, 11), "INDIAGLYCO", 10.0), (date(2025, 8, 12), "INDIAGLYCO", 5.0)])
    ch2 = changes([("INDIAGLYCO", date(2025, 8, 12), 10.0, 5.0, "nse_bc")])
    assert FaceValueHistory(sc2, ch2).on("INDIAGLYCO", date(2023, 9, 5)).value == 10.0


def test_inconsistent_chain_and_stale_mcap_are_not_reliable():
    sc = mcap([(date(2025, 1, 10), "X", 5.0)])
    ch = changes([("X", date(2024, 6, 1), 10.0, 2.0, "nse_bc")])  # leads to 2, MCAP says 5
    at = FaceValueHistory(sc, ch).on("X", date(2024, 1, 1))
    assert at.basis == "inconsistent" and not at.reliable and at.value is None
    stale = FaceValueHistory(mcap([(date(2024, 3, 1), "X", 10.0)]), NO_CHANGES).on("X", date(2024, 4, 1))
    assert stale.basis == "unknown" and not stale.reliable
    # Without MCAP, the next change's "from" value is a guess, not evidence.
    guess = FaceValueHistory(mcap([]), changes([("X", date(2025, 1, 1), 10.0, 1.0, "nse_bc")])).on("X", date(2023, 1, 1))
    assert (guess.value, guess.basis, guess.reliable) == (10.0, "next_change", False)


def test_face_value_change_read_from_split_purposes():
    assert fv_change_from_purpose("FVSPLT FRM RS 10 TO RE 1") == (10.0, 1.0)
    assert fv_change_from_purpose(
        "Face Value Split (Sub-Division) - From Rs 10/- Per Share To Rs 5/- Per Share") == (10.0, 5.0)
    assert fv_change_from_purpose("MCAP face value 10 -> 2") == (10.0, 2.0)
    assert fv_change_from_purpose("BONUS 1:1") is None


# --- Export parsing -------------------------------------------------------------------

def test_export_face_value_column_is_not_used_for_rights(tmp_path):
    # Real row: ABINFRA's export FACE VALUE is "1" (today's, after the 2025-10-17 split
    # 10 -> 1); on the rights ex-date MCAP says 10 (2025-03-07), so the issue price is
    # 10 + 27.50 = 37.50, as in the Bc file.
    p = export_file(tmp_path, '"ABINFRA","A B Infrabuild Limited","EQ","Rights 1:5 @ Premium Rs 27.50/-",'
                              '"1","10-Mar-2025","10-Mar-2025","-","-"')
    reliable = nx.parse_export(p, lambda s, d: FaceValueAt(10.0, "mcap_before", "MCAP 2025-03-07"))
    (a,) = reliable.actions
    assert a.action_type == "rights" and a.cash_amount == pytest.approx(37.5) and a.parse_status == "parsed"
    guessed = nx.parse_export(p, lambda s, d: FaceValueAt(1.0, "current_only", "today's"))
    (b,) = guessed.actions
    assert b.cash_amount is None and b.parse_status == "needs_review"
    assert "current_only" in guessed.rows[0]["note"]


@pytest.mark.parametrize("purpose, fv, ratio, issue", [
    ("RIGHTS4:5@PRM RS 4.40/-", 2.0, (4, 5), 6.4),          # real KSHITIJPOL Bc 18/06/2024
    ("RGTS 33:98PRM RS 24.30/-", 1.0, (33, 98), 25.3),      # real SAKUMA Bc 15/04/2024
    ("RIGHTS110:100@PRMRS1.75/", 1.0, (110, 100), 2.75),    # real GAL Bc 23/12/2022
    ("Rights 1:9 @ Premium 91", 10.0, (1, 9), 101.0),       # real RELTD export 08-Jun-2026
])
def test_real_glued_rights_purposes(purpose, fv, ratio, issue):
    (a,) = parse_purpose(expand_nse_abbreviations(purpose), symbol="X", series="EQ",
                         ex_date=date(2024, 1, 1), face_value=fv)
    assert a.action_type == "rights" and (a.ratio_num, a.ratio_den) == ratio
    assert a.cash_amount == pytest.approx(issue) and a.parse_status == "parsed"


def test_real_dividend_wordings_are_summed(tmp_path):
    p = export_file(
        tmp_path,
        '"PFIZER","Pfizer Limited","EQ","Dividend - Rs 35 Per Share & Special Dividend Of Rs 100 Per Share/ '
        'Special Dividend Of Rs 30","10","09-Jul-2025","09-Jul-2025","-","-"',
        '"TIRUMALCHM","Thirumalai Chemicals Limited","EQ","Annual General Meeting/Dividend - Rs  Re 1 Per Share",'
        '"1","16-Jul-2024","-","18-Jul-2024","24-Jul-2024"',
        '"3MINDIA","3M India Limited","EQ","Special Dividend - Rs 525 Per Share/ Dividend - Rs 160 Per Share",'
        '"10","05-Jul-2024","05-Jul-2024","-","-"')
    cash = {a.symbol: a.cash_amount for a in nx.parse_export(p).actions}
    assert cash == {"PFIZER": pytest.approx(165), "TIRUMALCHM": pytest.approx(1), "3MINDIA": pytest.approx(685)}


def test_every_row_has_a_disposition_and_none_is_dropped(tmp_path):
    lines = [
        '"833GS2026","GOVERNMENT OF INDIA","GS","Interest Payment","100","05-Jan-2023","07-Jan-2023","-","-"',
        '"AXITA","Axita Cotton Limited","EQ","Buy Back","1","02-Jun-2023","02-Jun-2023","-","-"',
        '"CROWN","Crown Lifters Ltd","EQ","Extra Oridinary General Meeting","10","03-May-2023","-","-","-"',
        '"GBGLOBAL","GB Global Ltd","EQ","Extra Annual General Meeting","1","22-Oct-2024","-","-","-"',
        '"MASFIN","MAS Financial Services Limited","EQ","Bonus 2:1","10","22-Feb-2024","22-Feb-2024","-","-"',
        '"MASFIN","MAS Financial Services Limited","EQ","Bonus 2:1","10","22-Feb-2024","22-Feb-2024","-","-"',
    ]
    parsed = nx.parse_export(export_file(tmp_path, *lines))
    disp = [r["disposition"] for r in parsed.rows]
    assert disp == [nx.ROW_NON_EQUITY, nx.ROW_NO_PRICE_EFFECT, nx.ROW_NO_PRICE_EFFECT, nx.ROW_NO_PRICE_EFFECT,
                    nx.ROW_ACTIONS, nx.ROW_DUPLICATE]
    assert [r["line"] for r in parsed.rows] == list(range(2, 8))
    assert len(parsed.actions) == 1 and parsed.action_lines == [6]


# --- Reconciliation with the Bc file and other sources ---------------------------------

def held(rows):
    return pd.DataFrame(rows, columns=["symbol", "ex_date", "action_type", "price_ratio", "cash_amount",
                                       "purpose_raw", "source", "parse_status"])


def export_actions(tmp_path, *lines):
    parsed = nx.parse_export(export_file(tmp_path, *lines))
    return parsed.actions


def by_status(report):
    return {(r["symbol"], str(r.get("export_ex_date") or r.get("held_ex_date")), r["status"]) for r in report}


def test_current_export_symbol_meets_the_symbol_traded_at_the_time(tmp_path):
    # The export lists Tata Motors' 2024 dividend under today's symbol TMPV; the Bc file
    # under TATAMOTORS, the symbol on the ex-date. The security key joins them.
    acts = export_actions(tmp_path, '"TMPV","Tata Motors Passenger Vehicles Limited","EQ","Dividend - Rs 3 Per Share & '
                                    'Special Dividend - Rs 3 Per Share","2","11-Jun-2024","11-Jun-2024","-","-"')
    h = held([("TATAMOTORS", date(2024, 6, 11), "dividend", None, 6.0, "DIV/SPDIV - RS 3 & RS 3", "nse_bc", "parsed")])
    key = {"TMPV": 1, "TATAMOTORS": 1}
    report, insert = nx.reconcile_export(acts, h, key_of=lambda s, d: key[s])
    assert [r["status"] for r in report] == ["matched"] and insert == []


def test_export_supplies_amount_the_bc_text_lacks(tmp_path):
    # Real 3MINDIA: Bc "SPDV/DIVRS-525/160 PR SH" has no readable amount; export gives 525 + 160.
    acts = export_actions(tmp_path, '"3MINDIA","3M India Limited","EQ","Special Dividend - Rs 525 Per Share/ '
                                    'Dividend - Rs 160 Per Share","10","05-Jul-2024","05-Jul-2024","-","-"')
    h = held([("3MINDIA", date(2024, 7, 5), "dividend", None, None, "SPDV/DIVRS-525/160 PR SH", "nse_bc", "needs_review")])
    report, insert = nx.reconcile_export(acts, h)
    assert report[0]["status"] == "export_completes_held" and insert[0].cash_amount == pytest.approx(685)


def test_bc_restated_dividend_is_replaced_by_the_export_row(tmp_path):
    # Real INDIAGLYCO 2025-09-23: Bc lists Rs 10 (before the 10 -> 5 split) and Rs 5 (after);
    # the export lists Rs 5 once. Only one dividend may be applied.
    acts = export_actions(tmp_path, '"INDIAGLYCO","India Glycols Limited","EQ","Dividend - Rs 5 Per Share","5",'
                                    '"23-Sep-2025","23-Sep-2025","-","-"')
    h = held([("INDIAGLYCO", date(2025, 9, 23), "dividend", None, 10.0, "DIV - RS 10 PER SH", "nse_bc", "parsed"),
              ("INDIAGLYCO", date(2025, 9, 23), "dividend", None, 5.0, "DIV - RS 5 PER SH", "nse_bc", "parsed")])
    report, insert = nx.reconcile_export(acts, h)
    assert report[0]["status"] == "held_restated"
    allrows = pd.concat([h, pd.DataFrame([a.to_dict() for a in insert])], ignore_index=True)
    used = _export_dividends_first(allrows)
    assert used["cash_amount"].tolist() == [5.0] and used["source"].tolist() == [EXPORT]


def test_staged_matching_and_stale_export_records(tmp_path):
    # Real DVL: the export lists Rs 3 on 12-Sep-2023 (Dhunseri Tea's dividend, DTIL in Bc)
    # and DVL's own Rs 5 on 13-Sep. Rs 5 must match Bc's Rs 5; Rs 3 is held for review.
    # Real AXITA: the export keeps the superseded 13-Nov-2023 record beside the revised 17-Nov.
    acts = export_actions(
        tmp_path,
        '"DVL","Dhunseri Ventures Limited","EQ","Annual General Meeting/Dividend - Rs 3 Per Share","10",'
        '"12-Sep-2023","-","13-Sep-2023","19-Sep-2023"',
        '"DVL","Dhunseri Ventures Limited","EQ","Annual General Meeting/Dividend - Rs 5 Per Share","10",'
        '"13-Sep-2023","-","14-Sep-2023","20-Sep-2023"',
        '"AXITA","Axita Cotton Limited","EQ","Interim Dividend - Re 0.10 Per Share","1","13-Nov-2023","13-Nov-2023","-","-"',
        '"AXITA","Axita Cotton Limited","EQ","Interim Dividend - Re 0.10 Per Share","1","17-Nov-2023","17-Nov-2023","-","-"')
    h = held([("DVL", date(2023, 9, 13), "dividend", None, 5.0, "AGM/DIV - RS 5 PER SH", "nse_bc", "parsed"),
              ("AXITA", date(2023, 11, 17), "dividend", None, 0.1, "INTDIV - RE 0.10 PER SH", "nse_bc", "parsed")])
    report, insert = nx.reconcile_export(acts, h)
    assert by_status(report) == {("DVL", "2023-09-12", "export_only_beside_matched"), ("DVL", "2023-09-13", "matched"),
                                 ("AXITA", "2023-11-13", "export_only_beside_matched"),
                                 ("AXITA", "2023-11-17", "matched")}
    assert {(a.symbol, a.ex_date, a.parse_status) for a in insert} == {
        ("DVL", date(2023, 9, 12), "needs_review"), ("AXITA", date(2023, 11, 13), "needs_review")}


def test_capital_reduction_recorded_by_both_sources_is_stored_once(tmp_path):
    # Real EASTSILK: export "Capital Reduction" ex 22-Nov-2024; Bc "CAPITAL REDUCTION" 30-Nov-2024.
    # Real MELSTAR: export 16-Aug-2024; Bc 30-Aug-2024. Neither record is ever applied.
    acts = export_actions(
        tmp_path,
        '"EASTSILK","Eastern Silk Industries Limited","EQ","Capital Reduction","2","22-Nov-2024","23-Nov-2024","-","-"',
        '"MELSTAR","Melstar Information Technologies Limited","EQ","Capital Reduction","10","16-Aug-2024",'
        '"16-Aug-2024","-","-"')
    h = held([("EASTSILK", date(2024, 11, 30), "other", None, None, "CAPITAL REDUCTION", "nse_bc", "needs_review"),
              ("MELSTAR", date(2024, 8, 30), "other", None, None, "CAPITAL REDUCTION", "nse_bc", "needs_review")])
    # EASTSILK's two dates fall in a trading gap and resolve to different listings
    # (old ISIN, new ISIN); the records must still meet.
    keys = {("EASTSILK", date(2024, 11, 22)): 478, ("EASTSILK", date(2024, 11, 30)): 2649}
    report, insert = nx.reconcile_export(acts, h, key_of=lambda s, d: keys.get((s, d), s))
    assert {(r["symbol"], r["status"], str(r["held_ex_date"])) for r in report} == {
        ("EASTSILK", "matched_unadjusted_record", "2024-11-30"), ("MELSTAR", "matched_unadjusted_record", "2024-08-30")}
    assert insert == []
    # Without a held record the export's capital reduction is still kept (never applied).
    report, insert = nx.reconcile_export(acts[:1], h.iloc[1:])
    assert report[0]["status"] == "export_only" and insert[0].action_type == "other"


def test_holiday_dated_dividend_is_not_applied_twice(tmp_path):
    # Real MASFIN: export ex-date 22-Jan-2024 (declared a market holiday); Bc revised to 23-Jan.
    acts = export_actions(tmp_path, '"MASFIN","MAS Financial Services Limited","EQ","Interim Dividend - Rs 3 Per Share",'
                                    '"10","22-Jan-2024","22-Jan-2024","-","-"')
    h = held([("MASFIN", date(2024, 1, 23), "dividend", None, 3.0, "INTDIV - RS 3 PER SH", "nse_bc", "parsed")])
    report, insert = nx.reconcile_export(acts, h)
    assert report[0]["status"] == "ex_date_conflict"
    assert [a.parse_status for a in insert] == ["needs_review"]  # stored for the record, never applied


DOLPHIN_SESSIONS = [date(2024, 1, 23), date(2024, 1, 24), date(2024, 1, 29), date(2024, 1, 30)]


def first_session(_symbol, d):
    return next((s for s in DOLPHIN_SESSIONS if s >= d), None)


def test_split_dated_inside_a_trading_gap_is_one_event(tmp_path):
    # Real DOLPHIN: export split ex-date 25-Jan-2024; no trade on 25 or 26 Jan; first session
    # 29-Jan (new ISIN), where an announcement-based record dates it.
    acts = export_actions(tmp_path, '"DOLPHIN","Dolphin Offshore Enterprises (India) Limited","EQ","Face Value Split '
                                    '(Sub-Division) - From Rs 10/- Per Share To Re 1/- Per Share","1","25-Jan-2024",'
                                    '"25-Jan-2024","-","-"')
    h = held([("DOLPHIN", date(2024, 1, 29), "split", 10.0, None, "FV SPLIT FROM RS 10 TO RE 1",
               "nse_announcement", "needs_review")])
    report, insert = nx.reconcile_export(acts, h, session_of=first_session)
    assert report[0]["status"] == "matched_same_session" and len(insert) == 1
    # Real prices: BE close 1830.60 on 2024-01-24; open and close 186.70 on 2024-01-29.
    p = pd.DataFrame({"trade_date": [date(2024, 1, 24), date(2024, 1, 29)], "open": [1830.60, 186.70],
                      "high": [1830.60, 186.70], "low": [1830.60, 186.70], "close": [1830.60, 186.70],
                      "prev_close": [1794.75, 1830.60], "volume": [100, 100]})
    both = pd.concat([h, pd.DataFrame([insert[0].to_dict()])], ignore_index=True)
    both = both.assign(ratio_num=None, ratio_den=None)
    assert len(dedupe_across_sources(both, sessions=[d for d in p["trade_date"]])) == 1
    out = adjust_prices(p, both, "split")
    assert out["adj_close"].tolist() == pytest.approx([183.06, 186.70])  # divided by 10 once, not 100


# --- Bc file revisions -------------------------------------------------------------------

def test_bc_relisting_with_identical_purpose_supersedes_the_old_date():
    # Real PRECAM: Bc150724/Bc160724 list ex-date 18/07/2024 (17 Jul was a holiday);
    # Bc180724/Bc190724 relist the same dividend with ex-date 19/07/2024. One dividend.
    old = read_bc(BC_HEADER + "BE,PRECAM,Precision Camshafts Ltd., ,19/07/2024,26/07/2024,18/07/2024, , ,"
                              "AGM/DIV - RE 1 PER SH    \n"
                              "EQ,PRECAM,Precision Camshafts Ltd., ,19/07/2024,26/07/2024,18/07/2024, , ,"
                              "AGM/DIV - RE 1 PER SH    \n")
    new = read_bc(BC_HEADER + "BE,PRECAM,Precision Camshafts Ltd., ,20/07/2024,26/07/2024,19/07/2024, , ,"
                              "AGM/DIV - RE 1 PER SH    \n"
                              "EQ,PRECAM,Precision Camshafts Ltd., ,20/07/2024,26/07/2024,19/07/2024, , ,"
                              "AGM/DIV - RE 1 PER SH    \n")
    stats = {}
    acts = resolve_actions([(date(2024, 7, 15), old), (date(2024, 7, 16), old),
                            (date(2024, 7, 18), new), (date(2024, 7, 19), new)], stats)
    assert [(a.ex_date, a.cash_amount, a.parse_status) for a in acts] == [(date(2024, 7, 19), 1.0, "parsed")]
    assert stats["superseded"] == 1


def test_revised_rights_price_is_applied_once():
    # Real SKIPPER: Bc090124 and Bc100124 list "RIGHTS 1:10 PRM RS 194/-" for 12/01/2024;
    # Bc110124 and Bc120124 list "RIGHTS 1:10 PRM RS 193/-" instead (face value 1, MCAP).
    # Prices: close 259.85 on 2024-01-11, open 253.00 and close 260.55 on 2024-01-12.
    p194 = read_bc(BC_HEADER + "EQ,SKIPPER,Skipper Limited,12/01/2024, , ,12/01/2024, , ,RIGHTS 1:10 PRM RS 194/- \n")
    p193 = read_bc(BC_HEADER + "EQ,SKIPPER,Skipper Limited,12/01/2024, , ,12/01/2024, , ,RIGHTS 1:10 PRM RS 193/- \n")
    acts = resolve_actions([(date(2024, 1, 9), p194), (date(2024, 1, 10), p194),
                            (date(2024, 1, 11), p193), (date(2024, 1, 12), p193)], {},
                           face_value_on=lambda s, d: FaceValueAt(1.0, "mcap_back", ""))
    status = {a.cash_amount: a.parse_status for a in acts}
    assert status == {195.0: "needs_review", 194.0: "parsed"}  # issue price = 1 + premium
    p = pd.DataFrame({"trade_date": [date(2024, 1, 11), date(2024, 1, 12)], "open": [257.95, 253.0],
                      "high": [259.85, 260.55], "low": [257.95, 253.0], "close": [259.85, 260.55],
                      "prev_close": [256.05, 259.85], "volume": [100, 100]})
    out = adjust_prices(p, pd.DataFrame([a.to_dict() for a in acts]), "split")
    terp = (259.85 * 10 + 194.0 * 1) / 11
    assert out["close"].iloc[0] / out["adj_close"].iloc[0] == pytest.approx(259.85 / terp)  # once, at 194
