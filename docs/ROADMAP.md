# AURA Trade AI: locked development baseline

Personal-use, autonomous swing/positional trading research engine for NSE cash equities.
Initial universe NIFTY 50 (point-in-time), ₹1,00,000 simulated capital, ₹0/month during
development. Live trading is a separate approval milestone (Phase 9).

## The rule

> No new AI model gets added to the final system unless it demonstrates measurable
> improvement over the existing best strategy on untouched out-of-sample data after
> realistic trading costs.

## Phases

| Phase | Deliverable | Key outcome |
|---|---|---|
| 1 | Data foundation | Reliable historical NSE database |
| 2 | Walk-forward backtester + Indian cost engine + benchmarks + XGBoost | First measurable strategy |
| 3 | LSTM / GRU | Kept only if they beat Phase 2 |
| 4 | Corporate-announcement intelligence + FinBERT | Financial intelligence |
| 5 | PPO / A2C / DQN vs. stacking baseline | Compare decision strategies |
| 6 | Portfolio optimisation + full risk engine | Capital and risk management |
| 7 | Robustness: regimes, cost sensitivity, untouched holdout | Strategy reliability |
| 8 | Internal paper broker + FastAPI/React dashboard | Simulated live operation |
| 9 | Broker integration, compliance onboarding | Controlled real-money execution |

## Cross-cutting requirements

- **A. Point-in-time integrity.** Every record carries when it became knowable
  (`source_files.available_at`; EOD data is usable from 23:59 IST on the trade date, set
  from real NSE publication times that ran as late as 23:34 IST).
- **B. Indian cost engine (Phase 2).** Brokerage, STT, exchange transaction charges, SEBI
  fees, stamp duty, GST, DP charges, configurable by broker and effective date.
- **C. Corporate actions.** Raw prices stored untouched; adjusted series computed on read;
  already-adjusted input is refused.
- **D. Stacking baseline (Phase 5).** Logistic regression / LightGBM on out-of-fold
  predictions must be beaten before PPO is claimed better.
- **E. Internal paper broker (Phase 8).** Simulates fills, gaps, slippage, costs and
  rejections; no dependence on a broker's paper trading.

## Phase 1 acceptance (agreed)

Passing automated tests is necessary but not sufficient. Phase 1 closes only when the
pipeline has run on genuine NSE data and its quality checks behaved correctly, judged from:

1. `aura inspect bhavcopy` on genuine legacy and UDiFF files
2. `aura report publication-times`
3. the full `aura quality` report
4. `aura build membership` output, including the verified date window and every warning

Decisions deferred until real data is seen: the `PREVCLOSE` continuity thresholds (90 %
of at least 20 stocks) and whether to restrict that check to liquid stocks.

**Phase 2 gate:** a backtest must refuse to run if any date in its range falls outside
the verified membership window, or if the membership build has unexplained warnings.

## Initial risk limits (simulation; to be tested, not assumed)

| Parameter | Setting |
|---|---|
| Max allocation per stock | 10 % |
| Max sector allocation | to be set in Phase 6 |
| Max total invested | 60 % |
| Risk per trade | 0.5 % of equity |
| Loss limit | weekly, plus gap-aware stops (not a daily limit) |
| Drawdown response | stepped de-risking, threshold tested in backtests |
| Leverage / derivatives / shorting | none |

## Phase 1 status

Definition of done: retrieve historical data for a stock on any supported trading date,
know whether it was in NIFTY 50 on that date, and account for corporate actions.
**Validated** means checked against real NSE data. See
[PHASE1_VERIFICATION.md](PHASE1_VERIFICATION.md).

| Component | Implemented | Validated on real data (2023-01-01 to 2026-12-03) |
|---|---|---|
| `aura` package, CLI, PostgreSQL schema + migrations | yes | PASS |
| Bhavcopy downloader and parser (legacy + UDiFF) | yes | PASS: 972 files, 0 mismatches vs NSE's separate price file |
| Holiday vs. missing-data verification (price continuity) | yes | PASS: 66 holidays verified, 7 special weekend sessions found; thresholds unchanged |
| EOD availability time (configurable, checked via Last-Modified) | yes | PASS: default moved from 18:00 to 23:59 IST on the evidence |
| Security master across renames and ISIN changes | yes | PASS |
| Corporate actions: parsing, ex-dates, split/bonus/dividend adjustment, same-day and revised actions | yes | PASS after fixes: 384 splits and bonuses agree with prices; raw prices unchanged by adjustment |
| Corporate actions: rights, demergers | yes | NOT VERIFIED as a whole: every event classified; 61 rights and 1 demerger independently verified; 108 rights and 52 demergers restricted in code |
| Share capital (NSE MCAP) reconciliation | yes | PASS: 4,797 changes since 2024-02-01, 0 mismatches; 10 missing splits/bonuses added from it, incl. SHRIRAMFIN 10→2 |
| Corporate actions: completeness | yes | **FAIL: BESTAGRO, GRAUWEIL, LANCER unexplained by NSE records (BSE-listed, permitted to trade); excluded from backtests with 13 capital-reduction relistings and UEL's 2024 demerger** |
| NSE corporate-actions export import | yes | PASS: 9,283 genuine rows validated and reconciled; 95 actions added; clean-database rebuild identical |
| Point-in-time NIFTY 50 membership | yes | PASS: 2023-01-01 to 2026-12-03, 4 size periods all officially explained |
| Backtest gate (membership, price coverage, discontinuities, unverified adjustments) | yes | PASS: NIFTY 50 eligible on all 972 sessions; full range refused at 5 unverified member events; 6 accepted ranges |
| Validation checks and quality reports | yes | PASS for the checks; data: 2023 and 2025 pass, 2024 and 2026 fail (3 errors) |
| Single backtest data entry point (`load_backtest_data`, `aura backtest-data`); bypasses fail an architecture test | yes | PASS: six accepted ranges load through it; 24 read-only integration tests on the genuine data pass |
| Tests | 224 passing (+24 genuine-data tests run separately), 87% line coverage | n/a |

**Phase 1: restricted approval recommended for the NIFTY 50 research universe only**, with
backtests confined to the ranges the gate accepts. It is not approved for the market as a
whole. Unexplained and unverified events are excluded in code, not resolved. Approval is
the user's decision; see
[PHASE1_VERIFICATION.md](PHASE1_VERIFICATION.md#what-is-needed-to-approve-phase-1).
Phase 2 does not start until it is approved.

**Phase 2 status (2026-12-05).** The user approved Phase 1 for the restricted NIFTY 50
universe. Phase 2 is implemented: event-driven engine, dated Indian delivery cost model,
benchmarks, rule-based swing baseline, XGBoost walk-forward and a single holdout run. Its
acceptance criteria are met; see
[PHASE2_REPORT.md](PHASE2_REPORT.md#14-final-conclusion).

Under the rule above, the XGBoost model is **not** adopted: it failed every benchmark after
costs on the untouched holdout. Phase 3 does not start until the user approves Phase 2.

**Phase 2.1 status (2026-12-05).** An audit of the cost model and accounting returned a
**CONDITIONAL PASS**:
- Accounting reconciles at every session.
- Corporate actions and dividends are verified on synthetic and real events.
- The cost formulas are checked against an independent implementation.
- Broker and most statutory rates are secondary-sourced; settlement and taxes are not
  modelled.

The original Phase 2 results are preserved; corrected figures are a labelled diagnostic re-run
([PHASE2_REPORT.md, section 15](PHASE2_REPORT.md#15-phase-21-cost-model-and-accounting-verification)).
The nine phases above are unchanged.

**Phase 3 status (2026-12-06).** The user authorised stages 3.1–3.3 only. They are
implemented: sequence pipeline, training-only scaling, excess-return target, linear, MLP and
same-target XGBoost controls, GRU and LSTM, with an exploratory walk-forward on the accepted
ranges ([PHASE3_REPORT.md](PHASE3_REPORT.md)). Under the rule above, no model is adopted: none
beat equal weight after costs, and all results are exploratory because every range had been
examined before. The Transformer (stage 3.4), ensembles, TFT, PatchTST and Phases 4–9 are not
authorised.
