# Phase 8: Model Inventory, Selection and Freeze Specification (Planning Only)

**Status:** planning document. Nothing here has been implemented, frozen or run.
- No model, strategy, cost, limit or historical result was changed.
- No forward data exists yet.
- The sealed 2019–2022 dataset was not accessed.

Companion documents:
- [PHASE8_FORWARD_PAPER_TRADING_PLAN.md](PHASE8_FORWARD_PAPER_TRADING_PLAN.md): architecture, logging, execution, risk and failure handling;
- [PHASE8_EVALUATION_METRICS.md](PHASE8_EVALUATION_METRICS.md): metrics and statistics.

Facts below are labelled **[fact]** (read from code, reports or files at commit `5cda9e0`) or **[proposal]** (a choice for approval).

---

## 1. Inventory of existing Phase 2 and Phase 3 strategies and models

All results are **exploratory**. Every accepted 2023–2026 range was examined during development, so none is independent evidence.
- Sources: [PHASE2_REPORT.md](PHASE2_REPORT.md) sections 8, 14 and 15; [PHASE3_REPORT.md](PHASE3_REPORT.md) sections 6–8 and 14.
- Net figures use the `zerodha_retail` costs, 10 bp slippage and ₹1,00,000 capital.

| # | Strategy / model | Phase | Type | Inputs and target | Trading rule | Key evidence **[fact]** | Status |
|---|---|---|---|---|---|---|---|
| 1 | NIFTY 50 price index | 2 | Reference | Official NSE index level | none (not investable) | R2 +10.68%, R3 +6.53%, R6 −1.95% | Reference only (price return: no dividends) |
| 2 | Cash | 2 | Benchmark | — | — | 0% | Benchmark |
| 3 | Equal weight 100% (capped at 60% in Phase 3 runs) | 2 | Benchmark | Membership only | Monthly rebalance, 20% band | Net R2 +6.98%, R3 +5.72%, R6 +0.57% | Benchmark |
| 4 | **Equal weight 60%** | 2/3 | Benchmark strategy | Membership only | Monthly rebalance to 60% invested, 20% band, whole shares | Net R2 +2.01%, R3 +3.09%, R6 +0.28%. Robust to cost variants (+0.07% to +3.00%) | Primary benchmark |
| 5 | Rule-based swing | 2 | Rules (fixed in advance) | SMA, RSI and 5-session return rules, plus a NIFTY market filter | Top by 20-session return; 2×ATR stop; exits by SMA10, stop or 10 sessions | Net R2 −14.00%, R3 −7.80%, R6 −2.42%. "No edge after costs" | Rejected |
| 6 | Phase 2 XGBoost classifier | 2 | ML (classification) | 20 features; label = 5-session open-to-open return > 0.5% | Probability ≥ 0.5, top 3, 5-session hold, 2×ATR stop | Holdout (R6) −22.15% net; ROC-AUC 0.461–0.517 | **Rejected** as a trading strategy |
| 7 | linear (ridge on flattened windows) | 3 | ML (regression), "linear control" | 24 features × L sessions; 10-session excess-return target | Phase 3 shared rule: top 3, score ≥ 0, 10-session hold, 2×ATR stop | Rank IC A −0.014, B 0.053, C 0.052; pooled 0.028 (90% CI −0.000, 0.061). Beats 30/30 shuffles in B and C, but worse than 97% of them in A. Net R2 −7.91%, R3 −0.38%, R6 −5.09%. Likely a short-term-reversal tilt | **Kept as the research baseline. Not a trading strategy** |
| 8 | MLP | 3 | ML | as 7 | as 7 | Pooled IC −0.026; net −8.36% / −2.39% / −17.94% | Rejected |
| 9 | xgboost_excess (regressor) | 3 | ML | last step, 24 inputs | as 7 | Pooled IC 0.012 (−0.008, 0.033); net −7.80% / −2.86% / −11.18% | Rejected |
| 10 | GRU | 3 | ML (sequence) | as 7 | as 7 | Pooled IC 0.005 (−0.015, 0.034); net −6.89% / +0.42% / −6.74% | Rejected |
| 11 | LSTM | 3 | ML (sequence) | as 7 | as 7 | Pooled IC 0.014 (−0.007, 0.041); net −8.40% / −3.47% / −0.81% | Rejected |

**Saved artefacts [fact].**
- Location: `models/phase3/` (gitignored), 63 files: per fold A/B/C, 5 seeds for each network or XGBoost model, 1 for the ridge. SHA-256 of the sorted list of every file's checksum: `22c7bb9dfc2f…8ac50`.
- Fold C artefacts are trained on ranges 1–3 (2023-01-02..2025-10-13), for example:
  - `linear_seed0.pkl`: `73c488c88ecdb9c87283538026d708a0a0c2180ee48b94e19f22069ec019178a`;
  - GRU seeds 0–4: `ec35a504…`, `c859403e…`, `a27f4164…`, `eb17801b…`, `db25a9ee…`;
  - LSTM seeds 0–4: `37c07054…`, `dbd54733…`, `8bccb204…`, `85ae46ae…`, `73b97753…`.
- No Phase 2 XGBoost checkpoint is saved: it was refitted per range.

**Configuration and cost files [fact]:**

| File | SHA-256 |
|---|---|
| `experiments/phase2.toml` | `05b8dc80c7eb7db8f4dfe4a771a990ccaf04d9c6e4434f1c004313e70200cdc2` |
| `experiments/phase3.toml` | `b9ba467f8d42e1db1d116631934ea3de95b7e5ef0f5d6d17e886f5f413b0e760` |
| `reference/costs/statutory_rates.csv` | `96b85dbd05b6530fc326b7430965738e7c04715223a739b23618ac1f58e7e96c` |
| `reference/costs/broker_profiles.csv` | `0f545a4f8ae3de916320fc72b770a6edb1dc6e5c3aba0a048660daa694bf533b` |
| `reference/costs/source_register.csv` | `e4f16e48b6fa7c46debf88f1abb43b5952cbd11eff55a0ac73c31853d82941a2` |

**Environment [fact].** Python 3.13.18; numpy 2.5.3; pandas 3.0.5; scikit-learn 1.9.1; xgboost 3.4.1; torch 2.15.0 (CPU).

## 2. Selection recommendation

**Criteria.** I did not use the highest backtest return. Each candidate was judged on:
1. evidence of a ranking signal that is consistent across folds and beats its label-shuffle controls;
2. net results against equal weight 60% under every cost variant;
3. simplicity and the number of degrees of freedom tuned on the data;
4. whether a failure could be told apart from noise within 250–500 forward sessions.

**Findings:**
- **No AURA predictive strategy meets a credible bar.**
  - Every model-driven strategy (items 5–11) lost money net in at least two of three test ranges, and in all three for the linear control.
  - None beat equal weight 60% in any fold.
  - Costs (about ₹5,200–9,500 per range) exceed every model's gross edge.
- **The only model with a borderline signal is the linear control.** Its ranking (IC about 0.05 in two of three folds) is probably a short-term-reversal tilt (the raw 20-session return alone had IC −0.076 in range 6), and fold A contradicts it.
- **Its trading wrapper (top 3, 10-session hold) is what fails:** turnover times Indian delivery costs.

### Recommendation [proposal]

| Track | What | Orders | Purpose |
|---|---|---|---|
| **Paper portfolio: the single strategy entering forward paper trading** | **Equal weight 60%** (item 4), unchanged | Yes (simulated only) | A simple, low-turnover benchmark strategy with no fitted parameters. It validates the forward data, execution, cost and ledger machinery on real prospective sessions, and gives the bar any future AURA strategy must clear. |
| **Shadow signal (non-trading)** | The **frozen linear control, fold C artefact** (`linear_seed0.pkl`, L = 20, α = 100), scored daily on the forward data | **None** | A pre-registered prospective test of the only signal with borderline evidence (rank IC). Passing it is the precondition for any later, separately approved, low-turnover AURA strategy. |

**No AURA model-driven trading strategy should enter forward paper trading now.** Doing so would mostly measure cost drag on a signal that has not shown an edge. It would also use up a year or more of prospective data that a properly developed candidate would need.

**This means the objective's question, whether a frozen AURA strategy earns positive risk-adjusted returns after costs, would not be tested on a model strategy in this round.** That is deliberate: no candidate currently justifies it.

**Alternatives for your decision:**

| Option | Description | Assessment |
|---|---|---|
| **R (recommended)** | Equal weight 60% paper portfolio, plus the shadow linear signal | Honest. Cheap. Produces a clean prospective IC test and a validated forward pipeline. |
| A1 | Paper-trade the linear control with the Phase 3 rule (top 3, 10-session hold, 2×ATR stop) as the single strategy | Directly tests an AURA strategy, but the expected outcome is negative (net loss in all three folds; costs exceed edge). If chosen, the shadow IC test still runs. |
| A0 | No deployment: no paper portfolio, no shadow signal | Valid if you prefer to wait for a new candidate. It forgoes prospective data collection. |

The rejected models (items 5, 6, 8–11) are **excluded**. Re-admitting any of them would need new evidence, not a re-reading of these results.

## 3. Freeze specification (contents for track R; A1 differences noted)

Every item is recorded in the **freeze manifest** (section 4), with a SHA-256 where it is a file.

| Item | Frozen value |
|---|---|
| Selected prediction model | Shadow signal: `linear` (ridge on flattened scaled windows), fold C artefact, seed 0. No retraining. Paper portfolio: none (no model). |
| Model weights and checksum | `models/phase3/phase3_v1_stage1/foldC/linear_seed0.pkl`, SHA-256 `73c488c88ecdb9c87283538026d708a0a0c2180ee48b94e19f22069ec019178a`. The pickle includes the fitted market-feature scaler. It is loaded only after its checksum is verified. |
| Feature definitions | `aura.models.features.FEATURES` (20) plus the four bar-shape features of `SEQUENCE_FEATURES` (24), via `sequences.step_values`, at the source commit. Per-session cross-sectional median/MAD scaling clipped at ±5; market features use the stored robust scaler; window L = 20; no padding or forward fill. |
| Prediction target | Per-session standardised 10-session open-to-open excess return over the equal-weight member benchmark, clipped at ±5 (`targets.excess_forward_returns`). Used only to **evaluate** the shadow signal; never refitted. |
| Signal generation | At session T's close, using only data ingested and gated for T: score every tradable member with a complete window; the score is the model output. All scores are logged. |
| Trading strategy | Track R: `EqualWeight(invested_fraction=0.60, band=0.20)`. Track A1 (if chosen): `PredictionStrategy`, top_k = 3, min_score = 0, horizon = 10. |
| Entry conditions | R: rebalance at the close of the first forward session and of the last session of each calendar month; target = 0.60 × equity / number of tradable members; trade holdings more than 20% from target. A1: top 3 non-held members with score ≥ 0. |
| Exit conditions | R: sell non-members; trims at rebalance. A1: after 10 sessions, or at the 2×ATR(14) stop (gap → open fill). |
| Position sizing | R: equal target value in whole shares (a buy below one share is rejected). A1: risk budget 0.5% × equity / stop distance. Both are then capped by the engine. |
| Portfolio limits | Unchanged `PortfolioConstraints`: max 10% of equity per stock, max 60% invested, 0.5% risk per trade, initial capital ₹1,00,000. |
| Risk-management rules | Existing engine controls, plus the forward risk overlay in the plan document, section 6. The overlay is **restrictive only**: each control's parameters are frozen here at approval. |
| Transaction-cost assumptions | `CostModel(broker="zerodha_retail", product="delivery")` with the dated statutory schedule and broker profiles (checksums above). Slippage 10 bp per side; 25 bp and `flat20` as sensitivity. Statutory rates in force on each trade date. |
| Benchmark | Primary: equal weight 60% (for A1), run by the same engine. Market reference: the NIFTY 50 price index (official). Total-return reference: NIFTY 50 TRI if a verified official source is ingested (it is **not** in `ind_close_all`; to be verified). Cash. |
| Trading universe | NIFTY 50 point-in-time membership from NSE Indices circulars, with effective dates as in Phase 1. Only members that are tradable on the execution session. |
| Data sources | Phase 1 sources, unchanged: NSE CM bhavcopy (UDiFF), PR bundles (Bc and announcements), the corporate-actions export or API, MCAP, `ind_close_all` index levels, the NSE holiday master, and NSE Indices press releases. Every file is stored raw with URL, time and SHA-256. |
| Code and environment | Source commit hash; lockfile of all packages; Python version; thread count (`OMP_NUM_THREADS=1`); container image digest. |

## 4. Freeze procedure [proposal]

1. **Approval.** You approve this specification, the plan and the metrics documents, including all parameter values marked [proposal].
2. **Implementation.** The forward infrastructure is implemented and tested under a separate authorisation, without touching the frozen items.
3. **Dry run.** At least 10 sessions of shadow operation, after the end of the accepted data, as an **integrity rehearsal**. Integrity reports only: no performance figures are computed or viewed, and these sessions are **excluded** from the evaluation.
4. **Freeze manifest.** `forward/freeze_manifest.json` lists:
   - every frozen item (section 3), with the SHA-256 of each file (model, configs, cost tables, reference files, lockfile, the source tree as `git ls-files` checksums);
   - the parameter values;
   - the evaluation length (section 5 of the metrics document);
   - the decision rules.

   The manifest's own SHA-256 is its identifier.
5. **Pre-registration commit.**
   - The manifest, plus a short pre-registration text (hypotheses, metrics, decision rules, extension rule), is committed on a dedicated branch and pushed.
   - The git commit and the GitHub push time are the external timestamp.
   - The tag `forward-v1-prereg` names it.
   - **The first evaluated session is the first full session after this push.**
6. **Runtime verification.** Every daily run re-verifies the manifest: file checksums and code tree. It refuses to emit signals on any mismatch, logging an incident (plan document, section 8).
7. **No change after freeze.** Any change to a frozen item ends evaluation v1. Restarting requires a new manifest, a new pre-registration and a new start date. Sessions under the old version are reported separately and never pooled.

## 5. What is explicitly not frozen

- **Data.** It accumulates by design, but only through the frozen pipeline and gate. Corrections follow the Phase 1 rules and are logged (plan document, section 4).
- **Statutory rates.** The dated schedule is extended when an official change takes effect. This follows a rule fixed in advance; it is not tuning, and each change is logged with its source.
- **Membership.** It follows official NSE Indices circulars.

None of these may be chosen or altered in response to results.

**No implementation or model evaluation was performed in preparing this document.**
