from datetime import date

from aura.data.corporate_actions import parse_nse_export, parse_purpose
from synthetic import CORPORATE_ACTIONS_CSV

KW = dict(symbol="X", series="EQ", ex_date=date(2024, 1, 1))


def one(purpose, **extra):
    acts = parse_purpose(purpose, **KW, **extra)
    assert len(acts) == 1, acts
    return acts[0]


def test_split():
    a = one("Face Value Split (Sub-Division) - From Rs 10/- Per Share To Re 1/- Per Share")
    assert (a.action_type, a.price_ratio, a.parse_status) == ("split", 10.0, "parsed")
    assert one("Face Value Split (Sub-Division) - From Rs 5/- Per Share To Rs 2/- Per Share").price_ratio == 2.5


def test_consolidation():
    a = one("Face Value Consolidation - From Re 1/- Per Share To Rs 10/- Per Share")
    assert (a.action_type, a.price_ratio) == ("consolidation", 0.1)


def test_bonus_ratio_is_new_for_held():
    assert one("Bonus 1:1").price_ratio == 2.0
    assert one("Bonus 3:2").price_ratio == 2.5  # 3 new for every 2 held


def test_dividends_are_summed():
    a = one("Interim Dividend - Rs 5.50 Per Share And Special Dividend - Rs 2 Per Share")
    assert (a.action_type, a.cash_amount) == ("dividend", 7.5)
    assert one("Dividend - Re 0.50 Per Share").cash_amount == 0.5
    assert one("Dividend 150%", face_value=2.0).cash_amount == 3.0


def test_bonus_and_dividend_in_one_purpose():
    acts = parse_purpose("Bonus 1:2/Dividend - Rs 4 Per Share", **KW)
    assert {a.action_type for a in acts} == {"bonus", "dividend"}


def test_rights_with_issue_price():
    a = one("Rights 1:5 @ Premium Rs 90/-", face_value=10.0)
    assert (a.action_type, a.ratio_num, a.ratio_den, a.cash_amount, a.parse_status) == ("rights", 1, 5, 100.0, "parsed")
    assert one("Rights 1:5").parse_status == "needs_review"


def test_unclear_events_kept_for_review():
    assert one("Demerger").parse_status == "needs_review"
    assert one("Scheme Of Arrangement").action_type == "other"
    assert one("Something unheard of").parse_status == "needs_review"


def test_meetings_ignored():
    assert parse_purpose("Annual General Meeting", **KW) == []


def test_nse_export():
    acts = parse_nse_export(CORPORATE_ACTIONS_CSV)
    by = {(a.symbol, a.action_type): a for a in acts}
    assert by[("ABC", "split")].ex_date == date(2024, 7, 4)
    assert by[("ABC", "split")].face_value == 10.0
    assert by[("DEF", "bonus")].price_ratio == 2.0
    assert by[("RELIANCE", "dividend")].cash_amount == 10.0
    assert len(acts) == 3  # AGM row produces nothing
