# Phase 2 report: backtester, Indian cost model, first XGBoost model

Scope: the NIFTY 50 research universe and the six accepted ranges only, under the
restricted Phase 1 approval. There is no live or paper trading and no broker connection.
Phase 3 has not started.

> **Phase 2.1 note (2026-12-05).** Sections 1–14 are the original Phase 2 report and its
> results (commit 3e587cf, report c562dc0), preserved unchanged. Section 15 records the
> later cost-model and accounting audit, the corrections it made, and a separately
> labelled **diagnostic** re-run. That re-run is not an independent validation: range 6
> had already been observed.

Every statement is labelled:
- **[fact]**: verified from data or a primary document;
- **[assumption]**: an experimental choice, stated and fixed in advance;
- **[estimate]**: a model output;
- **[measured]**: an actual backtest result on the genuine NSE data.

## 1. Backtester architecture

```
load_backtest_data (Phase 1 gate)
  └─ BacktestData: members, total-adjusted prices, tradable flags, NIFTY 50 levels
       └─ backtesting.engine.Engine.run(data, strategy)
            ├─ MarketData        wide session x security panels (never given to strategies)
            ├─ Context           a strategy's view: data up to the current close only
            ├─ execution         next-open fills, slippage, stop and gap rules
            ├─ costs.CostModel   itemised Indian delivery charges per fill
            ├─ portfolio         cash, positions (in adjusted units), P&L
            └─ results / metrics equity curve, fills, rejections, trades, statistics
experiments.walk_forward  runs every strategy on every range separately (net, gross, sensitivity)
models                    features, targets, XGBoost selection, prediction metrics
strategies                cash, equal weight, rule-based swing, XGBoost
```

The simulation is daily and event-driven. On each session T, in order:
1. orders decided at the previous close fill at T's open, sells first, then buys;
2. stops are checked against T's bar;
3. positions are valued at the close;
4. scheduled exits are placed;
5. the strategy decides on data up to T's close.

On the last session every position is sold at the close, with costs, so each range ends in
cash. **[fact]** (engine code, `tests/test_backtest_engine.py`).

## 2. Data access and eligibility enforcement

- **[fact]** The engine accepts only a `BacktestData`, and package code can get one only
  from `load_backtest_data`. That function runs the Phase 1 gate (membership, price coverage,
  discontinuities, unverified events) and refuses raw prices. Phase 2 adds one more refusal:
  a range with any session missing its official NIFTY 50 level.
- **[fact]** `tests/test_backtest_gate_architecture.py` fails if package code reads price or
  index rows outside a reviewed list of functions, or passes a diagnostic override. It also
  fails if the `backtesting`, `strategies`, `models`, `experiments` or `costs` packages
  import any database, pipeline or data module.
- **[fact]** The experiment configuration accepts only the six accepted ranges and the
  NIFTY 50 index (`aura.experiments.configuration`). A range crossing GRASIM, ITC,
  TATAMOTORS, ADANIENT or HINDUNILVR still raises before any data reaches the engine
  (`tests/test_real_phase2.py`, `tests/test_real_backtest_gate.py`).
- **[fact]** Not-yet-listed members (JIOFIN, ITCHOTELS, TMCV, KWIL) have no price before
  listing. A buy for one is rejected as `not_tradable`.
- **[fact]** A held security whose membership ends inside the range is sold at the open of
  its last member session, because its data ends there. Buys on that session are rejected
  (`leaves_index`).

NIFTY 50 levels come from NSE's official daily `ind_close_all_DDMMYYYY.csv` files
(`aura ingest index-levels`). Two checks apply:
- **Date check.** Each file's date must match the session. Three NSE files (2023-04-06,
  2023-04-10, 2023-04-11) write their date month-first. Each is accepted only through
  `reference/index_file_exceptions.csv`, which names the exact string written, after its
  values were confirmed to chain with the neighbouring files.
- **Row check.** A row whose high and low don't contain its open and close is excluded and
  listed, and the rest of the file is kept.
- **Continuity check.** Each close minus the previous close must equal the published points
  change.

**[measured]** Result of `aura ingest index-levels --start 2023-01-02 --end 2026-12-03`:
- all 972 sessions of the six ranges are loaded: 125,329 index rows, with no missing or
  invalid file;
- five rows were excluded, all "Nifty50 USD" in 2026 files. Their high/low are
  inconsistent; the NIFTY 50 rows of those files are consistent;
- the continuity check found one NIFTY 50 break, on 2023-03-13. NSE's published points
  change for that day (−435.30) is measured from 2023-03-09, not from the previous
  session. The close itself is confirmed by the 2023-03-14 file. The break is documented in
  `reference/index_points_change_exceptions.csv`, not suppressed.

The gateway raises `IndexLevelCoverageError` if any session in a range lacks a level.

## 3. Execution assumptions

| Assumption | Choice | Status |
|---|---|---|
| Decision time | Session T's close, using data up to T only | [fact: enforced by `Context`, tested] |
| Execution | Next session's open; never T's close | [fact: tested] |
| Slippage | Adverse, 10 bp per side on every fill (25 bp in sensitivity) | [assumption] |
| Order size | Whole shares on buys. A buy is reduced to fit the 10% / 60% limits and cash after costs, or rejected with a reason | [fact: tested] |
| Stops | Checked on every session held, including the entry session. Gap at or below the stop: fill at the open. Low reaches the stop: fill at the stop. Slippage applies | [assumption: conservative] |
| Rejections | Not tradable, not a member, leaves index, insufficient cash, position limit, exposure limit, below one share, duplicate, already held, not held (no short selling) | [fact: tested] |
| Holidays and special sessions | The engine steps through trading sessions only, including special weekend sessions | [fact: tested] |
| Missing price for a held stock | Valued at its last close; a sell is rejected and the position kept | [fact: tested] |
| Prices | Total-adjusted (splits, bonuses, dividends) for returns; raw prices for share counts and costs | [fact] |
| Dividends | Treated as reinvested in the stock at the ex-date, with no cost or tax | [assumption] |
| Settlement | Sale proceeds usable the same day; T+1 settlement not modelled | [assumption] |
| Range end | All positions sold at the last close with costs and slippage | [assumption: conservative] |
| Taxes | Capital-gains tax and TDS on dividends not modelled: all results are before tax | [assumption] |

## 4. Indian transaction-cost methodology and sources

Each cost component is computed separately for every fill (`aura.costs.india_equity`),
using the rate in force on the trade date (`reference/costs/statutory_rates.csv`) and
rounded to the paisa:
- brokerage;
- STT;
- NSE transaction charge;
- NSE IPFT contribution;
- SEBI fee;
- stamp duty (buy side only);
- DP charge (once per scrip per sell day);
- GST.

GST is charged on brokerage, exchange charge, IPFT, SEBI fee and DP charge, and never on
STT or stamp duty. A date the tables don't cover raises an error; no rate is assumed.

| Component | Rate (delivery) | Effective dates | Source | Status |
|---|---|---|---|---|
| STT | 0.1% buy and 0.1% sell | from 2013-06-01 | Finance (No. 2) Act 2004 s.98, as amended. Income Tax Department statement (Feb 2026) that the 2026 increase is F&O only | secondary |
| NSE transaction charge | ₹3.45 per lakh each side | 2021-01-01 to 2023-03-31 | NSE/FA/56129, "Existing" column (top slab) | **verified** |
| | ₹3.25 per lakh each side | 2023-04-01 to 2024-09-30 | NSE/FA/56129, "Revised" column (top slab) | **verified** |
| | ₹297 per crore each side | 2024-10-01 to 2026-02-28 | NSE/FA/73061, "Existing outflow" (uniform after SEBI circular of 1 Jul 2024; NSE/FA/64323) | **verified** |
| | ₹306.99 per crore each side | from 2026-03-01 | NSE/FA/73061, "Revised outflow" | **verified** |
| NSE IPFT contribution | ₹0.01 / ₹10 / ₹0.01 per crore each side | to 2023-03-31 / to 2026-02-28 / from 2026-03-01 | NSE press release of 24 Mar 2023; NSE/FA/73061 | **verified** (pass-through to clients assumed) |
| SEBI fee | ₹10 per crore each side | from 2021-04-01 | SEBI (Stock Brokers) Regulations Sch. V. The gazette text in NSE/FA/44514 shows the 50% cut ended 2021-03-31 | secondary (base rate) |
| Stamp duty | 0.015%, buy side only | from 2020-07-01 | Indian Stamp Act as amended by Finance Act 2019 (Ministry of Finance, 30 Jun 2020) | secondary |
| GST | 18% | from 2017-07-01 | CGST/IGST on brokerage and exchange/regulatory fees | secondary |
| Brokerage, `zerodha_retail` | ₹0 | | Zerodha's charges page, seen through search results only | unverified |
| DP charge, `zerodha_retail` | ₹13.5 + GST per scrip per sell day | | as above. The current page shows ₹13 + GST; the higher figure is used | unverified |
| Brokerage, `flat20` | 0.1%, capped at ₹20 per order | | sensitivity profile, not a broker's schedule | assumption |

Status meanings:
- **verified**: read in the primary document. The NSE circulars and the SEBI gazette text
  were downloaded from nsearchives.nseindia.com and read in this session.
- **secondary**: several secondary sources agree, but the primary document could not be
  read here. Income Tax Department, PIB and Zerodha pages could not be fetched: a network
  restriction first, then a refusal by the session's safety classifier.

Before 1 Oct 2024 the exchange charge depended on each broker's monthly volume. The model
uses the highest slab, so costs before that date are slightly overstated for clients of
large brokers (Zerodha passed on 0.00322% from April 2024). Every fill carries a
`rate_status` field listing its components that are not verified.

Worked example (**[fact]**, from `tests/test_costs.py`): ₹1,00,000 delivery buy on
2025-06-02 with `zerodha_retail`.

| Component | Charge |
|---|---|
| STT | ₹100.00 |
| Exchange | ₹2.97 |
| IPFT | ₹0.10 |
| SEBI | ₹0.10 |
| Stamp duty | ₹15.00 |
| GST | ₹0.57 |
| **Total** | **₹118.74** |

The matching sell costs ₹119.67: no stamp duty, but a ₹13.50 DP charge and its GST. A
round trip therefore costs about 0.24% before slippage, or about 0.44% with 10 bp
slippage on each side.

## 5. Benchmark methodology

| Benchmark | Definition | Return type |
|---|---|---|
| Cash | Initial capital held; no interest credited (no verified rate used) | n/a |
| NIFTY 50 index reference | Invest at the second session's open (the same timing as the strategies), value at each close. No costs, because an index is not directly tradable | **price return** (NSE's price index) |
| Equal weight, 100% | Every member with a price, equal target; rebalanced at the first session of each month; 20% band; same costs and timing as the strategies | **total return** (total-adjusted prices) |
| Equal weight, 60% | As above, capped at 60% invested: the same exposure cap as AURA's strategies | total return |
| Rule-based swing | Fixed transparent rules: trend, RSI 50–70, positive 5-session return, market filter. Risk-sized with a 2×ATR stop; exit below SMA10, after 10 sessions or at the stop | total return |

**[fact]** The NIFTY 50 Total Return Index is **not available**. It is published through
niftyindices.com, and automated access to that page was refused in this session. The
index reference is therefore a price-return benchmark. Over these ranges NIFTY 50
dividends were roughly 1–1.5% a year **[assumption, not measured]**, so it understates a
total-return benchmark by about that much. The equal-weight benchmarks are total return.

**[fact]** With ₹1,00,000, an equal-weight portfolio can't buy one share of the most
expensive members: about ₹2,000 per stock at 100%, ₹1,200 at 60%. Those buys are rejected
as `below_one_share` and reported. This is a real constraint of the capital level.

## 6. XGBoost features and target construction

Features (`aura.models.features`, 20 in total):
- 1/5/10/20-session returns;
- close relative to SMA10 and SMA20, and SMA10 relative to SMA20;
- RSI(14);
- MACD histogram divided by price;
- ATR(14) as a percentage;
- Bollinger %b and width (20);
- 10- and 20-session volatility;
- volume relative to its 20-session average, and the 5-session volume change;
- 10-session return relative to NIFTY 50;
- NIFTY 50 5-session return, and NIFTY 50 relative to its SMA20;
- breadth: the share of members above their SMA20.

Every feature is backward-looking and scale-free. It is computed within the range only, and
is NaN during warm-up. **[fact]** `tests/test_features_strategies.py` tests this by
truncation and by rescaling.

Target (`aura.models.targets`), for a decision at T's close:
- **Return.** `adj_open[T+1+5] / adj_open[T+1] − 1`. That is entry at the next open, five
  sessions held, exit at the open, matching the trading rule.
- **Early exit.** If the stock leaves the index first, the exit is at the open of its last
  member session, as in the engine. Such rows are kept, to avoid survivorship bias.
- **No label.** A row gets no label when the exit would fall after the range end, so no
  label crosses a range.
- **Label.** 1 if the return is above a **0.5% hurdle [assumption]**. The hurdle is the
  round-trip cost of about 0.44% from section 4, rounded up. It is fixed in advance, not
  tuned.

Trading rule (`strategies.xgboost_strategy`, fixed in advance):
- **Entry.** Each close, buy up to 3 non-held members with probability ≥ 0.5, best first.
- **Sizing.** The same risk sizing and 2×ATR stop as the swing baseline.
- **Exit.** At the open five sessions after entry, or at the stop.

## 7. Training and testing methodology

- **Chronological only.** No random split anywhere.
- **Walk-forward across ranges.** The model for range k is trained only on labelled rows
  of ranges 1..k−1. Range 1 has no earlier data, so no model is evaluated on it.
- **Model selection inside the training data.** The training sessions are split
  chronologically: the last 25% are used for validation. Six sessions are purged before
  validation starts, so overlapping 5-session labels can't leak into it. Eight fixed grid
  points (max depth {2, 3}, trees {100, 300}, min child weight {5, 20}, learning rate
  0.05) are scored by validation log-loss. The best is refitted on all training rows.
- **Determinism.** One thread, seed 0. **[fact]** Tests confirm identical models and
  identical backtest fingerprints across repeated runs.
- **No survivorship bias.** Training uses point-in-time members only, including those who
  later left the index.
- **Final untouched holdout.** Range 6 (2025-12-05 to 2026-12-03, 246 sessions) was run
  once, with `--holdout`, at commit 3e587cf, with no uncommitted changes under `src/` or
  `experiments/`. Nothing was changed afterwards.
- **Engine defect found during development and fixed before the holdout.** The first
  development run (ranges 1–5) showed impossible returns in range 3: about +6.8 million %
  for XGBoost. The cause was the sell path. It converted adjusted units back to shares by
  multiplying by raw/adjusted price instead of dividing. Any sale made before a later
  corporate action in the same range was therefore wrong; HDFCBANK's 2025 1:1 bonus made
  sales 4× too large. Every development result from that run was discarded.

  The fix (commit 3e587cf) changes no strategy, parameter, feature, target, grid or
  threshold. A regression test that fails on the old code was added. Across all 2,199
  security-runs of the corrected development run, shares sold never fall below shares
  bought; the excess is explained by bonuses and splits held through and by reinvested
  dividends. The development results in section 8 come from the corrected code. The
  holdout run reproduced them exactly for ranges 1–5.
- **Leakage and look-ahead audit.** **[fact]** Each item is checked by code or a test:
  - Strategies receive only `Context` slices ending at the decision close.
  - Fills happen at the next open (`test_signal_at_close_fills_at_next_open…`).
  - Features are invariant to truncating the data after T and to rescaling prices
    (`tests/test_features_strategies.py`).
  - Labels end inside the range, and the last 5 sessions have none
    (`test_dataset_rows_use_only_members…`).
  - Six sessions are purged between fitting and validation (`test_model_selection…`).
  - The model for range k sees only ranges below k (`train_ranges` in the manifest).
  - Training rows are point-in-time members, including later leavers.
  - No feature uses a rupee price level, so the gateway's anchoring of adjustments to the
    range end does not leak.
  - Total-adjusted prices are anchored to each range's end. The adjustment factors are
    derived from corporate-action announcements recorded before their ex-dates, and every
    feature and the target are ratios unaffected by the anchor.
  - The holdout was never used to select anything.
- **Live versus precomputed check.** The strategy recomputes features from its sliced view
  every day. Its probabilities are compared with the precomputed dataset, and the maximum
  difference is recorded in the manifest.

## 8. Results for all six accepted ranges

All figures **[measured]**: run `phase2_v1` on the genuine NSE database, holdout run
(config SHA-256 `05b8dc80…cdc2`; per-range data SHA-256 values in `manifest.json`). Each
range starts at ₹1,00,000 and ends in cash. Ranges are never stitched.

How to read these tables:
- CAGR, Sharpe and Sortino are annualised from daily returns, so for ranges 4 and 5
  (22 and 14 sessions) they are not meaningful.
- "Exposure" is the average fraction of equity invested.
- The index row is a price-return reference with no costs; every other row is total return
  after costs (section 5).
- "Equal weight (100% target)" asks for 100% but is held at or below 60% by the
  portfolio's exposure limit, which is not relaxed. Its average exposure is 44–60%.

**Range 1: 2023-01-02 to 2024-01-09 (253 sessions)**

| Strategy | Total return | Ann. vol | Sharpe | Max DD | Trades | Win rate | Profit factor | Avg hold | Costs ₹ | Slippage ₹ | Exposure |
|---|---|---|---|---|---|---|---|---|---|---|---|
| NIFTY 50 price index | +18.62% | +9.78% | 1.79 | -7.06% | 0 | n/a | n/a | n/a | 0 | 0 | +99.60% |
| Cash | +0.00% | +0.00% | n/a | +0.00% | 0 | n/a | n/a | n/a | 0 | 0 | +0.00% |
| Equal weight (100% target) | +16.78% | +5.98% | 2.61 | -3.59% | 45 | +95.56% | 36.46 | 224.2 | 862 | 132 | +54.35% |
| Equal weight (60% cap) | +8.87% | +2.91% | 2.92 | -1.68% | 37 | +97.30% | 39.56 | 221.6 | 663 | 67 | +27.41% |
| Rule-based swing | +0.54% | +5.07% | 0.13 | -5.41% | 299 | +33.44% | 1.03 | 6.1 | 8,296 | 3,166 | +38.06% |

XGBoost: not evaluated on range 1 (no earlier range to train on).

**Range 2: 2024-01-10 to 2025-01-03 (245 sessions)**

| Strategy | Total return | Ann. vol | Sharpe | Max DD | Trades | Win rate | Profit factor | Avg hold | Costs ₹ | Slippage ₹ | Exposure |
|---|---|---|---|---|---|---|---|---|---|---|---|
| NIFTY 50 price index | +10.68% | +14.14% | 0.81 | -10.93% | 0 | n/a | n/a | n/a | 0 | 0 | +99.59% |
| Cash | +0.00% | +0.00% | n/a | +0.00% | 0 | n/a | n/a | n/a | 0 | 0 | +0.00% |
| Equal weight (100% target) | +6.68% | +8.38% | 0.84 | -6.45% | 40 | +75.00% | 5.01 | 200.4 | 771 | 121 | +50.75% |
| Equal weight (60% cap) | +2.14% | +3.57% | 0.63 | -2.80% | 28 | +75.00% | 4.66 | 181.6 | 503 | 51 | +19.45% |
| Rule-based swing | -13.86% | +7.84% | -1.92 | -13.86% | 272 | +25.37% | 0.52 | 5.5 | 7,576 | 2,907 | +36.96% |
| XGBoost | -10.48% | +6.64% | -1.68 | -11.48% | 322 | +43.79% | 0.67 | 4.5 | 10,054 | 4,416 | +42.22% |

**Range 3: 2025-01-06 to 2025-10-13 (192 sessions)**

| Strategy | Total return | Ann. vol | Sharpe | Max DD | Trades | Win rate | Profit factor | Avg hold | Costs ₹ | Slippage ₹ | Exposure |
|---|---|---|---|---|---|---|---|---|---|---|---|
| NIFTY 50 price index | +6.53% | +12.46% | 0.73 | -6.98% | 0 | n/a | n/a | n/a | 0 | 0 | +99.48% |
| Cash | +0.00% | +0.00% | n/a | +0.00% | 0 | n/a | n/a | n/a | 0 | 0 | +0.00% |
| Equal weight (100% target) | +5.73% | +8.01% | 0.95 | -4.24% | 43 | +69.77% | 3.17 | 158.1 | 839 | 139 | +57.01% |
| Equal weight (60% cap) | +3.01% | +3.42% | 1.16 | -1.74% | 32 | +78.12% | 4.82 | 144.2 | 577 | 61 | +22.20% |
| Rule-based swing | -8.21% | +7.15% | -1.54 | -9.38% | 206 | +23.79% | 0.62 | 5.3 | 5,843 | 2,302 | +34.34% |
| XGBoost | -11.93% | +8.68% | -1.88 | -13.79% | 317 | +39.43% | 0.64 | 4.4 | 9,486 | 3,986 | +48.82% |

**Range 4: 2025-10-14 to 2025-11-14 (22 sessions)**

| Strategy | Total return | Ann. vol | Sharpe | Max DD | Trades | Win rate | Profit factor | Avg hold | Costs ₹ | Slippage ₹ | Exposure |
|---|---|---|---|---|---|---|---|---|---|---|---|
| NIFTY 50 price index | +2.89% | +7.39% | 4.46 | -2.16% | 0 | n/a | n/a | n/a | 0 | 0 | +95.45% |
| Cash | +0.00% | +0.00% | n/a | +0.00% | 0 | n/a | n/a | n/a | 0 | 0 | +0.00% |
| Equal weight (100% target) | +0.77% | +4.46% | 1.99 | -1.22% | 33 | +63.64% | 2.01 | 20.0 | 642 | 105 | +47.43% |
| Equal weight (60% cap) | +0.02% | +2.18% | 0.12 | -0.78% | 23 | +60.87% | 1.05 | 19.5 | 419 | 48 | +20.98% |
| Rule-based swing | -0.31% | +1.07% | -3.38 | -0.31% | 5 | +40.00% | 0.33 | 0.0 | 182 | 92 | +0.00% |
| XGBoost | +0.71% | +1.12% | 7.22 | +0.00% | 9 | +88.89% | 212.97 | 1.9 | 318 | 157 | +6.75% |

**Range 5: 2025-11-17 to 2025-12-04 (14 sessions)**

| Strategy | Total return | Ann. vol | Sharpe | Max DD | Trades | Win rate | Profit factor | Avg hold | Costs ₹ | Slippage ₹ | Exposure |
|---|---|---|---|---|---|---|---|---|---|---|---|
| NIFTY 50 price index | +0.05% | +7.84% | 0.14 | -1.17% | 0 | n/a | n/a | n/a | 0 | 0 | +92.86% |
| Cash | +0.00% | +0.00% | n/a | +0.00% | 0 | n/a | n/a | n/a | 0 | 0 | +0.00% |
| Equal weight (100% target) | -0.94% | +4.98% | -3.37 | -1.04% | 32 | +21.88% | 0.26 | 12.0 | 625 | 103 | +44.43% |
| Equal weight (60% cap) | -0.76% | +2.36% | -5.83 | -0.76% | 20 | +5.00% | 0.04 | 12.0 | 362 | 39 | +16.83% |
| Rule-based swing | +0.00% | +0.00% | n/a | +0.00% | 0 | n/a | n/a | n/a | 0 | 0 | +0.00% |
| XGBoost | +0.00% | +0.00% | n/a | +0.00% | 0 | n/a | n/a | n/a | 0 | 0 | +0.00% |

**Range 6: 2025-12-05 to 2026-12-03 (246 sessions) — FINAL HOLDOUT**

| Strategy | Total return | Ann. vol | Sharpe | Max DD | Trades | Win rate | Profit factor | Avg hold | Costs ₹ | Slippage ₹ | Exposure |
|---|---|---|---|---|---|---|---|---|---|---|---|
| NIFTY 50 price index | -1.95% | +14.96% | -0.06 | -15.56% | 0 | n/a | n/a | n/a | 0 | 0 | +99.59% |
| Cash | +0.00% | +0.00% | n/a | +0.00% | 0 | n/a | n/a | n/a | 0 | 0 | +0.00% |
| Equal weight (100% target) | +0.56% | +8.59% | 0.11 | -6.82% | 45 | +68.89% | 1.13 | 210.6 | 871 | 138 | +60.21% |
| Equal weight (60% cap) | +0.26% | +3.72% | 0.09 | -3.20% | 35 | +62.86% | 1.14 | 191.6 | 631 | 66 | +25.81% |
| Rule-based swing | -1.70% | +5.90% | -0.27 | -5.96% | 232 | +28.45% | 0.92 | 5.2 | 6,555 | 2,570 | +29.96% |
| XGBoost | -22.15% | +9.16% | -2.75 | -23.60% | 347 | +36.02% | 0.49 | 4.3 | 10,105 | 4,112 | +41.86% |

### 8b. XGBoost prediction quality (out of sample, every row of the test range)

**[measured]** For each range the model was trained only on earlier ranges.

| Range | Train ranges | Selected params | Rows | Base rate | Pred. positive | Precision | Recall | F1 | ROC-AUC | Brier | Brier (base rate) | Rank corr. day-to-day | Top-5 retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2 | 1 | depth 2, 100 trees, mcw 5 | 11,944 | 0.460 | 0.572 | 0.438 | 0.545 | 0.486 | 0.461 | 0.262 | 0.248 | 0.70 | 0.58 |
| 3 | 1–2 | depth 2, 100 trees, mcw 5 | 9,299 | 0.455 | 0.361 | 0.461 | 0.366 | 0.408 | 0.517 | 0.248 | 0.248 | 0.71 | 0.63 |
| 4 | 1–3 | depth 2, 100 trees, mcw 20 | 800 | 0.431 | 0.005 | 0.750 | 0.009 | 0.017 | 0.413 | 0.252 | 0.245 | 0.39 | 0.31 |
| 5 | 1–4 | depth 2, 100 trees, mcw 20 | 400 | 0.400 | 0.000 | 0.000 | 0.000 | 0.000 | 0.607 | 0.239 | 0.240 | 0.18 | 0.14 |
| **6 (holdout)** | 1–5 | depth 2, 100 trees, mcw 20 | 12,002 | 0.423 | 0.295 | 0.408 | 0.284 | 0.335 | **0.478** | 0.255 | 0.244 | 0.74 | 0.63 |

**[measured]** ROC-AUC is at or below 0.5 in the three ranges with enough rows to judge
(2, 3 and 6). The Brier score is never better than predicting the base rate. The model has
no demonstrated ranking ability.

Holdout calibration (deciles of predicted probability, `range6/calibration.csv`):

| Decile | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| Mean predicted | 0.401 | 0.426 | 0.444 | 0.457 | 0.469 | 0.480 | 0.492 | 0.508 | 0.538 | 0.627 |
| Observed rate | 0.447 | 0.453 | 0.458 | 0.413 | 0.412 | 0.403 | 0.416 | 0.448 | 0.430 | **0.352** |

The highest-probability decile has the lowest observed hit rate, and those are the stocks
the strategy buys.

**[measured]** In every range the probabilities the strategy computed live from its own
sliced view were identical to the precomputed dataset (maximum absolute difference 0.0).

### 8c. Why some strategies are idle

**[measured]**
- **Range 5.** The rule-based swing makes no trades, because its 20-session indicators
  never warm up in 14 sessions. XGBoost makes none either: its maximum probability was
  0.477, below the fixed 0.5 threshold.
- **Range 4.** The swing strategy's only five entries came on the last session and were
  closed at that close by the range-end rule, so they show 0 holding sessions.
- **Equal weight.** Its rebalance top-ups smaller than one share were rejected as
  `below_one_share` (363 times in range 1 at the 100% target).

These are reported rather than corrected, because changing the strategies after seeing
results would be tuning.

## 9. Gross versus net performance

**[measured]** "Gross" means no fees and no slippage: same signals, same timing, same
limits.

| Range | Strategy | Gross | Net (base) | Net (flat20, 10 bp) | Net (zerodha, 25 bp) | Cost drag (gross − net) |
|---|---|---|---|---|---|---|
| 1 | Equal weight (100% target) | +17.79% | +16.78% | +16.62% | +16.58% | +1.00% |
| 1 | Equal weight (60% cap) | +9.60% | +8.87% | +8.79% | +8.81% | +0.73% |
| 1 | Rule-based swing | +15.58% | +0.54% | -6.23% | -4.11% | +15.04% |
| 2 | Equal weight (100% target) | +7.63% | +6.68% | +6.54% | +6.50% | +0.95% |
| 2 | Equal weight (60% cap) | +2.69% | +2.14% | +2.08% | +2.06% | +0.55% |
| 2 | Rule-based swing | -3.13% | -13.86% | -17.00% | -17.63% | +10.73% |
| 2 | XGBoost | +1.50% | -10.48% | -14.37% | -17.21% | +11.98% |
| 3 | Equal weight (100% target) | +6.72% | +5.73% | +5.56% | +5.52% | +1.00% |
| 3 | Equal weight (60% cap) | +3.65% | +3.01% | +2.94% | +2.93% | +0.64% |
| 3 | Rule-based swing | -0.78% | -8.21% | -12.29% | -11.83% | +7.44% |
| 3 | XGBoost | +4.76% | -11.93% | -13.42% | -13.61% | +16.68% |
| 4 | Equal weight (100% target) | +1.51% | +0.77% | +0.65% | +0.61% | +0.74% |
| 4 | Equal weight (60% cap) | +0.49% | +0.02% | -0.03% | -0.05% | +0.47% |
| 4 | Rule-based swing | -0.04% | -0.31% | -0.42% | -0.45% | +0.27% |
| 4 | XGBoost | +1.18% | +0.71% | +0.52% | +0.47% | +0.47% |
| 5 | Equal weight (100% target) | -0.21% | -0.94% | -1.06% | -1.08% | +0.73% |
| 5 | Equal weight (60% cap) | -0.36% | -0.76% | -0.81% | -0.82% | +0.40% |
| 5 | Rule-based swing | +0.00% | +0.00% | +0.00% | +0.00% | +0.00% |
| 5 | XGBoost | +0.00% | +0.00% | +0.00% | +0.00% | +0.00% |
| 6 | Equal weight (100% target) | +1.60% | +0.56% | +0.40% | +0.56% | +1.04% |
| 6 | Equal weight (60% cap) | +0.96% | +0.26% | +0.20% | +0.05% | +0.70% |
| 6 | Rule-based swing | +5.70% | -1.70% | -4.26% | -8.29% | +7.40% |
| 6 | XGBoost | -3.99% | -22.15% | -24.86% | -26.40% | +18.16% |

Costs decide the active strategies' results:
- **Rule-based swing.** In range 1 it makes +15.58% gross but +0.54% net (₹8,296 fees
  plus slippage over 299 trades). A higher-brokerage broker or 25 bp slippage turns it
  into a loss.
- **XGBoost on the holdout.** −3.99% gross becomes −22.15% net: ₹10,105 fees and ₹4,112
  slippage, on turnover of 23.7× capital.

With ₹1,00,000 capital, the fixed ₹13.50 DP charge per sell day weighs heavily on small
positions.

## 10. Benchmark comparisons

**[measured]**

| Range | XGBoost | Swing | NIFTY 50 price | EW 60% | EW 100% | XGB − index | XGB − EW60 | XGB − swing | XGB − cash |
|---|---|---|---|---|---|---|---|---|---|
| 1 | n/a | +0.54% | +18.62% | +8.87% | +16.78% | n/a | n/a | n/a | n/a |
| 2 | -10.48% | -13.86% | +10.68% | +2.14% | +6.68% | -21.16 | -12.62 | +3.38 | -10.48 |
| 3 | -11.93% | -8.21% | +6.53% | +3.01% | +5.73% | -18.46 | -14.94 | -3.71 | -11.93 |
| 4 | +0.71% | -0.31% | +2.89% | +0.02% | +0.77% | -2.19 | +0.68 | +1.02 | +0.71 |
| 5 | +0.00% | +0.00% | +0.05% | -0.76% | -0.94% | -0.05 | +0.76 | +0.00 | +0.00 |
| 6 | -22.15% | -1.70% | -1.95% | +0.26% | +0.56% | -20.20 | -22.42 | -20.45 | -22.15 |

XGBoost never beats the NIFTY 50 price index after costs: in ranges 2, 3 and 6 it trails
by 18–21 points. On the holdout it also trails cash, both equal-weight benchmarks and the
rule-based swing. The index reference is price return only, so a total-return index would
widen these gaps, not close them.

The rule-based swing trails the index in ranges 1–5. On the holdout it lost less than the
price index (−1.70% vs −1.95%), but that 0.25-point margin is smaller than the dividends a
price index leaves out, and it trails both equal-weight benchmarks and cash. The two
equal-weight benchmarks are the only strategies with a positive net return on the holdout.
They lose money in range 5.

## 11. Risk metrics

**[measured]**

| Range | Strategy | CAGR | CAGR meaningful | Sortino | Calmar | Max DD | Turnover | Time in market | Avg cash fraction |
|---|---|---|---|---|---|---|---|---|---|
| 1 | NIFTY 50 price index | +18.54% | yes | 2.71 | 2.63 | -7.06% | 0.00 | +99.60% | +0.40% |
| 1 | Equal weight (100% target) | +16.71% | yes | 4.11 | 4.65 | -3.59% | 0.63 | +99.21% | +45.65% |
| 1 | Equal weight (60% cap) | +8.83% | yes | 4.59 | 5.26 | -1.68% | 0.32 | +99.21% | +72.59% |
| 1 | Rule-based swing | +0.54% | yes | 0.18 | 0.10 | -5.41% | 16.30 | +73.91% | +61.94% |
| 2 | NIFTY 50 price index | +11.00% | no | 1.12 | 1.01 | -10.93% | 0.00 | +99.59% | +0.41% |
| 2 | Equal weight (100% target) | +6.88% | no | 1.13 | 1.07 | -6.45% | 0.57 | +99.18% | +49.25% |
| 2 | Equal weight (60% cap) | +2.20% | no | 0.82 | 0.79 | -2.80% | 0.25 | +99.18% | +80.55% |
| 2 | Rule-based swing | -14.23% | no | -2.20 | -1.03 | -13.86% | 15.84 | +72.24% | +63.04% |
| 2 | XGBoost | -10.76% | no | -2.19 | -0.94 | -11.48% | 22.95 | +88.57% | +57.78% |
| 3 | NIFTY 50 price index | +8.66% | no | 1.11 | 1.24 | -6.98% | 0.00 | +99.48% | +0.52% |
| 3 | Equal weight (100% target) | +7.58% | no | 1.42 | 1.79 | -4.24% | 0.68 | +98.96% | +42.99% |
| 3 | Equal weight (60% cap) | +3.98% | no | 1.73 | 2.29 | -1.74% | 0.30 | +98.96% | +77.80% |
| 3 | Rule-based swing | -10.64% | no | -1.93 | -1.13 | -9.38% | 11.81 | +70.83% | +65.66% |
| 3 | XGBoost | -15.35% | no | -2.44 | -1.11 | -13.79% | 20.91 | +91.67% | +51.18% |
| 4 | NIFTY 50 price index | +38.61% | no | 7.93 | 17.91 | -2.16% | 0.00 | +95.45% | +4.55% |
| 4 | Equal weight (100% target) | +9.19% | no | 2.91 | 7.55 | -1.22% | 0.52 | +90.91% | +52.57% |
| 4 | Equal weight (60% cap) | +0.25% | no | 0.16 | 0.32 | -0.78% | 0.24 | +90.91% | +79.02% |
| 4 | Rule-based swing | -3.55% | no | -3.38 | -11.27 | -0.31% | 0.46 | +0.00% | +100.00% |
| 4 | XGBoost | +8.38% | no | n/a | n/a | +0.00% | 0.78 | +22.73% | +93.25% |
| 5 | NIFTY 50 price index | +0.83% | no | 0.26 | 0.71 | -1.17% | 0.00 | +92.86% | +7.14% |
| 5 | Equal weight (100% target) | -15.56% | no | -4.71 | -14.90 | -1.04% | 0.52 | +85.71% | +55.57% |
| 5 | Equal weight (60% cap) | -12.86% | no | -6.75 | -16.88 | -0.76% | 0.20 | +85.71% | +83.17% |
| 5 | Rule-based swing | +0.00% | no | n/a | n/a | +0.00% | 0.00 | +0.00% | +100.00% |
| 5 | XGBoost | +0.00% | no | n/a | n/a | +0.00% | 0.00 | +0.00% | +100.00% |
| 6 | NIFTY 50 price index | -2.00% | no | -0.09 | -0.13 | -15.56% | 0.00 | +99.59% | +0.41% |
| 6 | Equal weight (100% target) | +0.57% | no | 0.15 | 0.08 | -6.82% | 0.70 | +99.19% | +39.79% |
| 6 | Equal weight (60% cap) | +0.27% | no | 0.12 | 0.08 | -3.20% | 0.33 | +99.19% | +74.19% |
| 6 | Rule-based swing | -1.74% | no | -0.42 | -0.29 | -5.96% | 13.16 | +63.01% | +70.04% |
| 6 | XGBoost | -22.63% | no | -3.34 | -0.96 | -23.60% | 23.74 | +91.46% | +58.14% |

## 12. Limitations and unresolved assumptions

1. **Short ranges.** Ranges 4 (22 sessions) and 5 (14) are shorter than the 20-session
   warm-up, so the rule-based and XGBoost strategies trade little or not at all there.
   CAGR, Sharpe and similar ratios are not meaningful for ranges under a year (flagged
   `cagr_meaningful = false`).
2. **Little data.** The XGBoost training sets are small: one to five ranges of about 50
   stocks. No statistical significance is claimed for any result.
3. **No total-return index.** There is no NIFTY 50 TRI benchmark (section 5).
4. **Unverified cost components.** STT, stamp duty, the SEBI base fee and GST are
   secondary-sourced. Brokerage and DP charges are unverified broker figures. Exchange
   charges before October 2024 use the top slab.
5. **Not modelled:** taxes, dividend TDS, T+1 settlement, market impact beyond fixed
   slippage, circuit limits and auction sessions.
6. **Rights and demergers.** The five unverified NIFTY 50 events remain excluded (range
   boundaries), not resolved.
7. **Index reference.** It is not tradable: there are no costs or tracking error, and it is
   price return only.

## 13. Reproducibility commands

```bash
pip install -e ".[dev]"
```

```bash
aura ingest index-levels --start 2023-01-02 --end 2026-12-03
```

```bash
aura backtest run --config experiments/phase2.toml
```

```bash
aura backtest run --config experiments/phase2.toml --holdout
```

```bash
AURA_TEST_DATABASE_URL=postgresql://.../aura_test pytest -q
```

```bash
AURA_REAL_DATABASE_URL=postgresql://.../aura_real pytest -m realdata
```

Each run writes `reports/phase2/<name>/` (not committed). It contains:
- `summary.csv`;
- `manifest.json`, with the config SHA-256, the data SHA-256 per range, model parameters,
  validation scores, feature importances and prediction metrics;
- per range and strategy, `equity.csv`, `fills.csv` (itemised costs), `rejections.csv`,
  `trades.csv` and `result.json` (metrics and a run fingerprint).

### Verification record (2026-12-05)

| Check | Result |
|---|---|
| Synthetic test suite (`pytest -q`) | **PASS**: 284 passed, 32 real-data tests skipped |
| Real-data tests (`pytest -m realdata`, genuine NSE database, read-only) | **PASS**: 32 passed (24 Phase 1 gate, 8 Phase 2) |
| Clean clone of `claude/funny-tesla-tho6av` at 3e587cf, fresh venv and empty test database | **PASS**: 284 passed, 32 skipped. The clone has no `data/`, `reports/`, `models/` or `.env` |
| GitHub Actions CI (pytest) on 168bac5 and 3e587cf | **PASS** |
| `ruff check src tests` | **PASS for Phase 2**: every new Phase 2 file is clean. The 59 remaining findings are all in files that predate Phase 2 (60 before); none were added |
| Tracked datasets, reports, models or credentials | none (`git ls-files`) |
| Reproducibility | Ranges 1–5 are identical between the development run and the holdout run. Live and precomputed probabilities are identical |

## 14. Final conclusion

**Does XGBoost show a genuine, repeatable out-of-sample advantage? No.** **[measured]**

1. On the untouched holdout (range 6, 246 sessions), XGBoost lost **−22.15%** after
   costs, against −1.95% for the NIFTY 50 price index, +0.26% / +0.56% for the two
   equal-weight benchmarks, −1.70% for the rule-based swing and 0% for cash. It lost
   −3.99% even before costs.
2. Out of sample its ROC-AUC was 0.461, 0.517 and 0.478 in the three ranges large enough
   to judge. Its Brier score never beats the base rate. On the holdout, its most confident
   decile was its least accurate.
3. It lost money after costs in both earlier full-length test ranges as well (−10.48%,
   −11.93%). The small positive result in range 4 (+0.71%, 9 trades in 22 sessions) is not
   evidence of skill.

**Decision.** The Phase 2 XGBoost model is **rejected as a trading strategy**. It stays in
the codebase only as a research baseline and as the test fixture for the walk-forward
machinery. Its threshold, features, horizon and grid must **not** be re-tuned on these
ranges to rescue it: range 6 has now been seen, so it is no longer a holdout.

**Other strategies.** The rule-based swing has no edge after costs either: negative net in
ranges 2, 3, 4 and 6, and near zero in range 1. No active strategy in Phase 2 shows a consistent
advantage over passive benchmarks after Indian delivery costs at ₹1,00,000 capital.

**What Phase 2 did establish.**
- An engine with demonstrated look-ahead protection, gateway-only data access, an
  itemised dated cost model, and reproducible runs (ranges 1–5 identical across the two
  runs; deterministic models).
- Honest benchmarks to measure any future idea against.
- That transaction costs and ₹1,00,000 capital are a severe constraint on short-horizon
  trading. Any future strategy has to clear roughly 0.45% per round trip plus a fixed
  ₹13.50 per sale.

**Caveats.** These are small samples, and no statistical significance is claimed in either
direction. The index benchmark is price return only. Several cost rates are secondary or
unverified (section 4). All results are before tax.

## 15. Phase 2.1: cost model and accounting verification

Scope: an audit of the Indian delivery cost model, the historical rate schedules, broker
charges, portfolio and corporate-action accounting, settlement assumptions and the
reproducibility of the Phase 2 results.
- No strategy, feature, target, hyperparameter, threshold, range or Phase 1 restriction was
  changed.
- Phase 3 has not started.

**Source access.** Primary documents were limited by what this session could reach:
- **Read in full:** the NSE circulars NSE/FA/56129, NSE/FA/73061 and NSE/FA/44514, and
  the NSE press release of 24 Mar 2023. They were downloaded earlier in Phase 2.
- **Not reachable:** the official tariff pages of Zerodha, Groww and CDSL, SEBI's site,
  and NSE/FA/64323.
  - The session's fetch tool could not resolve those hosts, NSE returned HTTP 503 or 403,
    and direct downloads were refused by the session's safety classifier.
  - Those charges rest on search-result extracts of the official pages and on other
    secondary sources. They are marked **secondary**, never verified.

### 15.1 Source register

The full register is `reference/costs/source_register.csv`. For every charge it records:
the rate, side, calculation base, segment, effective dates, primary source, supporting
evidence, verification status, remaining uncertainty and effect on results.

| Charge | Rate (delivery) | Side | Status |
|---|---|---|---|
| Brokerage, `zerodha_retail` | ₹0 | both | secondary (official page via search extracts only) |
| STT | 0.1% (day total per scrip and side, rounded to the rupee) | both | secondary |
| NSE transaction charge | ₹3.45/lakh → ₹3.25/lakh (1 Apr 2023) → ₹297/crore (1 Oct 2024) → ₹306.99/crore (1 Mar 2026) | both | **verified** rates. The 1 Oct 2024 start date is secondary |
| NSE IPFT | ₹0.01 → ₹10 (1 Apr 2023) → ₹0.01 per crore (1 Mar 2026) | both | **verified** |
| SEBI turnover fee | ₹10/crore | both | secondary |
| Stamp duty | 0.015% | buy | secondary |
| GST | 18% on brokerage + NSE charge + IPFT + SEBI fee + DP | both | secondary |
| DP charge, `zerodha_retail` | ₹13.50 + GST to 30 Sep 2024; ₹13.00 + GST from 1 Oct 2024 | sell | secondary |
| AMC, pledge and other account- or event-level charges | not modelled | n/a | excluded (not per trade) |
| Capital-gains tax, dividend TDS | not modelled | n/a | excluded (investor-specific) |

No "other" per-trade statutory charge applies to NSE delivery trades beyond these.
**[fact, source register]**

### 15.2 Historical rate schedule

Every rate is looked up for the fill's trade date. A date the tables don't cover raises
`RateNotFoundError`, and overlapping or duplicate periods are rejected when the tables are
loaded (both are tested).

These rate changes fall inside the six accepted ranges:

| Date | Change | Ranges | Evidence |
|---|---|---|---|
| 2023-04-01 | NSE charge ₹3.45 → ₹3.25/lakh; IPFT ₹0.01 → ₹10/crore | 1 | NSE/FA/56129 and press release (verified) |
| 2024-10-01 | NSE charge → ₹297/crore (uniform) | 2 | rate in NSE/FA/73061 (verified); start date from news and Zerodha bulletin 391488 (secondary) |
| 2024-10-01 | `zerodha_retail` DP ₹13.50 → ₹13.00 | 2 | secondary; see 15.5 |
| 2026-03-01 | NSE charge → ₹306.99/crore; IPFT → ₹0.01/crore (total unchanged at ₹307) | 6 | NSE/FA/73061 (verified) |

STT, stamp duty, the SEBI fee and GST did not change for delivery trades between
2023-01-02 and 2026-12-03, according to the secondary sources.

Before October 2024 the exchange charge was slab-based for each member. The model charges
the top slab, which overstates the charge for large brokers by at most ₹0.25 per lakh.

### 15.3 Cost formulas

Notation: V is a fill's traded value (quantity × fill price), and V_day is the scrip's
total value for the side so far that day, including this fill. Each line is rounded
half-up in exact decimal arithmetic.

- Brokerage = min(max(V × rate, minimum), cap), per executed order (one order is one fill).
- STT = round₁(V_day × 0.1%) − round₁(earlier V_day × 0.1%), so each day's total is
  rounded to the rupee once.
- NSE charge = round₀.₀₁(V × NSE rate); IPFT = round₀.₀₁(V × IPFT rate).
- SEBI fee = round₀.₀₁(V × ₹10/crore).
- Stamp duty = round₀.₀₁(V × 0.015%), buys only.
- DP = profile amount, once per scrip per sell day (15.5).
- GST = round₀.₀₁(18% × (brokerage + NSE charge + IPFT + SEBI fee + DP)). STT and stamp
  duty are never in the GST base.
- Cash movement: buy −(V + total); sell +(V − total). Slippage is in the fill price and is
  reported separately, never added as a charge.

**Defects found and corrected** (commit 9ca8bb9):
1. **STT rounding.** STT was rounded to the paisa on each fill. It is now billed per scrip,
   side and day and rounded to the rupee. Effect: at most ₹0.50 per fill.
2. **Binary-float rounding.** Products were rounded from binary floats, so a charge exactly
   on a half paisa could round down; the independent reference found GST 3.01 for 3.02.
   Arithmetic is now Decimal. Effect: at most ₹0.01 per charge.
3. **DP charge.** ₹13.50 was charged after September 2024; it is now ₹13.00.
4. **Empty optional fields.** An empty broker-profile cap arrived as NaN. The old code was
   correct only by accident (`min(x, nan)` returns x). It is now normalised to "none".

### 15.4 Broker-specific profiles

Profiles are separate dated rows in `reference/costs/broker_profiles.csv`, independent of
the statutory and exchange rates:
- **`zerodha_retail`:** used for every reported result.
- **`groww_retail`:** ₹20 or 0.1% per order, ₹5 minimum, DP ₹20 + GST waived below ₹100.
  It is observed only as current, so it is effective only from 2026-12-01. An earlier
  backtest with it raises `RateNotFoundError` rather than applying today's tariff to past
  dates (tested).
- **`flat20`:** an assumption, used only for sensitivity.

No profile is marked verified, because no official tariff page could be read.

### 15.5 DP charge methodology

Billing unit, as the brokers describe it (secondary): once per scrip per day on which
shares are debited from the demat account, irrespective of quantity. Never on buys.

In the engine:
- **One charge per scrip per sell day.** Each session tracks which scrips have been
  charged, so a partial sale and a later exit on the same day pay one DP charge (tested on
  synthetic data and in the worked examples).
- **Waivers.** A profile can waive DP below a day's sale value (Groww: ₹100).
- **When Zerodha's charge fell.** CDSL cut its fee by ₹0.50 from 1 Jun 2024. Zerodha's
  1 Oct 2024 bulletin describes the fee as ₹13 (₹5 + ₹8) before October. So ₹13 applied
  from some date between June and October 2024. The model keeps ₹13.50 until 30 Sep 2024:
  at most ₹0.59 per sell day overstated in that window.
- **Not modelled (each errs towards overstating costs):**
  - the ₹0.25 discount for a female first holder;
  - that no DP is charged when shares bought the previous session are sold before
    reaching the demat account (BTST). The model charges it.

### 15.6 Accounting conventions

- **Holdings.** Positions are held in total-adjusted units, where units = shares ×
  raw/adjusted price on the fill session. Shares at any session = units × adjusted/raw.
  Quantities and charges use raw prices.
- **Whole shares.** Buys are whole shares. Partial sales are now whole shares too; under one
  share is rejected (`below_one_share`). A full exit sells every share, including
  fractions added by reinvested dividends (15.8).
  - *Defect corrected:* the equal-weight rebalance trims sold fractions of a share (32
    trims in the baseline equal-weight 100% net runs across ranges 1, 2, 3 and 6, down to
    0.177 share).
- **Cost basis and P&L.**
  - The cost basis is the rupees paid, including buy fees and slippage. Average purchase
    price = basis / shares.
  - A partial sale realises its pro-rata share of the basis. Realised P&L = net proceeds −
    basis of the shares sold.
  - Unrealised P&L = market value − remaining basis.
- **Invariants, checked at every session.** They are computed independently of the running
  totals by replaying every fill, and any failure raises `AccountingError`:
  - cash = initial capital − Σ(buy value + fees) + Σ(sale value − fees);
  - cash is never negative;
  - each security's units equal the sum of its fills, holdings are positive, and nothing
    is held without a fill;
  - traded value = quantity × fill price on every fill;
  - equity − initial capital = realised + unrealised P&L.

  Tests show the invariants catch a sale that credits too much cash, buy fees charged
  twice, and units appearing without a fill. They hold for every strategy on all six real
  ranges.
- **Audit ledger.** Every fill records:
  - the requested size (buy: target ₹; sell: fraction);
  - filled quantity, reference and fill price, traded value, slippage, and each charge;
  - cash after the fill, shares held after it, and realised P&L.

  Rejections record their reason. The equity curve records cash, invested value, realised
  and unrealised P&L at every session.

### 15.7 Corporate-action accounting

Splits, bonuses and dividends reach the engine only through the gateway's total-adjusted
prices. A share-count change is therefore exact whenever the adjustment factor is exact.

**Synthetic tests (`tests/test_accounting.py`):**
- buy before a split and sell after it;
- buy before a 4:1 bonus and sell after it;
- buy after an action;
- partial sale before a later split;
- split and bonus on the same date (×4);
- dividend held through the ex-date;
- sale on the ex-date;
- sale before the ex-date, and buy on the ex-date.

**Real-data test (genuine NSE data, range 3).**
- Positions held through HDFCBANK's 1:1 bonus (ex 2025-08-26) and BAJFINANCE's split plus
  4:1 bonus on the same ex-date (2025-06-16) sell exactly 2× and 10× the shares bought,
  plus under 6% from reinvested dividends.
- Across all 2,199 security-runs of the Phase 2 development run, shares sold never fell
  below shares bought (section 7).

### 15.8 Dividend treatment

The exact convention is the **total-return research approximation**. It is not an
investor's actual cash flow:
- **No cash dividend is credited.** The dividend's value is in the adjusted price series.
  On the ex-date a holder's units are unchanged, while each unit is worth the
  dividend-adjusted price.
- **Effectively reinvested.** The dividend is reinvested in the same stock at the ex-date
  price, with no cost or tax, and shows up as extra fractional shares sold at exit (5.263
  extra shares for a ₹5 dividend on 100 shares at ₹95).
- **Entitlement.** A holder at the close before the ex-date is entitled: under T+1 the
  record date is the ex-date, so selling on the ex-date keeps the dividend. A buyer on the
  ex-date is not entitled. Both are tested.
- **No double count.** Cash changes only through fills, and the invariant replays every
  fill. The test of a position held through a dividend ends with exactly ₹1,00,000
  (₹9,500 + ₹500), not ₹1,00,500.
- **Not modelled:**
  - **TDS on dividends.** For resident individuals this was 10% above ₹5,000 a year per company, a
    threshold reported raised to ₹10,000 from April 2025 **[assumption, not verified
    here]**.
  - **Payment-date timing.** Real dividends arrive as cash some weeks after the record
    date, so before tax this convention slightly overstates compounding.
  - **Charges on the dividend shares.** Charges are billed on the fractional dividend
    shares at exit, which slightly overstates costs.

### 15.9 Settlement limitations

What the sources say (secondary):
- NIFTY 50 stocks moved from T+2 to T+1 settlement on **27 Jan 2023**, so the first 18
  sessions of range 1 (to 2023-01-25) were T+2.
- Zerodha made 80% of delivery sale proceeds usable the same day before 7 Oct 2024, and
  100% from then.
- Proceeds from selling shares bought the previous session (BTST) are not usable until
  settlement (from 19 Jun 2023).

What the engine assumes: sale proceeds are usable at once. Settlement dates, unsettled
funds and the settlement calendar are **not modelled**, because the rules could not be read
in primary documents. Instead every run now reports
`sessions_using_same_day_sale_proceeds`.

**[measured]** On the corrected diagnostic run:
- Over all strategies, variants and ranges, buys exceeded the cash held before that day's
  sales on **7 sessions**, all in the rule-based swing.
- In all 7, the cash needed (₹1,118–₹4,662) was within the usable non-BTST proceeds
  (≥ ₹23,915), even under the 80% rule.
- The same-day-settlement assumption therefore changes **no** reported trade.

Same-day round trips: a stop hit on the entry session, or a buy on the last session closed
at the range end. These are intraday trades in reality (0.025% STT on the sell only,
0.003% stamp duty), but they are billed at delivery rates.
- There were at most 14 per range.
- The overstatement is at most ₹200, or 0.2% of capital, in any range. **[measured upper
  bound]**

### 15.10 Tax limitations

Included: the transaction taxes on each trade (STT, stamp duty, GST on fees).

Excluded:
- short- and long-term capital-gains tax;
- tax and TDS on dividends;
- every other investor-specific obligation. These depend on the investor's status,
  holding periods and other income, which are not assumed.

**All reported returns are pre-tax returns after the modelled trading costs, not final
investor returns.**

### 15.11 Independent calculations

`tests/cost_reference.py` is a separate implementation. It uses its own Decimal
arithmetic and rates typed in from the sources; it reads no rate table and calls no
package function. `tests/test_costs_reference.py` checks the package model against it on
the required examples and 1,000 randomised cases (values, dates, sides, brokers, same-day
fills).

The table below is produced by the reference calculator. Rows are on 2025-06-02 with
`zerodha_retail` unless stated; net cash is the change in cash.

| # | Transaction | Turnover ₹ | Brokerage | STT | NSE txn | IPFT | SEBI | Stamp | DP | GST | Total ₹ | Net cash ₹ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | ₹5,000 buy | 5,000 | 0.00 | 5.00 | 0.15 | 0.01 | 0.01 | 0.75 | 0.00 | 0.03 | 5.95 | -5,005.95 |
| 2 | ₹10,000 buy | 10,000 | 0.00 | 10.00 | 0.30 | 0.01 | 0.01 | 1.50 | 0.00 | 0.06 | 11.88 | -10,011.88 |
| 3 | ₹10,000 sell | 10,000 | 0.00 | 10.00 | 0.30 | 0.01 | 0.01 | 0.00 | 13.00 | 2.40 | 25.72 | +9,974.28 |
| 4a | ₹50,000 buy | 50,000 | 0.00 | 50.00 | 1.49 | 0.05 | 0.05 | 7.50 | 0.00 | 0.29 | 59.38 | -50,059.38 |
| 4b | ₹50,000 sell | 50,000 | 0.00 | 50.00 | 1.49 | 0.05 | 0.05 | 0.00 | 13.00 | 2.63 | 67.22 | +49,932.78 |
| 5a | ₹12,600 buy, 1st fill of the day | 12,600 | 0.00 | 13.00 | 0.37 | 0.01 | 0.01 | 1.89 | 0.00 | 0.07 | 15.35 | -12,615.35 |
| 5b | ₹12,600 buy, 2nd fill same scrip/day | 12,600 | 0.00 | 12.00 | 0.37 | 0.01 | 0.01 | 1.89 | 0.00 | 0.07 | 14.35 | -12,614.35 |
| 6a | ₹6,000 sell, 1st fill of the day | 6,000 | 0.00 | 6.00 | 0.18 | 0.01 | 0.01 | 0.00 | 13.00 | 2.38 | 21.58 | +5,978.42 |
| 6b | ₹4,000 sell, 2nd fill same scrip/day | 4,000 | 0.00 | 4.00 | 0.12 | 0.00 | 0.00 | 0.00 | 0.00 | 0.02 | 4.14 | +3,995.86 |
| 7 | ₹1,00,000 buy on 30 Sep 2024 | 100,000 | 0.00 | 100.00 | 3.25 | 0.10 | 0.10 | 15.00 | 0.00 | 0.62 | 119.07 | -100,119.07 |
| 8 | ₹1,00,000 buy on 1 Oct 2024 | 100,000 | 0.00 | 100.00 | 2.97 | 0.10 | 0.10 | 15.00 | 0.00 | 0.57 | 118.74 | -100,118.74 |
| 9 | ₹2,000 buy, groww_retail (min ₹5) | 2,000 | 5.00 | 2.00 | 0.06 | 0.00 | 0.00 | 0.30 | 0.00 | 0.91 | 8.27 | -2,008.27 |
| 10a | ₹10,000 sell on 30 Sep 2024 (DP ₹13.50) | 10,000 | 0.00 | 10.00 | 0.33 | 0.01 | 0.01 | 0.00 | 13.50 | 2.49 | 26.34 | +9,973.66 |
| 10b | ₹80 sell, groww_retail (DP waived) | 80 | 5.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.90 | 5.90 | +74.10 |

Row 5 shows the day-total STT rounding: 13 + 12 = 25 = round(25.20), where rounding each
fill separately would give 26. Row 6 shows one DP charge per scrip per day. Rows 7 and 8
straddle the 1 Oct 2024 change, and rows 10a and 3 the DP change.

### 15.12 Regression tests added

**`tests/test_costs_reference.py`:** the worked examples above and the randomised sweep.

**`tests/test_costs.py`:**
- exact duplicate rows rejected in both tables, and overlapping broker periods rejected;
- every charge in the tables has a source-register entry;
- the observed-only Groww profile raises before its date.

**`tests/test_accounting.py`:**
- the ledger reconciles cash, holdings and realised P&L with costs;
- partial sales are whole shares, and under one share is rejected;
- unrealised and realised P&L and the average cost over two buys;
- insufficient cash and non-held sells are refused, and cash is never negative;
- same-day sells: DP once and STT rounded on the day total;
- three tampering engines are caught by the invariants;
- the eight corporate-action and dividend cases;
- the same-day-proceeds measure.

**`tests/test_real_phase2.py` (genuine data):**
- the real bonus and same-day split-plus-bonus;
- the invariants for every strategy on all six ranges.

**`tests/test_backtest_engine.py`:** the earlier test of a sale before a later split
(commit 3e587cf).

### 15.13 Original versus corrected performance

The original Phase 2 figures in sections 8–14 are unchanged. The table below is a
**diagnostic re-run** with the corrected cost and accounting code. It covers ranges 1–5 and
the already-observed range 6.
- It is **not** an independent validation result.
- Nothing was re-tuned, and the XGBoost models are identical to the original run: same
  parameters, predictions and prediction metrics in every range (checked in the manifests).
- The data fingerprints are identical.

| Range | Strategy | Original net (3e587cf) | Corrected net (diagnostic) | Difference (pp) | Fees original ₹ | Fees corrected ₹ | Trades original → corrected |
|---|---|---|---|---|---|---|---|
| 1 | NIFTY 50 price index | +18.62% | +18.62% | +0.00 | 0 | 0 | 0 → 0 |
| 1 | Equal weight (100% target) | +16.78% | +17.24% | +0.46 | 862 | 852 | 45 → 44 |
| 1 | Equal weight (60% cap) | +8.87% | +9.05% | +0.18 | 663 | 612 | 37 → 34 |
| 1 | Rule-based swing | +0.54% | +0.91% | +0.37 | 8,296 | 8,287 | 299 → 299 |
| 2 | NIFTY 50 price index | +10.68% | +10.68% | +0.00 | 0 | 0 | 0 → 0 |
| 2 | Equal weight (100% target) | +6.68% | +6.98% | +0.31 | 771 | 724 | 40 → 38 |
| 2 | Equal weight (60% cap) | +2.14% | +2.01% | -0.13 | 503 | 423 | 28 → 24 |
| 2 | Rule-based swing | -13.86% | -14.00% | -0.13 | 7,576 | 7,549 | 272 → 272 |
| 2 | XGBoost | -10.48% | -10.43% | +0.05 | 10,054 | 10,009 | 322 → 322 |
| 3 | NIFTY 50 price index | +6.53% | +6.53% | +0.00 | 0 | 0 | 0 → 0 |
| 3 | Equal weight (100% target) | +5.73% | +5.72% | -0.00 | 839 | 797 | 43 → 42 |
| 3 | Equal weight (60% cap) | +3.01% | +3.09% | +0.08 | 577 | 537 | 32 → 31 |
| 3 | Rule-based swing | -8.21% | -7.80% | +0.41 | 5,843 | 5,776 | 206 → 207 |
| 3 | XGBoost | -11.93% | -10.55% | +1.37 | 9,486 | 9,214 | 317 → 311 |
| 4 | NIFTY 50 price index | +2.89% | +2.89% | +0.00 | 0 | 0 | 0 → 0 |
| 4 | Equal weight (100% target) | +0.77% | +0.79% | +0.02 | 642 | 626 | 33 → 33 |
| 4 | Equal weight (60% cap) | +0.02% | +0.04% | +0.02 | 419 | 404 | 23 → 23 |
| 4 | Rule-based swing | -0.31% | -0.31% | +0.00 | 182 | 179 | 5 → 5 |
| 4 | XGBoost | +0.71% | +0.71% | +0.01 | 318 | 313 | 9 → 9 |
| 5 | NIFTY 50 price index | +0.05% | +0.05% | +0.00 | 0 | 0 | 0 → 0 |
| 5 | Equal weight (100% target) | -0.94% | -0.92% | +0.01 | 625 | 613 | 32 → 32 |
| 5 | Equal weight (60% cap) | -0.76% | -0.75% | +0.01 | 362 | 351 | 20 → 20 |
| 5 | Rule-based swing | +0.00% | +0.00% | +0.00 | 0 | 0 | 0 → 0 |
| 5 | XGBoost | +0.00% | +0.00% | +0.00 | 0 | 0 | 0 → 0 |
| **6 (observed holdout)** | NIFTY 50 price index | -1.95% | -1.95% | +0.00 | 0 | 0 | 0 → 0 |
| **6 (observed holdout)** | Equal weight (100% target) | +0.56% | +0.57% | +0.01 | 871 | 798 | 45 → 42 |
| **6 (observed holdout)** | Equal weight (60% cap) | +0.26% | +0.28% | +0.02 | 631 | 527 | 35 → 30 |
| **6 (observed holdout)** | Rule-based swing | -1.70% | -2.42% | -0.72 | 6,555 | 6,398 | 232 → 232 |
| **6 (observed holdout)** | XGBoost | -22.15% | -19.72% | +2.43 | 10,105 | 10,023 | 347 → 351 |

**Why some differences exceed the cost changes.**
- Fees changed by tens to a few hundred rupees per range, yet the active strategies' net
  returns moved by up to ±2.4 points. This is **path dependence**. A few rupees more cash
  lets through a whole-share buy that was previously rejected, and every later decision
  differs.
- Range 6 example: the XGBoost paths first diverge at fill 223 of 694, where ₹38 more cash
  admits a 1-share buy. 614 fills are common to both runs. Gross runs, which have no costs,
  are identical for XGBoost and the swing strategy.
- The equal-weight differences also include the whole-share trims.
- **Interpretation:** results for these active strategies carry a path-sensitivity band of
  roughly ±2.5 points. Differences of that size between strategies are not meaningful.

**Conclusions.** The Phase 2 conclusions are unchanged. On the observed holdout XGBoost
returns −19.72% (corrected) against −22.15% (original), still 17.8 points below the
price index, about 20 points below both equal-weight benchmarks and 19.7 points below
cash. The rule-based swing has no edge after costs.

### 15.14 Remaining uncertainties

1. **No official broker or depository tariff page could be read.** Brokerage, DP charges,
   STT, stamp duty, the SEBI fee and GST rest on secondary sources (15.1). A non-zero
   delivery brokerage would lower every active strategy's net return. The remaining items
   move results by paise.
2. **NSE/FA/64323 not read.** The 1 Oct 2024 start of the uniform NSE charge is
   corroborated only by secondary reports.
3. **Settlement not modelled.** It is measured as having no effect on reported trades.
4. **Dividends.** The total-return convention reinvests dividends with no TDS or
   payment-date delay (15.8).
5. **Conservative overstatements:** the top-slab exchange charge before October 2024; DP at
   ₹13.50 for June–September 2024; DP on BTST sales; delivery rates on same-day round trips.
   Each is bounded above.
6. **Taxes and AMC excluded:** all results are pre-tax.
7. **Path sensitivity:** active-strategy returns vary by about ±2.5 points from tiny cash
   differences (15.13).

### 15.15 Final verification verdict

**CONDITIONAL PASS: the core accounting is sound, with explicitly identified limitations.**

What was established:
- **Accounting.** Cash, holdings, cost basis, realised and unrealised P&L and equity now
  reconcile at every session of every run, against an independent replay of the fills.
- **Share counts.** Splits, bonuses and same-date actions conserve shares on synthetic and
  real NSE events.
- **Dividends.** They are counted once.
- **Cost formulas.** They agree with an independent implementation to the paisa.

The audit found and corrected four cost defects and one accounting defect (fractional trims)
and added the invariants. None of these changes any Phase 2 conclusion.

Why the pass is conditional:
- The broker charges and the statutory rates other than NSE's could not be verified against
  primary documents.
- Settlement and taxes are not modelled. Settlement is measured as not affecting the
  results.

None of these prevents reliable *relative* evaluation of strategies at the stated
precision (about ±2.5 points), because the uncertain charges apply equally to every
strategy and are small next to the measured gaps. They do prevent treating any figure as an
investor's after-tax return.

**Verification record (2026-12-05).**

| Check | Result |
|---|---|
| Synthetic test suite | **PASS**: 320 passed, 39 real-data tests skipped |
| Real-data tests (genuine NSE database, read-only) | **PASS**: 39 passed (24 Phase 1 gate, 15 Phase 2 and 2.1) |
| Clean clone of `claude/funny-tesla-tho6av` at 0f09a4c, fresh venv and empty test database | **PASS**: 320 passed, 39 skipped. The clone has no `data/`, `reports/`, `models/` or `.env` |
| GitHub Actions CI on 9ca8bb9 and 0f09a4c | **PASS** |
| `ruff check src tests` | **PASS**: 59 findings, all in files that predate Phase 2 and unchanged from the baseline; none added |
| Phase 1 restrictions | intact: gateway-only data access and the architecture tests unchanged and passing; ranges and restricted events unchanged |
| Original Phase 2 results | preserved: sections 8–14 unchanged; baseline run output kept separately from the corrected run (`reports/`, not committed) |

Reproduce the diagnostic re-run at the Phase 2.1 commits:

```bash
aura backtest run --config experiments/phase2.toml --out reports/phase2_1_corrected --holdout
```
