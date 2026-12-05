"""The committed list of price discontinuities that have no valid adjustment, and the rule
that enforces it (reference/price_discontinuities.csv)."""
from datetime import date

import pytest

from aura.data.discontinuities import (
    DEFAULT_PATH,
    KINDS,
    crossing,
    read_discontinuities,
)
from aura.data.validation import Issue
from aura.pipeline import annotate_discontinuities


def test_committed_list_is_valid_and_evidenced():
    discs = read_discontinuities(DEFAULT_PATH)
    assert {d.kind for d in discs} <= set(KINDS)
    by = {(d.symbol, d.first_after): d for d in discs}
    # Cases investigated against genuine NSE files (docs/PHASE1_VERIFICATION.md).
    assert by[("BESTAGRO", date(2024, 4, 10))].kind == "unexplained_suspension_jump"
    assert by[("GRAUWEIL", date(2026, 4, 20))].last_before == date(2023, 10, 25)
    assert by[("LANCER", date(2026, 8, 17))].last_before == date(2023, 4, 28)
    assert by[("UEL", date(2024, 5, 27))].kind == "unvalued_demerger"
    for sym in ("SUMEETINDS", "EASTSILK", "BURNPUR", "MBECL", "MELSTAR"):
        assert any(d.symbol == sym and d.kind == "capital_reduction" for d in discs), sym
    assert by[("UEL", date(2024, 4, 16))].symbol_before == "UJAAS"
    assert all(len(d.evidence) > 80 for d in discs)


def test_crossing_follows_both_symbols_and_needs_both_sides():
    discs = read_discontinuities(DEFAULT_PATH)
    assert [d.symbol for d in crossing(discs, ["UJAAS"], date(2023, 1, 2), date(2024, 12, 31))
            if d.kind == "capital_reduction"] == ["UEL"]
    assert not crossing(discs, ["BESTAGRO"], date(2024, 4, 10), date(2026, 12, 3))
    assert not crossing(discs, ["BESTAGRO"], date(2023, 1, 2), date(2023, 7, 26))


@pytest.mark.parametrize("row, message", [
    ("X,,2024-01-02,2024-01-01,capital_reduction,ev", "must follow"),
    ("X,,2024-01-01,2024-01-02,price_glitch,ev", "not one of"),
    ("X,,2024-01-01,2024-01-02,capital_reduction,", "evidence is required"),
])
def test_bad_rows_are_refused(tmp_path, row, message):
    p = tmp_path / "d.csv"
    p.write_text("symbol,symbol_before,last_session_before,first_session_after,kind,evidence\n" + row + "\n")
    with pytest.raises(ValueError, match=message):
        read_discontinuities(p)


def test_quality_errors_are_annotated_not_removed():
    issues = [Issue("probable_unrecorded_action", "error", date(2026, 8, 17), "LANCER", "close 11.07 vs 149.7"),
              Issue("extreme_move", "warning", date(2026, 8, 18), "LANCER", "x")]
    out = annotate_discontinuities(issues)
    assert [i.severity for i in out] == ["error", "warning"]
    assert "price_discontinuities.csv" in out[0].detail and out[1].detail == "x"
