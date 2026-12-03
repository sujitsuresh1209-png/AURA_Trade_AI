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

- [x] Installable `aura` package, CLI, PostgreSQL schema
- [x] Bhavcopy downloader (legacy + UDiFF formats), resumable, cached, polite
- [x] Trading calendar derived from data; IST helpers
- [x] Security master across renames and ISIN changes
- [x] Corporate actions parser and split / total-return adjustment
- [x] Point-in-time index membership reconstruction
- [x] Validation checks and data quality reports
- [ ] Real data loaded on the development laptop (needs NSE access; see README)
- [ ] NIFTY 50 change history compiled from NSE Indices press releases
