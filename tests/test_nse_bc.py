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
