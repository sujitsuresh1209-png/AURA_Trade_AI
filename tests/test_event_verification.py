"""Verification status of rights issues and demergers, built from genuine NSE prices and
records (Phase 1 verification, section 6e). These reproduce real cases; they test the
classification rules and are not themselves evidence of real-data validation."""
from datetime import date

import pandas as pd
import pytest

from aura.data.adjust import share_count_decisions
from aura.data.event_verification import (
    DEMERGER_LISTING_TOLERANCE,
    VERIFIED,
    classify,
    read_demerger_entitlements,
    read_rights_announcements,
    restricts,
    spans,
)
from aura.pipeline import _judge_same_session_together, classify_events

ANN = read_rights_announcements()
ENT = read_demerger_entitlements()


def prices(sym, rows):
    """rows: (date, open, close, prev_close) from the real bhavcopies."""
    return pd.DataFrame([{"symbol": sym, "trade_date": date.fromisoformat(d), "open": o, "high": max(o, c),
                          "low": min(o, c), "close": c, "prev_close": p, "volume": 1} for d, o, c, p in rows])


def action(sym, ex, kind, num=None, den=None, cash=None, fv=None, status="parsed", known=None, purpose=""):
    return {"symbol": sym, "ex_date": date.fromisoformat(ex), "action_type": kind, "price_ratio": None,
            "ratio_num": num, "ratio_den": den, "cash_amount": cash, "face_value": fv, "parse_status": status,
            "source": "nse_bc", "known_by": date.fromisoformat(known) if known else None, "purpose_raw": purpose}


def judge(p, acts, listing=None):
    df = pd.DataFrame(acts)
    out = []
    for dec, (_, act) in zip(share_count_decisions(p, df), df.iterrows()):
        out.append((dec, *classify(dec, act, ANN, ENT, listing)))
    return out


def test_committed_evidence_files_are_valid():
    assert ENT[("RELIANCE", date(2023, 7, 20))].spun_off_symbol == "JIOFIN"
    assert str(ENT[("ITC", date(2025, 1, 6))].entitlement) == "1/10"
    tata = [a for a in ANN["TATACONSUM"] if a.announced_on == date(2024, 7, 24)]
    assert tata and str(tata[0].ratio) == "1/26" and tata[0].issue_price == 818 and not tata[0].partly_paid
    adani = [a for a in ANN["ADANIENT"] if a.announced_on == date(2025, 11, 12)]
    assert adani and adani[0].issue_price == 1800 and adani[0].partly_paid
    assert "GRASIM" not in ANN  # no announcement in the PR bundles states GRASIM's issue price


def test_tataconsum_rights_verified_by_the_company_announcement():
    p = prices("TATACONSUM", [("2024-07-25", 1232.0, 1223.6, 1231.25), ("2024-07-26", 1216.05, 1213.65, 1223.6)])
    ((dec, status, detail),) = judge(p, [action("TATACONSUM", "2024-07-26", "rights", 1, 26, 818.0, 1.0)])
    assert dec.applied and dec.method == "rights_terp"
    assert dec.price_ratio == pytest.approx(1223.6 / ((1223.6 * 26 + 818) / 27))  # 1.0124
    assert status == "verified_by_announcement" and "An240724.txt" in detail


def test_grasim_rights_is_unverified_without_an_independent_issue_price():
    p = prices("GRASIM", [("2024-01-09", 2082.15, 2064.05, 2067.7), ("2024-01-10", 2058.8, 2068.55, 2064.05)])
    ((dec, status, _),) = judge(p, [action("GRASIM", "2024-01-10", "rights", 6, 179, 1812.0, 2.0)])
    assert dec.applied and dec.price_ratio == pytest.approx(1.0040, abs=1e-4)
    assert status == "unverified_not_checkable" and restricts(status, "split")


def test_adanient_partly_paid_rights_is_not_verified_by_its_announcement():
    p = prices("ADANIENT", [("2025-11-14", 2500.0, 2516.8, 2488.2), ("2025-11-17", 2460.0, 2462.0, 2516.8)])
    ((dec, status, detail),) = judge(p, [action("ADANIENT", "2025-11-17", "rights", 3, 25, 1800.0, 1.0)])
    assert dec.applied and status == "unverified_partly_paid" and "an12112025.txt" in detail


def test_praxis_2023_terp_lies_inside_the_day_but_the_close_disagrees():
    # Rights 13:20 at Rs 10 (FV 5 + premium 5), record date 30-May-2023 (An240523). The stock
    # fell 28% that day: TERP 15.67 is between the open 17.75 and the close 13.90.
    p = prices("PRAXIS", [("2023-05-29", 20.0, 19.35, 20.0), ("2023-05-30", 17.75, 13.9, 19.35)])
    ((dec, status, _),) = judge(p, [action("PRAXIS", "2023-05-30", "rights", 13, 20, 10.0, 5.0)])
    assert dec.price_ratio == pytest.approx(1.2351, abs=1e-4)
    assert dec.agrees_with_prices is False and status == "unverified_price_disagrees"


def test_gangaforge_rights_market_did_not_move_by_terp():
    # Rights 3:2 at 1.63; MCAP issue size rose 2.5x (134,802,230 -> 337,005,575) on the
    # ex-date, confirming the ratio, but the price moved only 1.05x.
    p = prices("GANGAFORGE", [("2026-07-01", 2.49, 2.48, 2.45), ("2026-07-02", 2.33, 2.36, 2.48)])
    ((dec, status, _),) = judge(p, [action("GANGAFORGE", "2026-07-02", "rights", 3, 2, 1.63, 1.0)])
    assert dec.price_ratio == pytest.approx(1.2589, abs=1e-4)
    assert status == "unverified_price_disagrees" and restricts(status, "total")


def test_rights_at_or_above_market_need_no_adjustment():
    p = prices("5PAISA", [("2026-03-16", 290.0, 292.55, 291.0), ("2026-03-17", 293.0, 295.0, 292.55)])
    ((dec, status, _),) = judge(p, [action("5PAISA", "2026-03-17", "rights", 1, 2, 300.0, 10.0)])
    assert not dec.applied and status == "no_value_not_adjusted" and not restricts(status, "total")


def test_praxis_2026_issue_price_cannot_be_below_face_value():
    p = prices("PRAXIS", [("2026-11-17", 4.86, 4.93, 5.01), ("2026-11-18", 4.93, 4.69, 4.93)])
    ((dec, status, detail),) = judge(p, [action("PRAXIS", "2026-11-18", "rights", 5, 9, None, 5.0, "needs_review")])
    assert not dec.applied and status == "no_value_not_adjusted" and "s.53" in detail


def test_quint_preference_and_warrant_rights_stay_unresolved_and_restrict():
    p = prices("QUINT", [("2026-08-24", 40.0, 40.51, 40.0), ("2026-08-25", 42.8, 42.0, 40.51)])
    ((dec, status, _),) = judge(p, [action("QUINT", "2026-08-25", "rights", fv=10.0, status="needs_review")])
    assert not dec.applied and status == "unresolved_not_applied" and restricts(status, "split")


def test_reliance_demerger_verified_by_jiofin_listing_price():
    p = prices("RELIANCE", [("2023-07-19", 2830.0, 2841.85, 2820.45), ("2023-07-20", 2580.0, 2619.85, 2841.85)])
    ((dec, status, detail),) = judge(p, [action("RELIANCE", "2023-07-20", "demerger", status="needs_review")],
                                     listing={"JIOFIN": 262.0}.get)
    assert dec.method == "demerger_spos" and dec.price_ratio == pytest.approx(2841.85 / 2580.0)
    assert status == "verified_by_listing_price" and "+0.1%" in detail


@pytest.mark.parametrize("sym, ex, rows, spun, listed, diff", [
    ("ITC", "2025-01-06", [("2025-01-03", 490.25, 481.6, 489.05), ("2025-01-06", 455.6, 442.65, 481.6)],
     "ITCHOTELS", 180.0, "-30.8%"),
    ("TATAMOTORS", "2025-10-14", [("2025-10-13", 679.0, 660.75, 678.95), ("2025-10-14", 400.0, 395.45, 660.75)],
     "TMCV", 335.0, "+28.5%"),
    ("HINDUNILVR", "2025-12-05", [("2025-12-04", 2440.0, 2462.2, 2448.0), ("2025-12-05", 2422.0, 2338.6, 2462.2)],
     "KWIL", 29.8, "-25.9%"),
])
def test_nifty50_demergers_whose_listing_disagrees_stay_unverified(sym, ex, rows, spun, listed, diff):
    ((_, status, detail),) = judge(prices(sym, rows), [action(sym, ex, "demerger", status="needs_review")],
                                   listing={spun: listed}.get)
    assert status == "unverified_listing_disagrees" and diff in detail and restricts(status, "split")
    assert abs(float(diff.rstrip("%")) / 100) > DEMERGER_LISTING_TOLERANCE


def test_demerger_without_entitlement_evidence_is_method_only():
    p = prices("AJMERA", [("2025-03-20", 100.0, 100.0, 100.0), ("2025-03-21", 90.0, 91.0, 100.0)])
    ((_, status, _),) = judge(p, [action("AJMERA", "2025-03-21", "demerger", status="needs_review")],
                              listing=lambda s: 50.0)
    assert status == "unverified_method_only" and status not in VERIFIED


def test_bajfinance_split_and_bonus_are_judged_together():
    # FV split 2:1 and bonus 4:1 on 2025-06-16: combined 10x; the close moved 9331 -> 938.
    p = prices("BAJFINANCE", [("2025-06-13", 9150.0, 9331.0, 9368.5), ("2025-06-16", 956.0, 938.0, 9331.0)])
    acts = pd.DataFrame([dict(action("BAJFINANCE", "2025-06-16", "split"), price_ratio=2.0),
                         dict(action("BAJFINANCE", "2025-06-16", "bonus"), price_ratio=5.0)])
    pairs = list(zip(share_count_decisions(p, acts), (r for _, r in acts.iterrows())))
    split = next(d for d, _ in pairs if d.action_type == "split")
    assert split.agrees_with_prices is False  # 2x alone cannot match the 9.95x move
    joint = _judge_same_session_together(p, pairs)
    assert all(d.agrees_with_prices is True for d, _ in joint)
    assert {classify(d, a)[0] for d, a in joint} == {"verified_parsed"}


class _NoEvidence:
    def __init__(self):
        self.announcements: dict = {}
        self.entitlements: dict = {}

    @staticmethod
    def listing_open(_):
        return None


def test_withdrawn_listings_replaced_by_later_ones_restrict_nothing():
    # TRENT 2026-06-12: Rs 6 listed (Bc, 29-May), then Rs 4 (Bc, 11-Jun; the export agrees).
    trent = prices("TRENT", [("2026-06-11", 2748.0, 2710.9, 2754.7), ("2026-06-12", 2758.0, 2755.3, 2710.9)])
    acts = pd.DataFrame([dict(action("TRENT", "2026-06-12", "dividend", cash=6.0, status="needs_review",
                                     known="2026-05-29")),
                         dict(action("TRENT", "2026-06-12", "dividend", cash=4.0, known="2026-06-11"))])
    ev = classify_events(trent, acts, _NoEvidence())
    assert ev["status"].tolist() == ["superseded_by_later_listing"]
    # SKIPPER 2024-01-12: rights 1:10 at 195 (Bc, 9-Jan), then at 194 (Bc, 11-Jan).
    skipper = prices("SKIPPER", [("2024-01-11", 257.95, 259.85, 256.05), ("2024-01-12", 253.0, 260.55, 259.85)])
    acts = pd.DataFrame([dict(action("SKIPPER", "2024-01-12", "rights", 1, 10, 195.0, 1.0, "needs_review",
                                     "2024-01-09")),
                         dict(action("SKIPPER", "2024-01-12", "rights", 1, 10, 194.0, 1.0, known="2024-01-11"))])
    ev = classify_events(skipper, acts, _NoEvidence()).set_index("parse_status")
    assert ev.loc["needs_review", "status"] == "superseded_by_later_listing"
    assert ev.loc["parsed", "status"] == "unverified_not_checkable" and bool(ev.loc["parsed", "applied"])


def test_restriction_rules():
    assert spans(date(2024, 1, 1), date(2024, 12, 31), date(2024, 6, 3))
    assert not spans(date(2024, 6, 3), date(2024, 12, 31), date(2024, 6, 3))  # all prices on/after it
    assert not spans(date(2024, 1, 1), date(2024, 6, 2), date(2024, 6, 3))
    assert restricts("unresolved_dividend", "total") and not restricts("unresolved_dividend", "split")
    assert not restricts("unverified_not_checkable", "none")
    assert not restricts("verified_by_announcement", "total")
