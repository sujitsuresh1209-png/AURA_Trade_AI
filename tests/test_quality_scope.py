"""Scope and nature classification of quality issues (synthetic data only).

The classification must never remove an issue, change a severity or the raw verdict, and
must keep a genuine unrecorded action inside the universe blocking."""
from datetime import date

import pandas as pd
import pytest

from aura.data import quality_scope as qs
from aura.data.validation import check_unexplained_price_jumps

D1, D2, D3 = date(2020, 3, 5), date(2020, 3, 6), date(2020, 3, 9)
MEMBERS = {D1: {"AAA", "BBB"}, D2: {"AAA", "BBB"}, D3: {"AAA", "CCC"}}
UNIVERSE = {"AAA", "BBB", "CCC"}


def members_on(d):
    return MEMBERS.get(d, set())


def issue(check, sev, d, sym, detail="x"):
    return {"check": check, "severity": sev, "trade_date": d, "symbol": sym, "detail": detail}


def drop(c, p):
    return f"close {c:g} vs previous close {p:g} ({p / c:.3g}x) with no recorded split/bonus/demerger"


def actions(rows):
    return pd.DataFrame(rows, columns=["symbol", "ex_date", "action_type", "parse_status", "purpose_raw"])


def ann(rows):
    return pd.DataFrame(rows, columns=qs.ANNOTATION_COLUMNS)


def run(issues, annotations=None, acts=None, start=D1, end=D3):
    df = pd.DataFrame(issues)
    out, problems = qs.classify(df, members_on, UNIVERSE, annotations, acts, start, end)
    return out, problems, qs.scoped_summary(out, problems)


def test_scope_labels():
    out, _, _ = run([issue("probable_unrecorded_action", "error", D2, "AAA", drop(50, 100)),
                     issue("probable_unrecorded_action", "error", D2, "CCC", drop(50, 100)),
                     issue("probable_unrecorded_action", "error", D2, "ZZZ", drop(50, 100)),
                     issue("daily_row_count", "warning", D2, None)])
    assert list(out["scope"]) == ["member_on_date", "universe_security_other_date", "outside_universe", "market_wide"]


def test_nothing_removed_and_raw_verdict_unchanged():
    issues = [issue("probable_unrecorded_action", "error", D2, "ZZZ", drop(50, 100)),
              issue("extreme_move", "warning", D2, "AAA"), issue("missing_days", "info", D2, "AAA")]
    out, _, s = run(issues)
    assert len(out) == 3 and list(out["severity"]) == ["error", "warning", "info"]
    assert s["raw_result"] == "FAILED" and s["errors"] == 1
    # an error outside the universe does not block the universe result, but stays counted
    assert s["universe_result"] == "CLEAN" and s["errors_by_scope"] == {"outside_universe": 1}


def test_unannotated_universe_error_blocks_and_annotation_clears_only_that_error():
    issues = [issue("probable_unrecorded_action", "error", D2, "AAA", drop(16, 37)),
              issue("probable_unrecorded_action", "error", D2, "BBB", drop(50, 100))]
    _, _, s = run(issues)
    assert s["universe_result"] == "NOT CLEAN" and s["universe_blocking_errors"] == 2
    a = ann([["AAA", D2, "probable_unrecorded_action", "official announcement", "moratorium"]])
    out, _, s = run(issues, a)
    assert out.loc[out.symbol == "AAA", "nature"].item() == "genuine_market_event"
    assert "official announcement" in out.loc[out.symbol == "AAA", "basis"].item()
    assert s["universe_blocking_errors"] == 1 and s["universe_result"] == "NOT CLEAN"
    assert s["raw_result"] == "FAILED" and s["errors"] == 2


def test_genuine_unrecorded_split_in_universe_is_still_detected():
    # a 2:1 split missing from every source: the classic case the check exists for
    out, _, s = run([issue("probable_unrecorded_action", "error", D2, "AAA", drop(500, 1000))])
    assert out["nature"].item() == "data_quality" and out["basis"].item() == "unexplained"
    assert s["universe_result"] == "NOT CLEAN"


@pytest.mark.parametrize(("c", "p", "tick"), [(0.05, 0.10, True), (0.05, 0.15, False), (0.10, 0.20, False),
                                             (1.0, 2.0, False), (5.0, 10.0, False)])
def test_minimum_tick_move(c, p, tick):
    assert qs.is_minimum_tick_move(drop(c, p)) is tick


def test_tick_move_is_labelled_but_never_clears_a_universe_error():
    out, _, s = run([issue("probable_unrecorded_action", "error", D2, "AAA", drop(0.05, 0.10)),
                     issue("probable_unrecorded_action", "error", D2, "ZZZ", drop(0.05, 0.10))])
    assert set(out["nature"]) == {"minimum_tick_move"}
    assert s["universe_blocking_errors"] == 1 and s["universe_result"] == "NOT CLEAN"


def test_recorded_unusable_action_is_an_unresolved_corporate_action():
    acts = actions([["ETF1", D2, "other", "needs_review", "FVSPLTFRM RS 100 TO RE 1"],
                    ["DIVCO", D2, "dividend", "needs_review", "INTERIM DIVIDEND"],
                    ["FAR", date(2020, 4, 20), "other", "needs_review", "SCHEME OF ARRANGEMENT"]])
    out, _, _ = run([issue("probable_unrecorded_action", "error", D2, "ETF1", drop(1, 100)),
                     issue("probable_unrecorded_action", "error", D2, "DIVCO", drop(50, 100)),
                     issue("probable_unrecorded_action", "error", D2, "FAR", drop(50, 100))], acts=acts)
    nat = dict(zip(out.symbol, out.nature))
    assert nat == {"ETF1": "unresolved_corporate_action", "DIVCO": "data_quality", "FAR": "data_quality"}
    assert "FVSPLTFRM" in out.loc[out.symbol == "ETF1", "basis"].item()


def test_annotation_conflicting_with_recorded_action_is_refused():
    acts = actions([["AAA", D2, "split", "needs_review", "FV SPLT"]])
    a = ann([["AAA", D2, "probable_unrecorded_action", "news", "market move"]])
    out, problems, s = run([issue("probable_unrecorded_action", "error", D2, "AAA", drop(50, 100))], a, acts)
    assert out["nature"].item() == "unresolved_corporate_action"
    assert problems and "conflicts" in problems[0] and s["universe_result"] == "NOT CLEAN"


def test_stale_annotation_in_range_is_reported_and_out_of_range_ignored():
    a = ann([["AAA", D2, "probable_unrecorded_action", "src", "why"],
             ["AAA", date(2024, 1, 2), "probable_unrecorded_action", "src", "why"]])
    _, problems, s = run([issue("extreme_move", "warning", D2, "AAA")], a)
    assert len(problems) == 1 and "2020-03-06" in problems[0] and s["universe_result"] == "NOT CLEAN"


def test_corporate_action_checks_are_unresolved_actions():
    out, _, _ = run([issue(c, "warning", D2, "AAA") for c in sorted(qs.CORPORATE_ACTION_CHECKS)])
    assert set(out["nature"]) == {"unresolved_corporate_action"}


def test_annotation_file_validation(tmp_path):
    p = tmp_path / "a.csv"
    p.write_text("symbol,trade_date,check,source,reason\nAAA,2020-03-06,duplicate_row,src,why\n")
    with pytest.raises(ValueError, match="only"):
        qs.read_annotations(p)
    p.write_text("symbol,trade_date,check,source,reason\nAAA,2020-03-06,probable_unrecorded_action,,why\n")
    with pytest.raises(ValueError, match="source"):
        qs.read_annotations(p)
    p.write_text("symbol,trade_date,check,source,reason\n" + "AAA,2020-03-06,extreme_move,s,w\n" * 2)
    with pytest.raises(ValueError, match="duplicate"):
        qs.read_annotations(p)
    p.write_text("symbol,trade_date,check,source\nAAA,2020-03-06,extreme_move,s\n")
    with pytest.raises(ValueError, match="missing"):
        qs.read_annotations(p)
    assert qs.read_annotations(None).empty


def test_committed_annotation_file_is_valid_and_sourced():
    a = qs.read_annotations(qs.Path("reference/genuine_market_events.csv"))
    assert len(a) >= 1 and (a["source"].str.len() > 20).all()


def test_classifier_reads_the_real_check_output_format():
    # end to end with the actual check: a sub-rupee one-tick fall and a 2x fall, no actions
    df = pd.DataFrame({"trade_date": [D1, D2, D1, D2], "symbol": ["PENNY", "PENNY", "AAA", "AAA"],
                       "series": ["BE", "BE", "EQ", "EQ"], "close": [0.10, 0.05, 1000.0, 500.0],
                       "prev_close": [0.10, 0.10, 1000.0, 1000.0]})
    found = check_unexplained_price_jumps(df, actions([]), {})
    assert {i.symbol for i in found} == {"PENNY", "AAA"}
    issues = pd.DataFrame([{"check": i.check, "severity": i.severity, "trade_date": i.trade_date,
                            "symbol": i.symbol, "detail": i.detail} for i in found])
    out, _ = qs.classify(issues, members_on, UNIVERSE, None, actions([]), D1, D3)
    nat = dict(zip(out.symbol, out.nature))
    assert nat == {"PENNY": "minimum_tick_move", "AAA": "data_quality"}
