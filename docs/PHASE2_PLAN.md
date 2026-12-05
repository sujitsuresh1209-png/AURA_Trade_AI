# Phase 2 implementation plan: backtester, Indian cost model, first XGBoost model

Status: implemented 2026-12-05 (stages 0–6 done; holdout run once at commit 3e587cf). Originally written as the plan, 2026-12-05. Phase 1 is approved for the restricted NIFTY 50 universe and the
six accepted ranges only (PHASE1_VERIFICATION.md, section 8b). Results go in
[PHASE2_REPORT.md](PHASE2_REPORT.md).

## What already exists and is reused

| Existing | Reused for |
|---|---|
| `aura.backtest_data.load_backtest_data` | **The only data source of the backtester.** It runs the Phase 1 gate and returns point-in-time members, adjusted prices and a `tradable` flag for each session |
| `tests/test_backtest_gate_architecture.py` | It is kept, and extended to scan the new packages. Any new price reader, or any override, fails it |
| `trading_calendar` / `repo.load_calendar` | Sessions, including special weekend sessions. The engine steps through these sessions only, never through calendar days |
| Security master (`security_id` across renames and ISIN changes) | Positions are keyed by `security_id`, never by symbol |
| `PoliteClient`, raw-file cache, migrations | Downloading and storing the NIFTY 50 index levels |
| `realdata` test marker | Integration tests on the genuine database |

## New modules

```
src/aura/costs/        schedules.py (dated statutory rates and broker profiles, from reference/costs/*.csv)
                       india_equity.py (cost of one fill, itemised)
src/aura/backtesting/  orders.py, portfolio.py, execution.py, engine.py, metrics.py, results.py, benchmarks.py
src/aura/strategies/   base.py, buy_and_hold.py (index reference), equal_weight.py, cash.py,
                       rule_based_swing.py, xgboost_strategy.py
src/aura/models/       features.py, targets.py, xgboost_model.py, evaluation.py
src/aura/experiments/  configuration.py (TOML), walk_forward.py, reporting.py
experiments/*.toml     experiment configurations (committed); outputs go to reports/ (not committed)
```

## Database and data

- **Migration 0006, `index_levels`.** Daily NSE index values from NSE's official
  `ind_close_all_DDMMYYYY.csv` (nsearchives.nseindia.com, checked reachable). These give the
  NIFTY 50 price index (OHLC) and the official "Nifty50 Dividend Points" series.
- **Through the gateway.** `load_backtest_data` returns NIFTY 50 levels for the range, and
  refuses the range if any session has no level. The backtester reads no other table.
- **No total-return index.** The official NIFTY 50 TRI comes from niftyindices.com, through a
  page that needs a browser session. Automated scraping of it was refused in this session.
  The TRI benchmark is therefore NOT AVAILABLE until the file is supplied manually. The
  price index is labelled *price return*. The equal-weight constituent benchmark uses
  total-adjusted prices and is labelled *total return*.

## Engine design

- **Daily and event-driven.** At each session: (1) orders made at the previous close fill at
  this session's open; (2) stop-losses are checked against this session's bar; (3) the
  portfolio is valued at the close; (4) strategies see data up to this close and place
  orders for the next session.
- **No look-ahead.** Strategies get a view sliced to dates up to and including the current
  session. A test proves that features and signals at T are unchanged when data after T is
  removed.
- **Prices.** The simulation runs on total-adjusted prices, so returns include splits and
  dividends. Order quantities are whole shares at the raw price, and costs use the raw
  traded value. Dividends are treated as reinvested in the stock at the ex-date with no
  cost or tax (an experimental assumption, see risks). Every feature is a ratio, so it does
  not depend on where the adjustment is anchored.
- **Ranges.** The six ranges run independently, each starting from ₹1,00,000 in cash. Open
  positions are closed at the last session's close, with full costs. No equity curve
  crosses a range boundary.

## Testing strategy

- **Synthetic unit tests** (labelled synthetic) cover: costs, orders, fills, slippage,
  insufficient cash, duplicate orders, untradable or missing prices, holidays and special
  sessions, stop gaps, membership changes, sizing, no look-ahead and reproducibility.
- **Architecture tests** cover the new packages.
- **`realdata` tests** run every strategy through `load_backtest_data` on the six ranges.

## Transaction-cost sources (detail in PHASE2_REPORT.md, section 4)

| Component | Source | Status |
|---|---|---|
| NSE transaction charge and IPFT contribution, dated | NSE circulars NSE/FA/56129 (24 Mar 2023) and NSE/FA/73061 (27 Feb 2026), and NSE press release of 24 Mar 2023. These are the primary documents, downloaded and read | verified |
| SEBI turnover fee, ₹10 per crore | SEBI (Payment of Fees) (Amendment) Regulations 2020, gazette text in NSE/FA/44514 (the 50% cut ran only from Jun 2020 to Mar 2021) | verified for the 50% period; the ₹10 base rate is from secondary sources |
| STT 0.1% buy and sell (delivery) | Secondary sources agree, including the Income Tax Department's statement that the 2026 increase applied only to F&O. The primary page could not be fetched | secondary |
| Stamp duty 0.015% on the buy side (delivery), from 1 Jul 2020 | Ministry of Finance (PIB) release and Indian Stamp Act amendment, seen only through search results | secondary |
| GST 18% on brokerage, exchange charges and SEBI fee | Secondary sources | secondary |
| Brokerage and DP charges | Broker-specific: configurable profiles | unverified, configurable |

## Risks and unresolved assumptions

1. **Short ranges.** Ranges 4 (22 sessions) and 5 (14) are too short for 20-session
   indicators and 5-session labels, so they will produce few or no model trades. This will
   be reported, not hidden.
2. **Little data for the model.** Walk-forward training has about 690 sessions × 50 stocks
   before the holdout, which is small for any statistical claim.
3. **Final holdout.** Range 6 (2025-12-05..2026-12-03) is evaluated once, after the
   features, target, model procedure and trading rule are frozen.
4. **Before October 2024, exchange charges were slab-wise per broker.** The model uses the
   NSE top-slab rate, which is the highest and therefore conservative.
5. **Dividends.** They are reinvested without tax. TDS and dividend tax are not modelled.
6. **Settlement.** Sale proceeds are usable the same day, as Indian brokers allow for
   delivery sells. T+1 settlement is not modelled.
7. **No total-return index.** There is no NIFTY 50 TRI benchmark (see Database and data
   above).
8. **Capital gains tax** is not modelled. Results are before tax.
