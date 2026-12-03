"""Regression tests for NSE's book-closure (Bc) file, found during real-data verification.

The header and PURPOSE wordings below are copied from genuine NSE files
(PR021224.zip / Bc021224.csv). They document the format; the real-data evidence itself is
recorded in docs/PHASE1_VERIFICATION.md.
"""

from datetime import date

import pandas as pd
import pytest

from aura.data.corporate_actions import expand_nse_abbreviations, parse_purpose
from aura.data.nse_pr import actions_from_bc, pr_url, read_bc
from aura.pipeline import explained_action_dates

BC_SAMPLE = """SERIES,SYMBOL,SECURITY,RECORD_DT,BC_STRT_DT,BC_END_DT,EX_DT,ND_STRT_DT,ND_END_DT,PURPOSE
BE,CANFINHOME,Can Fin Homes Ltd,04/12/2024, , ,04/12/2024, , ,INTDIV - RS 6 PER SH     
EQ,CANFINHOME,Can Fin Homes Ltd,04/12/2024, , ,04/12/2024, , ,INTDIV - RS 6 PER SH     
BE,STAR,Strides Pharma ScienceLtd,06/12/2024, , ,06/12/2024, , ,DEMERGER                 
BE,GILLETTE,GILLETTE INDIA LTD-Depo, ,27/11/2024,03/12/2024,26/11/2024, , ,AGM/DIV - RS 45 PER SH   
BE,TARACHAND,Tara Chand Infra Soln Ltd,05/12/2024, , ,05/12/2024, , ,FVSPLT FRM RS 10 TO RS 2 
BE,WIPRO,WIPRO LTD,03/12/2024, , ,03/12/2024, , ,BONUS 1:1                
BE,DIACABS,Diamond Power Infra Ltd,03/12/2024, , ,03/12/2024, , ,FVSPLT FRM RS10 TO RE 1  
EQ,NOEXDATE,No Ex Date Ltd,10/12/2024, , , , , ,DIV - RS 2 PER SH
MF,UFDQIPIRVI,Some Fund, , , ,21/12/2022, , ,DIV/STP
"""


def one(purpose):
    acts = parse_purpose(expand_nse_abbreviations(purpose), symbol="X", series="EQ",
                         ex_date=date(2024, 1, 1), face_value=10.0)
    return [(a.action_type, a.price_ratio, a.cash_amount, a.parse_status) for a in acts]


@pytest.mark.parametrize("purpose, expected", [
    ("FVSPLT FRM RS 10 TO RE 1", [("split", 10.0, None, "parsed")]),
    ("FV SPLT FRM RS 2 TO RE 1", [("split", 2.0, None, "parsed")]),
    ("FVSPLT FRM RS10 TO RE 1", [("split", 10.0, None, "parsed")]),
    ("INTDIV - RS 6 PER SH", [("dividend", None, 6.0, "parsed")]),
    ("AGM/DIV - RE 0.50 PER SH", [("dividend", None, 0.5, "parsed")]),
    ("AGM/DIV/SPDV RS 5 & 3", [("dividend", None, 8.0, "parsed")]),
    ("DIV-RS4/SPLDIV-RS6", [("dividend", None, 10.0, "parsed")]),
    ("DIV/SPLDV- RS 2/RE 0.5", [("dividend", None, 2.5, "parsed")]),
    ("INTDIV-3/SPLDIV-2 PRSH", [("dividend", None, 5.0, "parsed")]),
    ("RIGHTS 1:5 @ PRM RS 90/-", [("rights", None, 100.0, "parsed")]),
    ("RGHTS 2:7 @PRM RS 140/-", [("rights", None, 150.0, "parsed")]),
    ("CAP RED", [("other", None, None, "needs_review")]),
    ("MERGER", [("other", None, None, "needs_review")]),
    ("ANNUAL GENERAL MEETING", []),
    ("INTEREST PAYMENT", []),
])
def test_nse_abbreviated_purposes(purpose, expected):
    assert one(purpose) == expected


def test_bc_file_to_actions():
    acts = actions_from_bc(read_bc(BC_SAMPLE), date(2024, 12, 2))
    by = {(a.symbol, a.action_type): a for a in acts}
    assert by[("WIPRO", "bonus")].price_ratio == 2.0 and by[("WIPRO", "bonus")].ex_date == date(2024, 12, 3)
    assert by[("TARACHAND", "split")].price_ratio == 5.0
    assert by[("DIACABS", "split")].price_ratio == 10.0
    assert by[("GILLETTE", "dividend")].ex_date == date(2024, 11, 26)
    assert by[("NOEXDATE", "dividend")].ex_date == date(2024, 12, 10)  # blank EX_DT -> record date
    assert sum(a.symbol == "CANFINHOME" for a in acts) == 1  # EQ + BE rows collapsed
    assert not any(a.symbol == "UFDQIPIRVI" for a in acts)  # mutual-fund series ignored
    assert all(a.known_by == date(2024, 12, 2) and a.series == "EQ" for a in acts)
    assert by[("WIPRO", "bonus")].purpose_raw == "BONUS 1:1"  # original text kept


def test_pr_url():
    assert pr_url(date(2024, 12, 2)).endswith("/archives/equities/bhavcopy/pr/PR021224.zip")


def test_unparsed_action_does_not_silence_unrecorded_adjustment_warning():
    actions = pd.DataFrame([
        dict(symbol="A", ex_date=date(2024, 1, 2), action_type="other", parse_status="needs_review"),
        dict(symbol="B", ex_date=date(2024, 1, 2), action_type="split", parse_status="needs_review"),
        dict(symbol="C", ex_date=date(2024, 1, 2), action_type="split", parse_status="parsed"),
        dict(symbol="D", ex_date=date(2024, 1, 2), action_type="demerger", parse_status="needs_review"),
        dict(symbol="E", ex_date=date(2024, 1, 2), action_type="dividend", parse_status="parsed"),
    ])
    assert explained_action_dates(actions) == {("C", date(2024, 1, 2)), ("D", date(2024, 1, 2))}


def test_unquoted_comma_in_purpose_is_kept_and_flagged():
    # Real line from NSE Bc210824.csv: the PURPOSE field contains an unquoted comma.
    raw = (
        "SERIES,SYMBOL,SECURITY,RECORD_DT,BC_STRT_DT,BC_END_DT,EX_DT,ND_STRT_DT,ND_END_DT,PURPOSE\n"
        "EQ,SURYAROSNI,Surya Roshni Ltd,23/08/2024, , ,23/08/2024, , ,DIV - RS 2,50 PER SH     \n"
        "EQ,WIPRO,WIPRO LTD,03/12/2024, , ,03/12/2024, , ,BONUS 1:1\n"
        "\n"
    )
    df = read_bc(raw)
    assert len(df) == 2
    assert df.loc[0, "PURPOSE"] == "DIV - RS 2,50 PER SH"
    acts = {a.symbol: a for a in actions_from_bc(df, date(2024, 8, 21))}
    assert acts["SURYAROSNI"].action_type == "dividend"
    assert acts["SURYAROSNI"].parse_status == "needs_review"
    assert acts["WIPRO"].parse_status == "parsed"


def test_iso_dates_used_since_october_2025_are_parsed():
    # Real lines from NSE Bc151125-era files: dates switched from dd/mm/yyyy to ISO.
    raw = (
        "SERIES,SYMBOL,SECURITY,RECORD_DT,BC_STRT_DT,BC_END_DT,EX_DT,ND_STRT_DT,ND_END_DT,PURPOSE\n"
        "BE,HDFCAMC,HDFC AMC Limited,2025-11-26,,,2025-11-26,,,BONUS 1:1\n"
        "EQ,HDFCAMC,HDFC AMC Limited,2025-11-26,,,2025-11-26,,,BONUS 1:1\n"
        "EQ,CAMS,Computer Age Management Services Limited,2025-12-05,,,,,,FV SPLT FRM RS 10 TO RS 2\n"
    )
    acts = {a.symbol: a for a in actions_from_bc(read_bc(raw), date(2025, 11, 15))}
    assert acts["HDFCAMC"].ex_date == date(2025, 11, 26) and acts["HDFCAMC"].action_type == "bonus"
    assert acts["CAMS"].ex_date == date(2025, 12, 5) and acts["CAMS"].action_type == "split"


def test_unknown_bc_date_format_fails_loudly():
    raw = (
        "SERIES,SYMBOL,SECURITY,RECORD_DT,BC_STRT_DT,BC_END_DT,EX_DT,ND_STRT_DT,ND_END_DT,PURPOSE\n"
        "EQ,ABC,ABC Ltd,26-Nov-2025,,,26-Nov-2025,,,BONUS 1:1\n"
    )
    with pytest.raises(ValueError, match="unrecognised Bc date"):
        actions_from_bc(read_bc(raw), date(2025, 11, 15))


@pytest.mark.parametrize("purpose, kind, ratio, amounts", [
    # Real PURPOSE strings from NSE Bc files that were previously classified "other".
    ("DIVSPDV - RS 3 & 4", "dividend", None, [3.0, 4.0]),
    ("INTDVSPDV- RS 5 & RS 10", "dividend", None, [5.0, 10.0]),
    ("INTDVSPDVRS 5 & 7", "dividend", None, [5.0, 7.0]),
    ("DIV/SPDV RE 0.75 RE 0.75", "dividend", None, [0.75, 0.75]),       # real SARDAEN 2023-09-08
    ("AGM/DIV-RS-1.5/SPDV-RS 1", "dividend", None, [1.5, 1.0]),         # real VLSFINANCE 2024-09-20
    ("DIV - RS 8 PER SH", "dividend", None, [8.0]),
    ("DVSPDV - RS 2/RS 1", "dividend", None, [2.0, 1.0]),
    ("SPECIALDIV - RS 12 PER SH", "dividend", None, [12.0]),
    ("INDIV - RS 4 PER SH", "dividend", None, [4.0]),
    ("CNSLDATNRS10 TO RS1000", "consolidation", 0.01, None),
    ("CNSLDATN RE 1 TO RS 10", "consolidation", 0.1, None),
    ("RHTS 1:4@PRM RE 9", "rights", None, None),
    ("RIGHT7:40 @PRM RS 26/-", "rights", None, None),
    ("RGHT 3:10 @PRM RS 50", "rights", None, None),
])
def test_glued_and_misspelt_bc_purposes(purpose, kind, ratio, amounts):
    acts = parse_purpose(expand_nse_abbreviations(purpose), symbol="X", series="EQ", ex_date=date(2024, 1, 1))
    assert {a.action_type for a in acts} == {kind}, (purpose, acts)
    if ratio is not None:
        assert acts[0].price_ratio == pytest.approx(ratio)
    if amounts is not None:
        assert sum(a.cash_amount for a in acts) == pytest.approx(sum(amounts))  # amounts are summed


HEADER = "SERIES,SYMBOL,SECURITY,RECORD_DT,BC_STRT_DT,BC_END_DT,EX_DT,ND_STRT_DT,ND_END_DT,PURPOSE\n"


def test_revised_ex_date_in_later_file_wins_and_known_by_is_earliest():
    # Real HAL split: Bc120923 listed ex-date 29/09/2023, Bc280923 revised it to 28/09/2023.
    early = read_bc(HEADER + "BE,HAL,HAL,29/09/2023, , ,29/09/2023, , ,FV SPLT FRM RS 10 TO RS 5\n"
                             "EQ,HAL,HAL,29/09/2023, , ,29/09/2023, , ,FV SPLT FRM RS 10 TO RS 5\n")
    late = read_bc(HEADER + "BE,HAL,HAL,29/09/2023, , ,28/09/2023, , ,FV SPLT FRM RS 10 TO RS 5\n"
                            "EQ,HAL,HAL,29/09/2023, , ,28/09/2023, , ,FV SPLT FRM RS 10 TO RS 5\n")
    from aura.data.nse_pr import resolve_actions

    acts = resolve_actions([(date(2023, 9, 12), early), (date(2023, 9, 28), late)])
    assert len(acts) == 1
    assert acts[0].ex_date == date(2023, 9, 28) and acts[0].known_by == date(2023, 9, 12)
    assert acts[0].parse_status == "parsed" and acts[0].price_ratio == 2


def test_eq_row_preferred_when_series_disagree():
    # Real BEL interim dividend in Bc040326: BE row 05/03/2026, EQ row 06/03/2026.
    df = read_bc(HEADER + "BE,BEL,BEL,06/03/2026, , ,05/03/2026, , ,INTDIV - RS 1.95 PER SH\n"
                          "EQ,BEL,BEL,06/03/2026, , ,06/03/2026, , ,INTDIV - RS 1.95 PER SH\n")
    (a,) = actions_from_bc(df, date(2026, 3, 4))
    assert a.ex_date == date(2026, 3, 6)


def test_missing_ex_date_uses_record_date_but_needs_review():
    df = read_bc(HEADER + "EQ,POWERMECH,Power Mech,08/10/2024, , , , , ,BONUS 1:1\n")
    (a,) = actions_from_bc(df, date(2024, 9, 5))
    assert a.ex_date == date(2024, 10, 8) and a.parse_status == "needs_review"
    # ...unless another file publishes the ex-date.
    from aura.data.nse_pr import resolve_actions

    later = read_bc(HEADER + "EQ,POWERMECH,Power Mech,08/10/2024, , ,08/10/2024, , ,BONUS 1:1\n")
    (b,) = resolve_actions([(date(2024, 9, 5), df), (date(2024, 10, 1), later)])
    assert b.parse_status == "parsed" and b.known_by == date(2024, 9, 5)


def test_withdrawn_listing_superseded_by_revised_record_date():
    # Real POWERMECH bonus: first listed with record 28/09/2024 (ex 27/09), withdrawn from the
    # files from early September, relisted with record and ex-date 08/10/2024.
    from aura.data.nse_pr import resolve_actions

    old = HEADER + "EQ,POWERMECH,Power Mech,28/09/2024, , ,27/09/2024, , ,BONUS 1:1\n"
    new = HEADER + "EQ,POWERMECH,Power Mech,08/10/2024, , ,08/10/2024, , ,BONUS 1:1\n"
    empty = HEADER
    frames = [(date(2024, 8, 23), read_bc(old)), (date(2024, 9, 3), read_bc(old)),
              (date(2024, 9, 4), read_bc(new)), (date(2024, 9, 26), read_bc(new)),
              (date(2024, 10, 7), read_bc(new)), (date(2024, 10, 8), read_bc(empty))]
    stats = {}
    acts = resolve_actions(frames, stats)
    assert [(a.ex_date, a.parse_status) for a in acts] == [(date(2024, 10, 8), "parsed")]
    assert acts[0].known_by == date(2024, 9, 4)
    assert stats == {"superseded": 1, "withdrawn": 0}


def test_withdrawn_listing_without_relisting_needs_review():
    # Real APTECHT bonus 2:5 (record 06/07/2023): dropped from the files before its date,
    # and the price showed no bonus adjustment.
    from aura.data.nse_pr import resolve_actions

    row = HEADER + "EQ,APTECHT,Aptech,06/07/2023, , ,06/07/2023, , ,BONUS 2:5\n"
    frames = [(date(2023, 6, 28), read_bc(row)), (date(2023, 7, 4), read_bc(row)),
              (date(2023, 7, 5), read_bc(HEADER))]
    stats = {}
    (a,) = resolve_actions(frames, stats)
    assert a.parse_status == "needs_review" and stats["withdrawn"] == 1


def test_share_count_listing_moved_to_later_date_with_reworded_purpose():
    # Real SARVESHWAR: bonus 2:1 and FV split listed for 05/09/2023 until Bc040923, relisted from
    # Bc070923 for 15/09/2023 with the split reworded. Prices confirm 15/09 (145.15 -> 4.90, 30x).
    from aura.data.nse_pr import resolve_actions

    old = (HEADER + "EQ,SARVESHWAR,S,05/09/2023, , ,05/09/2023, , ,BONUS 2:1\n"
           "EQ,SARVESHWAR,S,05/09/2023, , ,05/09/2023, , ,FVSPLT FRM RS 10 TO RE 1\n")
    new = (HEADER + "EQ,SARVESHWAR,S,15/09/2023, , ,15/09/2023, , ,BONUS 2:1\n"
           "EQ,SARVESHWAR,S,15/09/2023, , ,15/09/2023, , ,FV SPLT FRM RS 10 TO RE 1\n")
    frames = [(date(2023, 8, 29), read_bc(old)), (date(2023, 9, 4), read_bc(old)),
              (date(2023, 9, 5), read_bc(HEADER)), (date(2023, 9, 7), read_bc(new)),
              (date(2023, 9, 14), read_bc(new))]
    acts = resolve_actions(frames, {})
    assert sorted((a.ex_date, a.action_type) for a in acts) == [
        (date(2023, 9, 15), "bonus"), (date(2023, 9, 15), "split")]


def test_two_genuine_bonuses_are_both_kept():
    from aura.data.nse_pr import resolve_actions

    a = HEADER + "EQ,UEL,U,20/09/2024, , ,20/09/2024, , ,BONUS 1:4\n"
    b = HEADER + "EQ,UEL,U,30/05/2025, , ,30/05/2025, , ,BONUS 17:25\n"
    acts = resolve_actions([(date(2024, 9, 10), read_bc(a)), (date(2025, 5, 20), read_bc(b))], {})
    assert len(acts) == 2


@pytest.mark.parametrize("purpose, kind, ratio", [
    ("FV SPLT FRM RS 10 TO 1", "split", 10.0),        # real V2RETAIL 2026-03-25
    ("FVSPLT FRMRS 100 TO RE 1", "split", 100.0),      # real LICMFGOLD 2026-03-06
    ("SCH AGMT-BONUS NCRPS 4:1", "other", None),       # real TVSMOTOR 2025-08-25: preference shares
    ("BONUS NCRPS1:116", "other", None),               # real SUNCLAYLTD 2023-03-24
    ("AGM/GDIV - RS 3 PER SH", "other", None),         # real NSE typo: kept visible, not dropped
    ("AGM/DI-RS 2 PER SH", "other", None),
])
def test_more_real_share_count_purposes(purpose, kind, ratio):
    acts = parse_purpose(expand_nse_abbreviations(purpose), symbol="X", series="EQ", ex_date=date(2024, 1, 1))
    assert [a.action_type for a in acts] == [kind]
    if ratio:
        assert acts[0].price_ratio == ratio and acts[0].parse_status == "parsed"


def test_rights_issue_price_uses_face_value_on_the_ex_date():
    from aura.data.nse_pr import resolve_actions

    # Real GRASIM rights (Bc080124): premium 1810 on face value Rs 2 -> issue price 1812.
    rights = read_bc(HEADER + "EQ,GRASIM,Grasim,10/01/2024, , ,10/01/2024, , ,RGHTS 6:179 PRM RS 1810\n")
    (a,) = resolve_actions([(date(2024, 1, 8), rights)], {}, {"GRASIM": 2.0})
    assert a.action_type == "rights" and a.cash_amount == 1812 and a.parse_status == "parsed"
    # A later split means the face value on the rights date was the split's "from" value.
    split = read_bc(HEADER + "EQ,GRASIM,Grasim,01/06/2025, , ,01/06/2025, , ,FV SPLT FRM RS 10 TO RS 2\n")
    acts = resolve_actions([(date(2024, 1, 8), rights), (date(2025, 5, 20), split)], {}, {"GRASIM": 2.0})
    assert {a.action_type: a.cash_amount for a in acts}["rights"] == 1820
    # Unknown face value: issue price unknown, needs review.
    (u,) = resolve_actions([(date(2024, 1, 8), rights)], {}, {})
    assert u.cash_amount is None and u.parse_status == "needs_review"


def test_plain_meetings_are_still_ignored():
    for p in ["ANNUAL GENERAL MEETING", "EGM", "BUY BACK"]:
        assert parse_purpose(expand_nse_abbreviations(p), symbol="X", series="EQ", ex_date=date(2024, 1, 1)) == []
