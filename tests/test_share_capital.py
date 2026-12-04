"""MCAP share-capital reconciliation, on values copied from real NSE MCAP and bhavcopy files."""
from datetime import date

import pandas as pd
import pytest

from aura.data import share_capital as shc

D = date.fromisoformat


def sc(rows):
    return pd.DataFrame(rows, columns=["trade_date", "symbol", "series", "face_value", "issue_size"])


def px(rows):
    return pd.DataFrame(rows, columns=["symbol", "trade_date", "prev_close", "open", "close"])


def acts(rows):
    return pd.DataFrame(rows, columns=["symbol", "ex_date", "action_type", "price_ratio", "parse_status", "source"])


NO_ACTIONS = acts([])

# MCAP09012025 / MCAP10012025 and the bhavcopies of the same days. No Bc file lists this split.
SHRIRAMFIN_SC = sc([(D("2025-01-09"), "SHRIRAMFIN", "EQ", 10.0, 376058777.0),
                    (D("2025-01-10"), "SHRIRAMFIN", "EQ", 2.0, 1880293885.0)])


def test_shriramfin_split_found_only_in_mcap():
    prices = px([("SHRIRAMFIN", D("2025-01-10"), 2809.85, 566.0, 532.0)])
    changes = shc.detect_share_changes(SHRIRAMFIN_SC)
    assert len(changes) == 1 and changes[0].fv_ratio == 5.0 and changes[0].issue_ratio == 5.0
    report, new = shc.reconcile(changes, NO_ACTIONS, prices, coverage=(D("2025-01-09"), D("2025-01-10")))
    assert [r["status"] for r in report] == ["mcap_only_confirmed"]
    (a,) = new
    assert (a.action_type, a.ex_date, a.price_ratio, a.parse_status, a.source) == \
        ("split", D("2025-01-10"), 5.0, "parsed", "nse_mcap")
    assert (a.ratio_num, a.ratio_den) == (5, 1)


def test_face_value_change_without_price_move_is_not_applied():
    # Hypothetical prices: the face value changed but the price did not move.
    prices = px([("SHRIRAMFIN", D("2025-01-10"), 2809.85, 2800.0, 2810.0)])
    report, new = shc.reconcile(shc.detect_share_changes(SHRIRAMFIN_SC), NO_ACTIONS, prices)
    assert report[0]["status"] == "mcap_only_unconfirmed"
    assert new[0].parse_status == "needs_review"


def test_recorded_split_and_bonus_on_one_day_match_combined_multiplier():
    # CGCL, ex 2024-03-05: "FV SPLT FRM RS 2 TO RE 1" and "BONUS 1:1"; MCAP 2 -> 1, issue x4.
    s = sc([(D("2024-03-04"), "CGCL", "EQ", 2.0, 206234993.0), (D("2024-03-05"), "CGCL", "EQ", 1.0, 824939972.0)])
    a = acts([("CGCL", D("2024-03-05"), "split", 2.0, "parsed", "nse_bc"),
              ("CGCL", D("2024-03-05"), "bonus", 2.0, "parsed", "nse_bc")])
    report, new = shc.reconcile(shc.detect_share_changes(s), a, px([]), coverage=(D("2024-03-04"), D("2024-03-05")))
    assert [r["status"] for r in report] == ["matched"] and new == []


def test_split_with_esop_allotment_matches_on_face_value():
    # PERSISTENT 2024-03-28: face value 10 -> 5, issue 76,925,000 -> 154,050,000 (2.0026x).
    s = sc([(D("2024-03-27"), "PERSISTENT", "EQ", 10.0, 76925000.0),
            (D("2024-03-28"), "PERSISTENT", "EQ", 5.0, 154050000.0)])
    a = acts([("PERSISTENT", D("2024-03-28"), "split", 2.0, "parsed", "nse_bc")])
    report, _ = shc.reconcile(shc.detect_share_changes(s), a, px([]))
    assert report[0]["status"] == "matched"


def test_rights_issue_share_increase_is_not_inferred_as_bonus():
    # SOUTHBANK rights 1:4 ex 2024-02-27: issue x1.25 and the price fell 37.10 -> 32.70.
    s = sc([(D("2024-02-26"), "SOUTHBANK", "EQ", 1.0, 2092741018.0),
            (D("2024-02-27"), "SOUTHBANK", "EQ", 1.0, 2615926273.0)])
    prices = px([("SOUTHBANK", D("2024-02-27"), 37.10, 33.40, 32.70)])
    with_rights = acts([("SOUTHBANK", D("2024-02-27"), "rights", None, "parsed", "nse_bc")])
    report, new = shc.reconcile(shc.detect_share_changes(s), with_rights, prices)
    assert report[0]["status"] == "explained_by_other_action" and new == []
    # Even with no recorded rights, a 1.13x move is not close enough to a 1.25x bonus.
    report, new = shc.reconcile(shc.detect_share_changes(s), NO_ACTIONS, prices)
    assert report[0]["status"] == "issue_change_unexplained" and new == []


def test_recorded_action_missing_from_mcap_is_reported():
    s = sc([(D("2024-03-01"), "X", "EQ", 10.0, 1e6), (D("2024-03-08"), "X", "EQ", 10.0, 1e6)])
    a = acts([("X", D("2024-03-05"), "bonus", 2.0, "parsed", "nse_bc")])
    report, _ = shc.reconcile(shc.detect_share_changes(s), a, px([]), coverage=(D("2024-03-01"), D("2024-03-08")),
                              present_symbols={"X"})
    assert [r["status"] for r in report] == ["recorded_not_in_mcap"]
    # A symbol absent from MCAP altogether (ETFs) has nothing to compare with.
    report, _ = shc.reconcile([], a, px([]), coverage=(D("2024-03-01"), D("2024-03-08")), present_symbols=set())
    assert [r["status"] for r in report] == ["symbol_not_in_mcap"]
    # An unreviewed (e.g. withdrawn) action with no MCAP change is consistent: not reported.
    report, _ = shc.reconcile(shc.detect_share_changes(s), a.assign(parse_status="needs_review"), px([]),
                              coverage=(D("2024-03-01"), D("2024-03-08")), present_symbols={"X"})
    assert report == []


def test_recorded_action_before_mcap_coverage_is_not_reported():
    a = acts([("X", D("2024-02-01"), "bonus", 5.0, "parsed", "nse_bc")])
    report, _ = shc.reconcile([], a, px([]), coverage=(D("2024-02-01"), D("2024-04-30")))
    assert report == []  # first MCAP day: nothing to compare with


def test_small_issue_changes_are_ignored():
    s = sc([(D("2024-03-01"), "X", "EQ", 10.0, 1e6), (D("2024-03-04"), "X", "EQ", 10.0, 1.05e6)])
    report, new = shc.reconcile(shc.detect_share_changes(s), NO_ACTIONS, px([]))
    assert report == [] and new == []


def test_consolidation_during_trading_suspension_is_matched_not_duplicated():
    # VERTOZ: Bc "CNSLDATNRE1 TO RS10" ex 2025-06-25; no trading 25-Jun..10-Jul; MCAP shows
    # face value 1 -> 10 and issue size /10 between the sessions of 24-Jun and 11-Jul.
    s = sc([(D("2025-06-24"), "VERTOZ", "EQ", 1.0, 852300000.0), (D("2025-07-11"), "VERTOZ", "EQ", 10.0, 85230000.0)])
    a = acts([("VERTOZ", D("2025-06-25"), "consolidation", 0.1, "parsed", "nse_bc")])
    prices = px([("VERTOZ", D("2025-06-24"), 9.36, 9.36, 9.17), ("VERTOZ", D("2025-07-11"), 9.81, 96.28, 87.11)])
    report, new = shc.reconcile(shc.detect_share_changes(s), a, prices)
    assert [r["status"] for r in report] == ["matched"] and new == []


def test_unconfirmed_recorded_action_still_prevents_a_duplicate():
    # CCAVENUE: Bc consolidation with record date 2026-10-13 and no ex-date (needs_review);
    # MCAP face value 1 -> 10 from 12-Oct to 19-Oct.
    s = sc([(D("2026-10-12"), "CCAVENUE", "EQ", 1.0, 3488398375.0),
            (D("2026-10-19"), "CCAVENUE", "EQ", 10.0, 348947763.0)])
    a = acts([("CCAVENUE", D("2026-10-13"), "consolidation", 0.1, "needs_review", "nse_bc")])
    report, new = shc.reconcile(shc.detect_share_changes(s), a, px([]))
    assert [r["status"] for r in report] == ["matched"] and new == []


def test_price_move_uses_last_traded_close_not_prevclose():
    # CCAVENUE 2026-10-19: last close 13.83 (12-Oct), PREVCLOSE already adjusted to 138.30.
    prices = px([("CCAVENUE", D("2026-10-12"), 14.90, 14.91, 13.83),
                 ("CCAVENUE", D("2026-10-19"), 138.30, 135.65, 130.05)])
    moves = shc.observed_moves(prices, "CCAVENUE", D("2026-10-19"), 0, 0)
    assert moves[0][1] == pytest.approx(13.83 / 130.05)


def test_partial_bonus_waiver_confirmed_by_exchange_prevclose():
    # UEL: Bc "BONUS 17:25" (x1.68) ex 2025-05-30; MCAP issue 131,626,590 -> 179,132,656 (x1.36);
    # last close 454.65 (26-May), NSE PREVCLOSE on 02-Jun 270.65 = 454.65 / 1.68.
    s = sc([(D("2025-05-26"), "UEL", "EQ", 1.0, 131626590.0), (D("2025-06-02"), "UEL", "EQ", 1.0, 179132656.0)])
    a = acts([("UEL", D("2025-05-30"), "bonus", 1.68, "parsed", "nse_bc")])
    prices = px([("UEL", D("2025-05-26"), 443.10, 430.10, 454.65), ("UEL", D("2025-06-02"), 270.65, 284.15, 284.15)])
    report, new = shc.reconcile(shc.detect_share_changes(s), a, prices)
    assert [r["status"] for r in report] == ["matched_by_exchange_adjustment"] and new == []
    # Without NSE's confirmation it stays a mismatch.
    report, _ = shc.reconcile(shc.detect_share_changes(s), a, prices.assign(prev_close=454.65))
    assert [r["status"] for r in report] == ["mismatch"]
