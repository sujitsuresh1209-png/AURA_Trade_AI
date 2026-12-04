"""End-to-end adjustment: Bc listings -> resolved actions -> adjusted prices.

Prices and action wording are copied from real NSE bhavcopies and Bc files (dates given);
where a case is constructed by hand it says so."""
from datetime import date

import pandas as pd
import pytest

from aura.data.adjust import adjust_prices, dedupe_across_sources
from aura.data.corporate_actions import to_frame
from aura.data.nse_pr import resolve_actions

D = date.fromisoformat


def px(rows):
    df = pd.DataFrame(rows, columns=["trade_date", "open", "high", "low", "close", "prev_close", "volume"])
    df["trade_date"] = df["trade_date"].map(D)
    return df


def bc(rows):
    return pd.DataFrame(rows, columns=["SERIES", "SYMBOL", "RECORD_DT", "EX_DT", "PURPOSE"])


# CGCL, EQ, bhavcopies 2024-03-01..06: split 2 -> 1 and bonus 1:1, both ex 2024-03-05.
CGCL = px([
    ("2024-03-01", 972.90, 994.55, 967.55, 989.65, 964.80, 180881),
    ("2024-03-02", 997.45, 1010.00, 968.05, 979.45, 989.65, 103440),
    ("2024-03-04", 985.00, 993.95, 960.00, 964.15, 979.45, 182634),
    ("2024-03-05", 256.00, 289.25, 256.00, 289.25, 964.15, 2707312),
    ("2024-03-06", 280.00, 282.70, 245.00, 248.40, 289.25, 3797289),
])
CGCL_BC = bc([("EQ", "CGCL", "05/03/2024", "05/03/2024", "BONUS 1:1"),
              ("EQ", "CGCL", "05/03/2024", "05/03/2024", "FV SPLT FRM RS 2 TO RE 1")])

# HDFCBANK, EQ, 2024-05-08..10: "DIV - RS 19.50 PER SH", ex 2024-05-10.
HDFCBANK = px([
    ("2024-05-08", 1495.95, 1496.95, 1480.35, 1482.65, 1506.15, 20843931),
    ("2024-05-09", 1474.95, 1486.75, 1445.30, 1447.50, 1482.65, 23140639),
    ("2024-05-10", 1439.00, 1451.95, 1426.80, 1437.90, 1447.50, 13638304),
])
HDFCBANK_BC = bc([("EQ", "HDFCBANK", "10/05/2024", "10/05/2024", "DIV - RS 19.50 PER SH")])

# ADROITINFO, BE, 2024-01-16..20: "RIGHTS 3:2 @ PRM RS 5/-", face value 10, ex 2024-01-19.
ADROIT = px([
    ("2024-01-16", 28.80, 28.80, 28.20, 28.55, 27.45, 231114),
    ("2024-01-17", 29.10, 29.95, 28.95, 29.95, 28.55, 422247),
    ("2024-01-18", 29.35, 29.45, 29.35, 29.45, 29.95, 271729),
    ("2024-01-19", 20.40, 20.65, 20.40, 20.65, 29.45, 103064),
    ("2024-01-20", 20.25, 20.25, 20.25, 20.25, 20.65, 40434),
])
ADROIT_BC = bc([("BE", "ADROITINFO", "19/01/2024", "19/01/2024", "RIGHTS 3:2 @ PRM RS 5/-")])


def actions(files, face_values=None):
    return to_frame(resolve_actions(files, face_values=face_values))


def test_raw_prices_are_never_modified():
    raw = CGCL.copy(deep=True)
    out = adjust_prices(CGCL, actions([(D("2024-03-04"), CGCL_BC)]), mode="total")
    pd.testing.assert_frame_equal(CGCL, raw)
    pd.testing.assert_frame_equal(out[raw.columns], raw)  # raw columns kept as they were


def test_split_and_bonus_on_one_ex_date_are_combined_once():
    acts = actions([(D("2024-03-04"), CGCL_BC)])
    assert sorted(acts["action_type"]) == ["bonus", "split"]
    out = adjust_prices(CGCL, acts, mode="split")
    # x2 split times x2 bonus = 4: every session before 2024-03-05 divided by 4.
    assert out["adj_factor"].tolist() == [0.25, 0.25, 0.25, 1.0, 1.0]
    assert out.loc[2, "adj_close"] == pytest.approx(964.15 / 4)
    assert out.loc[0, "adj_volume"] == pytest.approx(180881 * 4)
    # Adjusted series is continuous across the ex-date (move -> 241.04 to 289.25, +20%,
    # the stock's real ex-day rally), not the raw 70% fall.
    assert out.loc[3, "adj_close"] / out.loc[2, "adj_close"] == pytest.approx(289.25 / 241.0375)


def test_split_alone_and_bonus_alone():
    split_only = actions([(D("2024-03-04"), CGCL_BC.iloc[[1]])])
    bonus_only = actions([(D("2024-03-04"), CGCL_BC.iloc[[0]])])
    # Applying only one of the two would leave a 2x gap; assert_unadjusted accepts it as a
    # raw jump, and the factor is exactly that action's ratio.
    assert adjust_prices(CGCL, split_only)["adj_factor"].iloc[0] == 0.5
    assert adjust_prices(CGCL, bonus_only)["adj_factor"].iloc[0] == 0.5


def test_dividend_total_return_factor():
    acts = actions([(D("2024-05-08"), HDFCBANK_BC)])
    split = adjust_prices(HDFCBANK, acts, mode="split")
    total = adjust_prices(HDFCBANK, acts, mode="total")
    assert split["adj_factor"].tolist() == [1.0, 1.0, 1.0]  # dividends only in total mode
    f = 1 - 19.50 / 1447.50  # 0.986528
    assert total["adj_factor"].tolist() == pytest.approx([f, f, 1.0])
    assert total.loc[1, "adj_close"] == pytest.approx(1447.50 - 19.50)


def test_rights_terp_factor():
    acts = actions([(D("2024-01-17"), ADROIT_BC)], face_values={"ADROITINFO": 10.0})
    (r,) = acts.itertuples()
    assert (r.ratio_num, r.ratio_den, r.cash_amount) == (3, 2, 15.0)  # issue price = FV 10 + premium 5
    out = adjust_prices(ADROIT, acts)
    terp = (29.45 * 2 + 15.0 * 3) / 5  # 20.78
    assert out["adj_factor"].iloc[0] == pytest.approx(terp / 29.45)
    assert out["adj_factor"].iloc[3:].tolist() == [1.0, 1.0]


def test_rights_without_face_value_is_not_guessed():
    acts = actions([(D("2024-01-17"), ADROIT_BC)], face_values={})
    assert acts["parse_status"].tolist() == ["needs_review"]


def test_demerger_uses_special_pre_open_price():
    # RELIANCE / Jio Financial, ex 2023-07-20: prev close 2,841.85, SPOS price 2,580.00.
    prices = px([("2023-07-19", 2830.00, 2856.00, 2797.00, 2841.85, 2820.45, 18054869),
                 ("2023-07-20", 2580.00, 2630.95, 2580.00, 2619.85, 2841.85, 19358812)])
    acts = to_frame(resolve_actions([(D("2023-07-18"), bc([("EQ", "RELIANCE", "20/07/2023", "20/07/2023",
                                                           "DEMERGER")]))]))
    assert acts["action_type"].tolist() == ["demerger"]
    out = adjust_prices(prices, acts)
    assert out["adj_factor"].iloc[0] == pytest.approx(2580.00 / 2841.85)


def test_revised_ex_date_gives_one_adjustment():
    # HAL split 10 -> 5: listed for ex 29/09/2023, later files say 28/09/2023 (real revision,
    # real purpose text; the file dates here are illustrative).
    p = "FV SPLT FRM RS 10 TO RS 5"
    files = [(D("2023-09-20"), bc([("EQ", "HAL", "29/09/2023", "29/09/2023", p)])),
             (D("2023-09-25"), bc([("EQ", "HAL", "29/09/2023", "28/09/2023", p)]))]
    acts = actions(files)
    assert acts[["ex_date", "action_type"]].values.tolist() == [[D("2023-09-28"), "split"]]
    # Constructed prices: the 2x move is on 28/09.
    prices = px([("2023-09-27", 4100, 4100, 4100, 4100, 4100, 1), ("2023-09-28", 2050, 2050, 2050, 2050, 4100, 1),
                 ("2023-09-29", 2060, 2060, 2060, 2060, 2050, 1)])
    assert adjust_prices(prices, acts)["adj_factor"].tolist() == [0.5, 1.0, 1.0]


def test_withdrawn_listing_is_not_applied():
    # Listed in one file, gone from the next file before its ex-date, never relisted.
    files = [(D("2024-03-01"), bc([("EQ", "X", "08/03/2024", "08/03/2024", "BONUS 1:1")])),
             (D("2024-03-04"), bc([]))]
    acts = actions(files)
    assert acts["parse_status"].tolist() == ["needs_review"]
    # Constructed prices with no move on 08/03: nothing is applied.
    prices = px([("2024-03-07", 100, 100, 100, 100, 100, 1), ("2024-03-08", 101, 101, 101, 101, 100, 1)])
    assert adjust_prices(prices, acts)["adj_factor"].tolist() == [1.0, 1.0]


def test_superseded_listing_with_new_record_date_gives_one_adjustment():
    # Pattern of POWERMECH 2024: bonus first listed for one record date, then relisted for another.
    files = [(D("2024-03-01"), bc([("EQ", "X", "08/03/2024", "08/03/2024", "BONUS 1:1")])),
             (D("2024-03-04"), bc([("EQ", "X", "12/03/2024", "12/03/2024", "BONUS 1:1")]))]
    acts = actions(files)
    assert acts[["ex_date", "parse_status"]].values.tolist() == [[D("2024-03-12"), "parsed"]]


def test_same_event_from_two_sources_is_applied_once():
    bc_acts = actions([(D("2024-03-04"), CGCL_BC)])
    mcap = bc_acts[bc_acts["action_type"] == "split"].assign(source="nse_mcap", purpose_raw="MCAP fv 2 -> 1")
    both = pd.concat([bc_acts, mcap], ignore_index=True)
    assert len(dedupe_across_sources(both)) == 2
    assert adjust_prices(CGCL, both)["adj_factor"].iloc[0] == 0.25  # not 0.125


def test_withdrawn_dividend_is_not_applied_in_total_return():
    files = [(D("2024-05-06"), HDFCBANK_BC), (D("2024-05-08"), bc([]))]  # withdrawn before ex-date
    acts = actions(files)
    assert acts["parse_status"].tolist() == ["needs_review"]
    total = adjust_prices(HDFCBANK, acts, mode="total")
    assert total["adj_factor"].tolist() == [1.0, 1.0, 1.0]


def test_rights_without_market_move_is_applied_not_refused():
    # GANGAFORGE (real): "RIGHTS 3:2 @PRM RE 0.63", face value 1, ex 2026-07-02; close 2.48 -> 2.36.
    prices = px([("2026-07-01", 2.49, 2.68, 2.40, 2.48, 2.45, 1), ("2026-07-02", 2.33, 2.36, 2.32, 2.36, 2.48, 1)])
    acts = to_frame(resolve_actions([(D("2026-06-29"), bc([("EQ", "GANGAFORGE", "02/07/2026", "02/07/2026",
                                                           "RIGHTS 3:2 @PRM RE 0.63")]))], face_values={"GANGAFORGE": 1.0}))
    out = adjust_prices(prices, acts)
    terp = (2.48 * 2 + 1.63 * 3) / 5
    assert out["adj_factor"].iloc[0] == pytest.approx(terp / 2.48)
    # A split with no jump still means the input was already adjusted.
    from aura.data.adjust import AlreadyAdjustedError
    split = acts.assign(action_type="split", price_ratio=2.0)
    with pytest.raises(AlreadyAdjustedError):
        adjust_prices(prices, split)
