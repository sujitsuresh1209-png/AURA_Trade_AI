# Phase 3 report: sequence models, stages 3.1–3.3 (exploratory)

Scope: the authorised Phase 3 stages only.
- **Stage 3.1:** data preparation, sequences and scaling; the linear and MLP controls; the
  same-target XGBoost research baseline.
- **Stage 3.2:** GRU.
- **Stage 3.3:** LSTM.

Everything runs on the NIFTY 50 universe and the six accepted ranges, through the Phase 1
gateway and the unchanged Phase 2.1 engine, costs and portfolio limits. Not done: the
Transformer, TFT, PatchTST, ensembles, live or paper trading, broker integration, the
dashboard, and Phases 4 and 5.

> **Validation status: EXPLORATORY.** Every accepted range was examined in Phase 2, and range 6
> was the Phase 2 holdout. No result in this report is independent out-of-sample evidence.
> The configuration loader enforces this: a Phase 3 configuration must declare
> `validation_status = "exploratory"` and cannot name a holdout. Independent validation needs a
> genuinely new period evaluated once under a pre-registered protocol (section 13).

Labels follow the Phase 2 convention:
- **[fact]**: verified from data or code;
- **[assumption]**: a choice fixed in advance;
- **[measured]**: a result on the genuine NSE data.

## Summary

| Question | Answer |
|---|---|
| Did any model meet the pre-registered "promising candidate" rule? | **No.** None beat equal weight at 60% after costs in any test fold. None had a pooled rank IC whose 90% interval excludes zero. **[measured]** |
| Best ranking signal | The **linear control**: pooled rank IC 0.028 (90% CI −0.000 to 0.061). It beat 30 of 30 label shuffles in folds B and C but was worse than 97% of them in fold A. **[measured]** |
| GRU / LSTM | Pooled rank IC 0.005 and 0.014; neither interval excludes zero. Neither beat the linear control. **[measured]** |
| After costs | Every model lost money net in at least two of three folds. Costs were about ₹5,200–9,500 per range on ₹1,00,000, larger than every model's gross edge. **[measured]** |
| Leakage controls | Live and precomputed scores were identical (max diff 0.0) for all 15 model-fold pairs. Truncation tests pass. A retrain gave bit-identical weights. One label-shuffle control (GRU, fold C) scored high; section 6.3 explains it. **[measured]** |
| Verdict | **Reject GRU, LSTM, MLP and the same-target XGBoost as trading strategies.** Keep the linear control as the research baseline any future model must beat. Do **not** proceed to the Transformer on the strength of these results (section 14). |

## 1. Files created and modified

**New**
- `src/aura/models/sequences.py`: per-session inputs, window building, sample sets.
- `src/aura/models/scaling.py`: per-session cross-sectional scaling; the training-fitted robust
  scaler.
- `src/aura/models/predictors.py`: the `SeedAverage` reported model.
- `src/aura/models/linear_baseline.py`: ridge on flattened windows.
- `src/aura/models/xgboost_regressor.py`: the same-target XGBoost baseline (separate from the
  Phase 2 classifier).
- `src/aura/models/deep/__init__.py`, `deep/base.py` (seeding, training, early stopping,
  checkpoints with SHA-256) and `deep/networks.py` (MLP, GRU, LSTM).
- `src/aura/strategies/prediction.py`: `PredictionStrategy`, the shared trading rule, and
  `SequenceModelStrategy`.
- `src/aura/experiments/deep_walk_forward.py`: the Phase 3 driver.
- `experiments/phase3.toml`: the pre-registered configuration.
- Tests:
  - `tests/test_sequences.py`, `tests/test_prediction_strategy.py`,
    `tests/test_deep_models.py`, `tests/test_real_phase3.py`;
  - `tests/legacy_xgboost_strategy.py`: a frozen copy of the Phase 2.1 XGBoost strategy.

**Modified (additions only unless stated)**
- `models/features.py`: `SEQUENCE_FEATURES` and `compute_sequence`. `FEATURES` and `compute`
  are unchanged.
- `models/targets.py`: `excess_forward_returns`.
- `models/evaluation.py`: `daily_rank_ic`, `block_bootstrap_ci`, `ranking_metrics`.
- `experiments/configuration.py`: `load_phase3`.
- `strategies/xgboost_strategy.py`: **refactored** into a thin `PredictionStrategy` subclass.
  Section 3.6 gives the equivalence evidence.
- `cli.py`: `aura research run`.
- `pyproject.toml`: optional extra `dl = ["torch>=2.3"]`.
- `.github/workflows/tests.yml`: installs the CPU torch wheel.
- `tests/test_backtest_gate_architecture.py`: a new rule that only `models/deep/` may import
  torch.

**Not modified**
- The engine, costs, execution, portfolio limits and the gateway.
- The Phase 1 restrictions and accepted ranges.
- The Phase 2 XGBoost model and its results and report.

Checkpoints are in `models/phase3/` and run outputs in `reports/phase3/`; both are gitignored.

## 2. Pre-registration

[fact] `experiments/phase3.toml` was committed in f51e1bc **before** any Phase 3 model touched
real data. All three runs record `code_commit = f51e1bc…` (no uncommitted changes) and
`config_sha256 = b9ba467f8d42e1db…` in their manifests.

It fixes:
- the folds, target, window grid and model grids;
- seeds, the training budget and the inner-validation protocol;
- the trading rule and the "promising" rule.

Nothing was changed after test results were seen. The diagnostics in sections 6.3 and 9 are
additional descriptive analyses; they changed no model or decision.

## 3. Implementation

### 3.1 Inputs and sequences [fact]
- **Per-session inputs:** 24 features.
  - The 20 Phase 2 `FEATURES`, computed by the existing `features.compute`.
  - 4 new bar-shape features: `gap_1` (open / previous close − 1), `oc_ret` (close / open −
    1), `range_pct` ((high − low) / close) and `close_loc` (position of the close in the day's
    range).
  - All are backward-looking and scale-free; tests check truncation and rescaling.
- **Scaling:**
  - **Stock-level features** are scaled per session across that session's index members:
    median and 1.4826 × MAD, clipped at ±5. This uses only that session's data and has no
    fitted parameters.
  - **The three market-level features** (identical across stocks) use a robust median/IQR
    scaler. It is fitted only on the decision sessions being fitted, then stored with the
    model.
- **Window rule:** L consecutive sessions ending at the decision session T, all in the same
  range (one range is processed at a time).
  - The security must be tradable on T: a member with a complete bar, the engine's own
    rule.
  - Every input must be finite. Incomplete windows are dropped, never padded or
    forward-filled.
  - History from before the security joined the index is used when the gateway supplied it.
  - Samples are keyed by `security_id`.
- **One function for both paths:** `sequences.step_values` builds the inputs for the batch
  dataset and for the live strategy (from truncated data).

### 3.2 Target [fact]
- **Definition:** the 10-session open-to-open return (entry at the open of T+1, exit at the
  open of T+11) minus the equal-weight constituent benchmark. This is
  `targets.excess_forward_returns`, built on the existing `targets.forward_returns`.
- **The benchmark** averages the forward returns of the securities that are members on T:
  - leavers count with their forced-exit return (then cash);
  - joiners after T are excluded;
  - members with no forward return (no price at T+1) are left out;
  - a session needs ≥ 80% of its members to have a forward return, otherwise it has no
    benchmark (this removes the range-end tail, where only leavers have one).
- **Training target:** the per-session standardised excess return, clipped at ±5.

### 3.3 Models [assumption: grids fixed in advance]

| Model | Inputs | Grid | Selected configuration (folds A / B / C) |
|---|---|---|---|
| linear (ridge) | flattened window | L ∈ {20, 40} × α ∈ {1, 10, 100, 1000, 10000} | (20, 1) / (20, 10) / (20, 100) |
| MLP | flattened window → 1 hidden layer | L ∈ {20, 40} × hidden ∈ {32, 64} | (20, 32) / (40, 64) / (20, 64) |
| xgboost_excess | last step only (24 inputs), pseudo-Huber, Phase 2 grid | 8 tree settings | depth 3, mcw 5; 100 / 300 / 300 trees |
| GRU | window, last hidden state → linear head | L ∈ {20, 40} × hidden ∈ {32, 64} × layers ∈ {1, 2} | (20, 64, 2) / (40, 32, 1) / (20, 32, 1) |
| LSTM | as GRU | as GRU | (20, 32, 1) / (20, 32, 2) / (40, 32, 2) |

**Network training:**
- Huber loss, AdamW (learning rate 1e-3, weight decay 1e-4), dropout 0.2, gradient clipping
  at 1.0, batch 512.
- At most 60 epochs, with early stopping on validation rank IC (patience 8).
- Selected models have 5.6–61.6 thousand parameters.
- The networks share weights across stocks and have no security embedding.

### 3.4 Selection and final fit [fact]
1. **Inner split:** the fold's training sessions only. The last 20% are validation,
   separated from the fitting sessions by a 16-session gap: a purge of 11 (horizon + 1) plus
   an embargo of 5.
2. **Selection:** each grid point is scored by mean daily rank IC on validation.
3. **Refit:** the selected configuration is refitted on all training samples. Networks train
   for the best validation epoch count, with each of seeds 0–4.
4. **Reported model:** the mean of the 5 seeds' scores (one seed for the deterministic ridge).

### 3.5 Trading rule [assumption, identical for all models]
- **Entries:** at each close, rank the tradable members with a complete window. Buy the top 3
  with predicted score ≥ 0 that are not already held, at the next open.
- **Exits:** after 10 sessions, or at a stop of close − 2×ATR(14).
- **Sizing:** risk-based.
- **Engine:** the engine applies every limit (10% per position, 60% invested, 0.5% risk per
  trade), the Phase 2.1 costs (zerodha_retail, 10 bp slippage) and the accounting invariants.
- **Variants run:** net, gross, flat20 at 10 bp, and zerodha_retail at 25 bp.

### 3.6 `PredictionStrategy` refactor [measured]
The authorisation allowed extracting the XGBoost trading logic only with proof of identical
behaviour. The original class is preserved verbatim as `tests/legacy_xgboost_strategy.py`.
The refactored `XGBoostStrategy` was run against it, and both runs produced identical
equity curves, fills (including the ledger columns), trades, rejections, metrics, scores and
fingerprints. The checks ran:
- on synthetic data: 3 parameter sets × 3 engine variants;
- on genuine range 2: an XGBoost trained on range 1, as in Phase 2.

The original Phase 2 and Phase 2.1 results were not rerun or overwritten.

## 4. Data available to the models [measured]

| Range | Sessions | L = 20 samples (labelled) | Decision sessions (labelled) | L = 40 samples (labelled) |
|---|---|---|---|---|
| 1: 2023-01-02..2024-01-09 | 253 | 10,050 (9,498) | 201 (190) | 9,050 (8,498) |
| 2: 2024-01-10..2025-01-03 | 245 | 9,650 (9,094) | 193 (182) | 8,650 (8,096) |
| 3: 2025-01-06..2025-10-13 | 192 | 7,000 (6,446) | 140 (129) | 6,000 (5,450) |
| 4: 2025-10-14..2025-11-14 | 22 | 0 | 0 | 0 |
| 5: 2025-11-17..2025-12-04 | 14 | 0 | 0 | 0 |
| 6: 2025-12-05..2026-12-03 | 246 | 9,700 (9,148) | 194 (183) | 8,700 (8,148) |

- **Decision sessions** = sessions − 33 (feature warm-up) − (L − 1).
- **Labelled sessions** = decision sessions − 11 (horizon + 1).
- **Overlap:** the 34,186 labelled L = 20 samples overlap heavily. They amount to roughly 68
  non-overlapping 10-session periods.
- **Excluded ranges:** ranges 4 and 5 cannot be test folds.

## 5. Test folds

| Fold | Train | Test | Inner fit end / validation start (L = 20) |
|---|---|---|---|
| A | range 1 | range 2 | 2023-10-05 / 2023-10-31 |
| B | ranges 1–2 | range 3 | 2024-08-07 / 2024-09-02 |
| C | ranges 1–3 | range 6 | 2025-04-07 / 2025-05-06 |

## 6. Prediction results [measured, exploratory]

### 6.1 Test rank IC per fold (mean daily Spearman between score and realised excess return)

| Model | A (range 2) | B (range 3) | C (range 6) | Pooled (90% block-bootstrap CI) |
|---|---|---|---|---|
| linear | −0.014 | **0.053** | **0.052** | 0.028 (−0.000, 0.061) |
| MLP | −0.051 | −0.012 | −0.010 | −0.026 (−0.053, 0.004) |
| xgboost_excess | 0.006 | 0.036 | 0.001 | 0.012 (−0.008, 0.033) |
| GRU | −0.014 | 0.014 | 0.019 | 0.005 (−0.015, 0.034) |
| LSTM | −0.012 | **0.070** | −0.001 | 0.014 (−0.007, 0.041) |

Per-fold 90% intervals exclude zero only for linear B (0.017, 0.080), linear C (0.003, 0.124),
xgboost B (0.003, 0.065) and LSTM B (0.033, 0.118).

**Other metrics, per fold A / B / C:**

| Model | Top-3 vs bottom-3 spread of 10-session excess return | Top-3 hit rate (excess > 0) |
|---|---|---|
| linear | +0.44% / +0.11% / +0.54% | 0.46 / 0.49 / 0.52 |
| MLP | −0.05% / −0.42% / −0.66% | 0.49 / 0.43 / 0.44 |
| xgboost_excess | +0.50% / +0.98% / −0.32% | 0.52 / 0.52 / 0.44 |
| GRU | +0.07% / +0.09% / +0.15% | 0.44 / 0.43 / 0.48 |
| LSTM | +0.75% / +1.38% / −0.53% | 0.49 / 0.58 / 0.44 |

The regression error of every model was **worse** than predicting zero: standardised-target
RMSE 1.00–1.28 against 1.00. The score scale carries no information; only the ranking might.

### 6.2 Validation versus test
Inner-validation rank ICs were much higher than test ICs for the networks. For example:
- GRU fold A: 0.152 on validation, −0.014 on test;
- LSTM fold A: 0.165 on validation, −0.012 on test.

Selecting the best of 8 configurations on 38–100 validation sessions (folds A to C) overfits the
selection. Regimes also shift between ranges.

### 6.3 Label-shuffle controls

| Model | A | B | C |
|---|---|---|---|
| linear | 0.013 | −0.005 | 0.007 |
| MLP | 0.002 | −0.034* | 0.001 |
| xgboost_excess | −0.000 | 0.010 | −0.012 |
| GRU | 0.005 | −0.005 | **0.048*** |
| LSTM | 0.013 | 0.000 | −0.026 |

\* The 90% block-bootstrap interval excludes zero.

**Expected count:** at the 90% level about 1.5 of 15 controls should exclude zero by chance.
Two did, one in each direction.

**The GRU fold C control (0.048) needs explaining**, because it is above the real GRU's 0.019.
These descriptive diagnostics (no model changed) explain it:
- **No route for the test labels.** Test labels never reach any fit. The live check and the
  truncation tests rule out look-ahead in the inputs.
- **Raw factors alone reach this level.** Single raw inputs reach test rank ICs of this size
  in range 6: the 20-session return scores −0.076 (short-term reversal), sma10/sma20 −0.057,
  RSI −0.047. A model trained on noise still outputs some function of the inputs, and any
  incidental tilt towards these factors scores a non-zero IC.
- **The linear control's null is narrow.** Across 30 independent shuffles it has
  mean ≈ 0.000 and sd 0.012–0.016 (5–95%: about ±0.025). A noise-trained GRU can carry larger
  nonlinear tilts, so 0.048 is a large draw but explicable.

**Consequences:**
- The block-bootstrap intervals understate the real noise floor of these comparisons.
- The real GRU's fold C IC (0.019) is indistinguishable from what an untrained-by-signal
  network achieves.
- The linear control's real ICs in B and C (0.053, 0.052) exceed all 30 shuffles. They are,
  however, similar in size to the plain reversal factor (|IC| 0.073 and 0.076), which is
  probably what it learned. In fold A it was worse than 97% of its shuffles.

### 6.4 Live versus precomputed [measured]
For all 15 model-fold pairs, the strategy's in-engine scores, computed each day from data
truncated at that close, equalled the batch scores:
- max abs difference 0.0;
- 5,950–9,650 scores compared per pair;
- no score present on only one side.

The only batch date not scored live is each range's last session: the engine does not call
the strategy there, because positions are liquidated.

## 7. Portfolio results [measured, exploratory]

The ₹1,00,000 initial capital and the Phase 2.1 limits and costs apply throughout. Ranges are
never joined.

### 7.1 Total return per range, net (zerodha_retail, 10 bp slippage)

| Strategy | Range 2 | Range 3 | Range 6 |
|---|---|---|---|
| NIFTY 50 price index (reference) | +10.68% | +6.53% | −1.95% |
| Cash | 0.00% | 0.00% | 0.00% |
| Equal weight 100% (capped at 60%) | +6.98% | +5.72% | +0.57% |
| **Equal weight 60%** | **+2.01%** | **+3.09%** | **+0.28%** |
| Rule-based swing | −14.00% | −7.80% | −2.42% |
| linear | −7.91% | −0.38% | −5.09% |
| MLP | −8.36% | −2.39% | −17.94% |
| xgboost_excess | −7.80% | −2.86% | −11.18% |
| GRU | −6.89% | +0.42% | −6.74% |
| LSTM | −8.40% | −3.47% | −0.81% |

For reference, the Phase 2 XGBoost classifier (rejected, not retrained) lost −10.43%, −10.55%
and −19.72% on the same ranges (Phase 2.1 diagnostic figures). It used a different target and
horizon, and its range 6 model also trained on ranges 4–5.

### 7.2 Gross (no costs, no slippage)

| Strategy | Range 2 | Range 3 | Range 6 |
|---|---|---|---|
| Equal weight 60% | +2.48% | +3.69% | +0.87% |
| linear | +0.42% | +3.45% | +0.89% |
| MLP | −2.07% | +4.08% | −6.26% |
| xgboost_excess | +3.77% | +8.56% | +0.79% |
| GRU | +2.74% | +5.46% | +5.58% |
| LSTM | −1.38% | +3.07% | +4.09% |

Before costs, GRU and xgboost_excess beat equal weight 60% in two or three of three ranges.
**Costs reverse every one of these.**

### 7.3 Turnover and costs per range, net

| Strategy | Trades | Turnover (× capital) | Costs (₹) | Max drawdown | Sharpe |
|---|---|---|---|---|---|
| Equal weight 60% | 24–31 | 0.24–0.33 | 473–598 | −1.7% to −3.2% | 0.10–1.18 |
| linear | 164–239 | 9.5–13.3 | 6,494–9,222 | −5.3% to −14.2% | −0.76 to −0.02 |
| MLP | 129–253 | 7.7–13.5 | 5,201–9,507 | −5.2% to −20.8% | −2.58 to −0.52 |
| xgboost_excess | 163–253 | 9.7–13.6 | 6,568–9,393 | −5.3% to −15.3% | −1.44 to −0.44 |
| GRU | 124–250 | 8.0–13.5 | 5,285–9,343 | −2.8% to −11.3% | −0.78 to 0.12 |
| LSTM | 163–226 | 9.4–13.1 | 6,412–9,026 | −5.5% to −11.6% | −1.07 to −0.06 |

At a 10-session horizon the rule turns over its capital 8–14 times per range. With delivery
STT of 0.1% on each side plus slippage, that costs 5–9% of capital per range. The 10-session
horizon halved the Phase 2 turnover (21–24×), but not by enough.

### 7.4 Cost sensitivity, net total return

| Strategy | flat20, 10 bp (R2 / R3 / R6) | zerodha_retail, 25 bp (R2 / R3 / R6) |
|---|---|---|
| Equal weight 60% | +1.94 / +3.00 / +0.20 | +1.94 / +3.00 / +0.07 |
| linear | −14.13 / −5.21 / −13.22 | −13.11 / −5.27 / −13.06 |
| MLP | −9.35 / −2.26 / −16.40 | −10.78 / −2.33 / −19.31 |
| xgboost_excess | −6.99 / −4.35 / −12.03 | −9.77 / −6.37 / −14.54 |
| GRU | −12.38 / −4.75 / −11.93 | −10.36 / −6.33 / −11.44 |
| LSTM | −12.52 / −4.86 / −5.59 | −12.39 / −5.44 / −3.23 |

### 7.5 Common evaluation window (secondary diagnostic)
The models cannot trade until the feature warm-up plus window is complete: 52–72 sessions
into each range. The benchmarks are invested from session 1.

Returns measured from one common start per range (the latest first-scored date across the
five models: 2024-03-26, 2025-04-23 and 2026-03-20) give, **net**:

| Strategy | Range 2 | Range 3 | Range 6 |
|---|---|---|---|
| Equal weight 60% | +0.77% | +1.60% | +1.13% |
| linear | −7.91% | −0.48% | +3.45% |
| GRU | −6.89% | +0.42% | +1.40% |
| LSTM | −8.40% | −2.89% | −0.81% |

Ranges 2 and 3 are unchanged in conclusion. In range 6 the linear control and GRU are ahead of
equal weight 60% over this sub-window, but behind equal weight 100% (+4.18%).

This view starts some models mid-position and omits their earlier trades in that range. It is
**not** the pre-registered comparison and changes no decision. (The `return_from_common_start`
column in each run's own `summary.csv` uses a start computed within that run only.)

## 8. Pre-registered "promising candidate" rule

| Condition | linear | MLP | xgboost_excess | GRU | LSTM |
|---|---|---|---|---|---|
| 1. Net ≥ equal weight 60% and ≥ cash in every fold | ✗ (0 of 3) | ✗ (0 of 3) | ✗ (0 of 3) | ✗ (0 of 3) | ✗ (0 of 3) |
| 2. Pooled rank IC > 0 with a 90% CI excluding 0 | ✗ (lower −0.000) | ✗ | ✗ | ✗ | ✗ |
| 3. Pooled IC above linear and xgboost_excess | n/a | ✗ | n/a | ✗ | ✗ |
| 4. Condition 1 under both sensitivity variants | ✗ | ✗ | ✗ | ✗ | ✗ |
| **Promising?** | **No** | **No** | **No** | **No** | **No** |

## 9. Regime and security breakdown (descriptive)

### 9.1 Pooled rank IC by regime at the decision date
Regimes are defined as:
- **Trend:** NIFTY 50 close above or below its 20-session average.
- **Volatility:** trailing 20-session index volatility above or below its median over the
  evaluated dates.

| Model | Trend down | Trend up | High volatility | Low volatility |
|---|---|---|---|---|
| linear | 0.079 | −0.008 | −0.002 | 0.058 |
| MLP | −0.001 | −0.043 | −0.067 | 0.015 |
| xgboost_excess | 0.015 | 0.009 | 0.002 | 0.021 |
| GRU | 0.017 | −0.003 | −0.017 | 0.027 |
| LSTM | −0.009 | 0.029 | 0.012 | 0.016 |

- **Linear:** its signal is concentrated in down-trending, low-volatility sessions, which is
  consistent with short-term reversal.
- **Per fold:** splits are noisy and change sign between folds; they are not a basis for any
  rule.

### 9.2 Concentration of the top-3 picks
The five most-picked securities account for 17–21% of each model's top-3 picks. None depends
on one stock. Frequent picks (e.g. SHRIRAMFIN, ADANIENT, TECHM) earned mixed excess returns.
All picks fall within ranges the gateway accepts, so the restricted corporate-action windows
are never inside a window.

## 10. Computational requirements [measured]
- **Hardware:** 4-core CPU container, no GPU; PyTorch 2.15 (CPU), 4 threads; Python 3.13.18.
- **Run times:**

  | Run | Wall time | Notes |
  |---|---|---|
  | Stage 3.1 (linear, MLP, xgboost_excess, 3 folds, all benchmarks and variants) | about 13 min | |
  | GRU | about 22 min | network fitting about 4–5 min per fold (8-point grid + 5 seeds + shuffle control) |
  | LSTM | about 48 min | fold A was slowed by concurrent diagnostics; folds B and C took about 6 and 9 min |

- **Epoch time** at the largest configuration (27k samples): GRU about 3.5 s, LSTM about 5 s,
  MLP about 0.15 s.
- **Disk:** checkpoints total 7.4 MB (under 1 MB each); outputs 33 MB.
- **Memory:** process memory stayed small (about 0.2 GB observed at start; peak not
  recorded).
- **GPU and cloud:** no GPU or cloud service was used or needed.

## 11. Testing and verification [measured]
**Test suite:**
- 359 tests passed, 45 skipped without the real database. Previously 320 passed: 39 new
  synthetic tests.
- With the genuine database: 45 real-data tests (39 existing + 6 new).
- Lint: 59 findings, the unchanged pre-Phase-2 baseline; no new findings.

**New synthetic tests:**
- excess-target arithmetic, the coverage rule and leaver early exits;
- bar-shape features: backward-looking and scale-free;
- step inputs unchanged under truncation, and a planted look-ahead is caught;
- windows complete, never padded, never crossing ranges;
- a missing price drops every window through it;
- joiners scored only as members (with pre-join history); leavers never scored after leaving;
- relistings keyed by `security_id` start fresh;
- cross-sectional scaling uses only the same session's members;
- the market scaler is unaffected by test extremes;
- the inner split has the 16-session gap;
- the label shuffle preserves each session's targets;
- configuration: holdout keys, non-exploratory status, non-accepted ranges, backwards folds,
  and Transformer / TFT model entries are all refused;
- network shapes, seeded determinism, learning a toy signal, early stopping restoring the best
  epoch, checkpoint round trip with hashes;
- the model fitter end to end;
- XGBoost refactor equivalence;
- live equals precomputed for the sequence strategy, and the live check raises on a 1e-3
  discrepancy;
- a "buy everything" model cannot exceed the engine's limits;
- no scores before a complete window;
- torch is imported only in `models/deep/`.

**New real-data tests:**
- sample counts follow the warm-up / window / horizon formula, and ranges 4–5 give none;
- excess returns average zero over each session's constituents;
- a real leaver's early exit is labelled inside the benchmark;
- a range crossing the ITC demerger raises before the sequence builder;
- XGBoost refactor equivalence on range 2;
- a linear-control fold end to end with the live check and the accounting invariants.

**Reproducibility:** retraining the fold A GRU and MLP seed-0 final models from scratch gave
bit-identical weights (SHA-256 `7fc98b53…` and `ba009a18…`, as recorded in the manifests).

**Clean clone and CI:**
- A fresh clone of f51e1bc, installed with `.[dev,dl]`, passed the suite (359 passed).
- CI on f51e1bc: success. The final commit is recorded in section 16.

## 12. Known limitations
1. **Exploratory only.** All six ranges were examined before Phase 3, and range 6 was the
   Phase 2 holdout. None of these results is independent out-of-sample validation.
2. **Very little data.** There are about 68 non-overlapping 10-session periods and only three
   evaluable test folds; ranges 4 and 5 are too short. Statistical power is low.
3. **Confidence intervals understate uncertainty.** The block bootstrap (blocks of 10
   sessions) does not capture regime dependence or model-induced factor tilts (section 6.3).
4. **Validation overfitting.** The best of up to 10 configurations on 38–100 validation
   sessions; validation ICs did not carry over to test.
5. **Warm-up handicap.** Models cannot trade for the first 52–72 sessions of each range, while
   the benchmarks can (section 7.5).
6. **Refit on all training data uses the validation-chosen epoch count.** The more recent
   validation sessions are included in the final fit, so the final model is not the one that
   was validated.
7. **Fixed trading rule.** Top 3, score ≥ 0, a 10-session hold and a 2×ATR stop were fixed
   in advance and not optimised. Another rule might trade less, but tuning it on these ranges
   would be snooping.
8. **Reproducibility is environment-specific.** Bit-identical results hold for the same
   machine, library versions and thread count; another CPU or a GPU may differ slightly.
9. **Phase 2.1 limitations carry over.** Broker and most statutory charges are
   secondary-sourced; returns are pre-tax; T+1 settlement is not modelled.
10. **Price-return index.** The NIFTY 50 reference is a price index (no dividends), while the
    strategies use total-return-adjusted prices.

## 13. What independent validation would need
Unchanged from the plan; neither route is authorised yet.
- **(a) Backward sealed holdout.** A Phase 1 extension to about 2019–2022 under the same
  audited process, sealed in code until a single pre-registered final evaluation.
- **(b) Forward sealed period.** Commit a pre-registration (code, configuration and checkpoint
  hashes, rule, metrics, decision rule), then accumulate at least 120 new sessions. They are
  validated by the Phase 1 gate and evaluated once.

## 14. Conclusions and recommendation
- **Stages 3.1–3.3 are implemented and verified.**
  - The pipeline, the leakage controls (live equals precomputed exactly, truncation tests,
    label-shuffle controls with an explained outlier), training-only scaling, chronological
    selection with purge and embargo, seeded and hashed checkpoints, and the reproducible
    retrain all work as specified.
  - Every model trades only through the unchanged engine, limits and costs.
- **The models do not work as trading strategies on this data.**
  - No model beat equal weight 60% after costs in any fold.
  - No pooled ranking signal is distinguishable from zero at 90%.
  - GRU and LSTM do not beat a ridge regression on the same inputs.
  - This is the negative result the plan anticipated: about 34,000 overlapping samples are
    not enough for sequence networks to find a cross-sectional edge that survives 0.2%
    round-trip STT plus slippage at a 10-session holding period.
- **Model decisions:**
  - **Rejected as trading strategies:** GRU, LSTM, MLP, xgboost_excess.
  - **Kept as the research baseline:** the linear control (ridge on scaled windows). Any future
    model must beat it on rank IC and on net portfolio results.
- **Transformer (Stage 3.4): not recommended now.** It needs more data than the GRU and LSTM,
  which already failed to beat a linear model. Better next steps, each needing your approval:
  - more genuine data (13a or 13b);
  - a lower-turnover use of the ranking: a longer horizon, or rebalancing a held portfolio
    only when ranks change materially. This is a change of trading rule, so it would itself
    need pre-registration and fresh data to evaluate.
- **Ensembles: not implemented.** The individual models show no useful predictive or
  portfolio performance, so an ensemble has nothing reliable to combine. If one is wanted
  later, the methodology proposed for review is:
  - plain averaging of standardised scores across the GRU, LSTM, linear and xgboost_excess
    models (no fitted weights, so nothing to leak);
  - only then, if averaging helps, logistic or ridge stacking fitted on inner-validation
    (out-of-fold) predictions only;
  - kept only if it beats its best component by more than the path-sensitivity margin in
    every fold, net.

## 15. Reproducibility commands

```bash
pip install torch --index-url https://download.pytorch.org/whl/cpu
```

```bash
pip install -e ".[dev,dl]"
```

```bash
aura research run --models linear,mlp,xgboost_excess --tag stage1
```

```bash
aura research run --models gru --tag stage2_gru
```

```bash
aura research run --models lstm --tag stage3_lstm
```

```bash
AURA_REAL_DATABASE_URL=postgresql://.../aura_real pytest -m realdata tests/test_real_phase3.py
```

Each run writes `reports/phase3/phase3_v1_<tag>/` and `models/phase3/phase3_v1_<tag>/`:
- `manifest.json`: configuration and hash, code commit, library versions, ranges with data
  hashes, per-fold selection grid, split dates, checkpoint paths with file and weights
  SHA-256, test metrics, label-shuffle metrics and live-check results;
- `summary.csv`, `predictions.csv`, `dataset_summary.csv`;
- per-strategy equity, fills, trades and rejections.

## 16. Stage acceptance

| Stage | Acceptance criteria | Met? |
|---|---|---|
| 3.1 Data, sequences, scaling, target, controls, configuration, tests | Leakage tests pass; sample counts reconcile; controls evaluated on folds A–C; no duplicated features, targets or backtesting | **Yes** |
| 3.2 GRU | Reproducible; live equals precomputed; benchmarks in the same run; reported honestly | **Yes** (the model itself is rejected) |
| 3.3 LSTM | Same framework, data, folds, costs and rule as the GRU | **Yes** (the model itself is rejected) |
| Same-target XGBoost | Separate from the Phase 2 results, which are not altered | **Yes** (rejected) |

Code commit for all runs: f51e1bc. Report commit: the commit that adds this file (see the
branch history).
