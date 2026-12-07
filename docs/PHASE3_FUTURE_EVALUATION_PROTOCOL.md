# Future Evaluation Protocol: Design Review (Not Implemented, Not Run)

**Status:** design document only.
- No evaluation of either kind has been implemented or executed.
- The 2019–2022 dataset is **sealed** (manifest SHA-256 `a6f0c4278fd8a326269aba9a5b29b037728c065cc6e34cafdfe17c73090a4624`, data commit `77018d5`). See [PHASE1_1_CLOSURE_AUDIT.md](PHASE1_1_CLOSURE_AUDIT.md).
- No result in this document comes from 2019–2022 data. The only figures computed from the sealed store are session counts per window.

**Context.** Phase 3 (see [PHASE3_REPORT.md](PHASE3_REPORT.md)) is **exploratory**: every accepted 2023–2026 range was examined before and during model development.
- GRU, LSTM, MLP and xgboost_excess were **rejected** as trading strategies.
- The ridge "linear control" is kept as the research baseline. Its pooled rank IC was 0.028, with a 90% CI of −0.000 to 0.061.
- No model beat equal weight at 60% after costs in any fold.

Independent evidence therefore needs data that played no part in development. Two routes exist.

---

## 1. Option A: backward historical regime-robustness experiment

**Design.**
1. Freeze a model, its features, target, trading rule and costs, all developed on 2023–2026.
2. Evaluate it **once** on the sealed 2019–2022 windows.

### 1.1 The chronological reversal

The model is fitted on a **later** market and tested on an **earlier** one. Information that did not exist in 2019–2022 shapes the test:
- **Parameters.** Weights, scaling statistics and selected hyperparameters all come from 2023–2026 data.
- **Design choices.** The feature set, the 10-session horizon, the top-3 rule, the 2×ATR stop and the cost model were chosen by researchers who know how 2019–2022 unfolded: the 2020 COVID crash, the 2021 rally, the 2022 rate cycle. That knowledge cannot be removed from the design, even though the data was never loaded.
- **Market structure.** Post-2022 market features (participation, settlement cycle, tick and fee schedules, index composition) are baked into the model and then applied to an earlier market.

### 1.2 Why it is not a prospective trading simulation

A prospective simulation answers: *"Had this system existed at time t, using only what was known at t, what would it have done next?"* Option A cannot answer that:
- At any 2019–2022 decision date, the model's parameters encode the future relative to that date.
- No one could have traded this model in 2019–2022. Its results describe a counterfactual object, not an achievable track record.

### 1.3 How it differs from ordinary walk-forward validation

| Aspect | Walk-forward (Phase 2/3 folds) | Option A |
|---|---|---|
| Information flow | Train on the past, test on the following period | Train on the future, test on the past |
| Retraining | Periodic, as time advances | None: one static model |
| Measures | Out-of-sample performance under time ordering, including decay | Transfer of a fixed relationship to a different regime |
| Non-stationarity | Faced in the natural direction | Faced in the reversed direction; decay cannot be measured |
| Repeatability | Many folds | **One shot**: the holdout is consumed by a single run |

### 1.4 What can and cannot be concluded

**Can be concluded (weakly):**
- Whether the **sign and rough size** of a frozen ranking relationship, such as rank IC, also hold in a different regime: pre-COVID, the crash, the recovery, and the 2022 rate cycle.
- Whether a result is **specific to 2023–2026**. A clear failure on 2019–2022 is informative **falsifying** evidence against regime robustness.
- Whether the full pipeline (Phase 1 gate, gateway, engine, costs) runs end to end on independent data without errors.

**Cannot be concluded:**
- That the strategy **will be profitable** in the future, or **would have been** profitable in 2019–2022.
- That the model is free of design-level look-ahead (1.1).
- Anything precise. Sample size is small and fragmented (1.5), and only a single pre-registered test is allowed.
- Anything about any second, re-tuned version. Once results are seen, the period is spent.

> **Option A results must never be presented as proof of future profitability, or as an achievable historical track record.** They are a backward historical robustness check of a frozen artefact, and every report must say so in the title and the summary.

### 1.5 Data constraints specific to the sealed store

- **Adjustment windows.** Full-range adjusted access is refused. Evaluation is possible only inside the gate-verified windows: 6 split-adjusted or 9 total-return windows. Phase 3 strategies use total-return-adjusted prices, so the total-return windows apply unless the protocol pre-registers split mode.
- **Burn-in.** Phase 3 models cannot trade for the first 52–72 sessions of a range. A window cannot borrow history from before its start, because that would span the restricting event. The usable sessions per window, after the warm-up and the 11-session target horizon, are:

| Basis | Warm-up 52 | Warm-up 72 |
|---|---|---|
| total (9 windows, 993 sessions) | **495** usable (by window: 13, 19, 57, 0, 0, 194, 23, 69, 120) | **363** usable (0, 0, 37, 0, 0, 174, 3, 49, 100) |
| split (6 windows, 993 sessions) | **615** usable | **503** usable |

  This is about 36–50 independent 10-session periods. That is similar in size to the Phase 3 test data, so statistical power is low (section 3.6).
- **YESBANK, March 2020.** A genuine unadjusted repricing inside a window. It is correct data, but it is an extreme event any metric must handle as pre-registered (no ad-hoc exclusion).
- **Pre-registration.** Membership changes inside windows, and the unadjusted dividends in split mode, must be handled exactly as in Phase 3. That handling must be stated in advance.

## 2. Option B: keep 2019–2022 sealed and pursue forward validation

**Design.**
1. Freeze the research methodology and a specific candidate.
2. Record daily paper decisions from a start date **after** the freeze.
3. Evaluate once at the end.

No broker integration and no live orders: decisions are simulated by the unchanged engine on data ingested after the fact.

### 2.1 Minimum observation period

The minimum detectable mean rank IC is calculated as follows:
- one-sided 5% test, 80% power;
- the daily Spearman IC over about 50 stocks has SD ≈ 0.143 under the null;
- overlapping 10-session targets give about one independent observation per 10 sessions.

These are optimistic approximations: factor correlation increases the true dispersion.

| Forward sessions | ≈ Years | Minimum detectable mean IC |
|---|---|---|
| 120 | 0.5 | 0.103 |
| 250 | 1.0 | 0.071 |
| 500 | 2.0 | 0.050 |
| 1,000 | 4.0 | 0.036 |
| ≈1,400 | 5.6 | 0.030 (close to the linear control's exploratory estimate of 0.028) |

**Proposal:**
- **Minimum 250 sessions** (one full year, covering every results season and one Union Budget).
- A **pre-registered extension to 500 sessions**, decided before the start and not contingent on interim results.
- The 120-session figure from the Phase 3 report is **too short** for any IC near what was observed. At 250 sessions, only a large effect can be confirmed. A null result at 250 sessions is not evidence of no effect, and must be reported as inconclusive unless the CI excludes effects of practical size.

### 2.2 Data collection requirements

1. **Ingestion.** Daily ingestion through the **unchanged Phase 1 pipeline**:
   - bhavcopy;
   - Bc and corporate-actions export, plus MCAP;
   - index levels;
   - NSE Indices circulars for membership.

   Each session must pass the Phase 1 gate. Restricted events must be handled by the same rules: never adjusted by assumption.
2. **Point-in-time discipline.**
   - The signal for date t is computed only from data published by the close of t.
   - A **daily signal file** (ranked list, scores, intended entries) is written, and its SHA-256 committed to an append-only log, **before the next session's open**. This is a commit-then-reveal record.
   - A signal computed late is recorded as missed, never back-filled.
3. **Paper fills.** Fills at the next open, through the unchanged engine, with Phase 2.1 costs and limits. The actual opening prices are recorded as published; no intraday fills are assumed.
4. **Separate storage.**
   - The forward data goes into its own dated range, with its own manifest and checksums.
   - It is kept out of the accepted research ranges until the evaluation is complete. Reuse the sealed-store pattern: a separate database marker and a code-level access boundary.
5. **Logs.** Every run, failure, data correction and missed session is recorded with timestamps.

### 2.3 Model and strategy freeze requirements

The following must be recorded in a pre-registration commit **before the first forward session**:
- **Code:** git commit of the whole repository.
- **Configuration:** TOML file and its SHA-256.
- **Model checkpoints:** SHA-256 of each checkpoint and scaler, and the training-data manifest hash.
- **Environment:** lockfile (Python and package versions, thread count). Phase 3 showed bit-identical reproducibility only on the same environment.
- **Strategy:** feature definitions, the target, the trading rule (top 3, score ≥ 0, 10-session hold, 2×ATR stop, risk sizing) and the portfolio limits (10% per position, 60% invested, 0.5% risk per trade). All unchanged from Phase 3 unless a new rule is pre-registered.
- **Retraining:** **none** for the primary arm. A secondary arm with a fixed refit schedule (e.g. quarterly, expanding window, fixed hyperparameters) is allowed only if it is declared in the pre-registration.
- **Candidates:** an explicit, short list. Phase 3 rejected every network as a trading strategy, so the honest primary candidate is the **linear control as a ranking signal** (an IC test), with the strategy wrapper reported as secondary. Any other candidate needs its own justification and pre-registration.

### 2.4 Benchmark selection

| Benchmark | Role |
|---|---|
| Equal-weight NIFTY 50 constituents, 60% invested, same engine and costs | **Primary**: the bar Phase 3 used |
| Cash | Absolute floor |
| NIFTY 50 Total Return Index, if it is in the NSE daily index file; otherwise the price index, with the dividend gap stated | Market reference |
| The linear control | Research baseline any other candidate must beat |
| A random ranking with pre-registered seeds, same rule and costs | Skill control |

### 2.5 Transaction-cost treatment

- **Primary:** the Phase 2.1 `zerodha_retail` schedule plus 10 bp slippage.
- **Sensitivity:** 25 bp slippage and `flat20`.
- **Statutory rates:** apply the officially published rates in force on each trade date (STT, exchange, SEBI and stamp duty). This rule is fixed in advance, so rate changes are not tuning.
- **Limitation:** paper trading cannot observe market impact, partial fills or queue position, so slippage remains an assumption.

### 2.6 Evaluation metrics

**Primary** (both must pass; fixed in advance):
1. Mean daily rank IC of the candidate's scores against realised 10-session excess returns, with a block bootstrap (10-session blocks) 90% CI. **Pass:** the lower bound is above 0.
2. Net total return against the primary benchmark over the full period. **Pass:** net ≥ benchmark.

**Secondary** (reported, not decisive):
- IC by quarter;
- excess hit rate;
- turnover and costs;
- maximum drawdown;
- net Sharpe ratio;
- concentration of picks;
- comparison with the random control.

**Decision:** PASS only if both primary criteria pass. Otherwise REJECT, or INCONCLUSIVE if the IC interval is too wide to exclude a practically relevant effect. No partial credit, no post-hoc subgroup claims.

### 2.7 Rules against tuning on the forward period

1. No change to code, configuration, model, features, rule, costs or limits during the period. **Any change ends the period**: the clock restarts with a new pre-registration, and the old segment is reported as such.
2. **No performance peeking.** During the period only a data-integrity monitor is visible: gate status, missing sessions, restricted events. Performance metrics are computed once, at the end. If interim monitoring is wanted, it must be pre-registered with an alpha-spending rule and limited to stopping for harm.
3. No early stopping for success.
4. Every candidate and arm that is run is reported, whatever the result.
5. Data corrections (e.g. a late corporate action) are applied by the Phase 1 rules and logged. A correction may not be chosen by its effect on results.
6. The forward data must not enter any training, validation or feature selection until the evaluation report is published.

## 3. Comparison

| Criterion | Option A: backward 2019–2022 | Option B: forward paper period |
|---|---|---|
| Time ordering | **Reversed**: train on the future, test on the past | **Correct**: genuinely prospective |
| Design-level look-ahead | Present: designers know 2019–2022 history | Absent: the future is unknown at freeze |
| Data available | Now (sealed, audited) | Accrues at 250 sessions a year |
| Usable sample | About 360–620 sessions in fragmented windows | Contiguous; as long as you wait |
| Regime diversity | High: crash, recovery, rate cycle | Whatever the next years bring; possibly one regime |
| Costs and fills | Simulated | Simulated, but with real published open prices and current fee schedules |
| Repeatability | One shot, then consumed | Repeatable with new pre-registered periods |
| Claim it supports | Regime robustness of a frozen relationship (weak, one-directional) | Prospective out-of-sample performance (the only route to a profitability claim) |
| Main risk | Over-interpretation as a track record; spending the holdout on a weak candidate | Low statistical power; long wait; operational discipline |

**Scientific value.** Option B is the only design that tests the claim that matters, namely prospective predictive performance net of costs. Option A tests a narrower question, regime transfer. It is useful as a falsification test, but cannot establish profitability. The two are complementary, not substitutes.

## 4. Recommendation

1. **Keep 2019–2022 sealed for now.** Do **not** spend it on the current Phase 3 models. They were already rejected on the exploratory data, so a backward test could not rescue them, and a positive backward result could not be trusted.
2. **Make forward validation (Option B) the primary route to any performance claim.** Pre-register the linear control as a ranking-signal test, plus any genuinely new candidate developed **only** on 2023–2026. Plan for a minimum of 250 sessions, with a pre-registered extension to 500.
3. **Reserve 2019–2022 for one pre-registered regime-robustness experiment (Option A)**, run only when a candidate has earned it: one that is entering or has passed forward validation.
   - Run it with the **identical frozen artefact**, after the Option B freeze.
   - Pre-commit that its result **cannot change** the Option B protocol, so the backward result never becomes tuning information.
   - Report it explicitly as a *backward historical holdout* with the reversal disclosed.
4. **Do not seal it indefinitely.** A holdout that is never used gives no evidence. But it should be used once, for the purpose it suits: robustness, not proof.
5. **No other use that reveals return information.** That includes descriptive regime statistics, "quick looks" and feature-distribution checks involving returns: any such look reduces its value as a holdout. Purely data-engineering work that exposes no returns remains acceptable, for example resolving the blocked corporate actions under an approved data-maintenance change with a new manifest version.

> A backward chronological experiment is **not** recommended, and must not be used, as proof of prospective predictive performance.

## 5. Approvals required before anything in this document is implemented

| Step | Approval needed |
|---|---|
| Build the forward-validation infrastructure: daily ingest schedule, signal commit log, separate forward store and access boundary, evaluator | Separate implementation authorisation (no broker, no live orders) |
| Pre-registration commit: candidates, config and checkpoint hashes, metrics, decision rule, period length and extension | Explicit approval of the pre-registration text before the first forward session |
| Any data-maintenance change to the sealed store (e.g. events 6–8, a cancelled NTPC dividend and re-dated Nestlé listings) | Separate approval; new manifest version; re-run of the gate |
| Opening the sealed store for Option A | A separately approved evaluation protocol, implemented by adding exactly one protocol id to `APPROVED_EVALUATION_PROTOCOLS` in a reviewed commit, with a dedicated evaluator that verifies the manifest SHA-256 first and runs once |
| Any change to Phase 2/3 strategy rules, thresholds or targets for a new candidate | Its own pre-registration and fresh data; not evaluable on 2023–2026 alone |

Until these approvals are given:
- the sealed dataset stays sealed;
- no model or backtest touches 2019–2022;
- no forward-validation infrastructure is built.

**SEALED HOLDOUT PRESERVED — NO MODEL EVALUATION PERFORMED.**
