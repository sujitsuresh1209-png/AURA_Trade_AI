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
  (`source_files.available_at`; EOD data is usable from 18:00 IST on the trade date).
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

| Component | Implemented | Validated on real data |
|---|---|---|
| `aura` package, CLI, PostgreSQL schema + migrations | yes | pending |
| Bhavcopy downloader and parser (legacy + UDiFF) | yes | **pending: formats written from documentation, tested on synthetic files** |
| Holiday vs. missing-data verification (price continuity) | yes | pending |
| EOD availability time (configurable, checked via Last-Modified) | yes | pending: 18:00 IST is an assumption |
| Security master across renames and ISIN changes | yes | pending |
| Corporate actions parser and adjustment | yes | **pending: NSE export columns and wording to confirm** |
| Point-in-time NIFTY 50 membership | yes | blocked on compiling the change history |
| Validation checks and quality reports | yes | pending |
| Tests | 58 passing, 90 % line coverage | n/a |
