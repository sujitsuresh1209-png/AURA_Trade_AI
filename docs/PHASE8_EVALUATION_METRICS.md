# Phase 8: Evaluation Metrics and Statistical Methodology (Planning Only)

**Status:**
- Pre-registration draft; nothing implemented or computed.
- No forward data exists yet.
- No metric in this document was calculated on any data.
- The sealed 2019–2022 dataset is excluded from every step.

Companions:
- [PHASE8_FORWARD_PAPER_TRADING_PLAN.md](PHASE8_FORWARD_PAPER_TRADING_PLAN.md);
- [PHASE8_MODEL_FREEZE_SPEC.md](PHASE8_MODEL_FREEZE_SPEC.md).

**These metrics are for a single, final evaluation.** During the evaluation:
- no metric is computed, viewed or used to change anything;
- only the integrity monitor runs;
- strategy and model optimisation on these metrics is prohibited.

---

## 1. Evaluation length and timing

| Item | Rule [proposal] |
|---|---|
| Minimum | 250 actual NSE trading sessions with committed decisions |
| Planned length | **500 sessions, pre-committed now.** The extension to 500 is decided in the pre-registration, not at session 250, so no result can influence it |
| Final analysis | Once, after session 500 and after the ledger has been verified |
| Session 250 | Integrity-only report: coverage, incidents and ledger verification. No returns, IC or P&L |
| Early stopping | None for performance. A stop only for validity reasons (plan document, section 8), which leads to a **compromised** report, never a performance claim |

**Why 500 and not 250.** These are approximations (one-sided 5% test, 80% power; daily cross-sectional Spearman SD about 0.143 for 50 stocks; about one independent observation per 10 sessions for a 10-session target). They are optimistic, because factor correlation widens the true dispersion.

| Sessions | Minimum detectable mean rank IC |
|---|---|
| 250 | about 0.071 |
| 500 | about 0.050 |

The linear control's exploratory IC was 0.028–0.053. 250 sessions could confirm only an effect larger than any seen. 500 sessions can confirm an effect of the size seen in its two good folds. Neither can confirm 0.028 (about 1,400 sessions would be needed), and the report must say so.

## 2. Primary and secondary metrics

**Primary metrics decide the outcome. Everything else is secondary and descriptive.** The primaries are kept to one per track to limit multiplicity.

| Track | Primary metric | Hypothesis (one-sided) | Pass rule |
|---|---|---|---|
| **S: shadow signal (linear control)** | **Mean daily rank IC**: the Spearman correlation between the session-T score and the realised 10-session open-to-open excess return (T+1 → T+11) over the equal-weight member benchmark, averaged over the evaluated sessions | H1: mean IC > 0 | Lower bound of the 90% block-bootstrap CI > 0 **and** the point estimate ≥ 0.02 (a practical-size floor) |
| **P: equal weight 60% paper portfolio** | None that tests skill. It is a benchmark strategy. Its acceptance is **operational** (section 5) | — | — |
| **A1, if chosen: linear top-3 strategy** | **Net benchmark-relative return**: cumulative net return of the strategy minus that of equal weight 60%, run by the same engine with the same costs on the same sessions | H1: relative return > 0 | Lower bound of the 90% block-bootstrap CI of the mean daily relative return > 0, **and** mean IC passing as for S |

**Secondary metrics (reported for every track, decide nothing).** Each is defined on the evaluated sessions.

| Metric | Definition |
|---|---|
| Net cumulative return | E_end / E_start − 1, after all costs and slippage |
| Benchmark-relative return | Net cumulative return minus the benchmark's, for each benchmark: equal weight 60%, the NIFTY 50 price index, cash, and the NIFTY 50 TRI if a verified source is ingested |
| CAGR | (E_end / E_start)^(248 / sessions) − 1, with 248 sessions per year as a fixed convention. **Reported only if ≥ 250 sessions**; marked "annualised from N sessions" |
| Maximum drawdown | max over t of (1 − E_t / max_{s≤t} E_s), on daily closing equity |
| Sharpe ratio | mean(r_d) / sd(r_d) × √248, on daily net returns. **Risk-free rate 0** (reported as Sharpe at rf = 0), plus the information ratio against equal weight 60% |
| Sortino ratio | mean(r_d) / downside deviation × √248, downside deviation = √mean(min(r_d, 0)²) |
| Turnover | Σ traded value / mean equity, per year; and per trade |
| Transaction costs | Itemised totals (brokerage, STT, exchange, SEBI, stamp duty, DP, GST) and slippage, in ₹ and as a % of mean equity |
| Win rate | Share of closed trades with net realised P&L > 0 |
| Average gain and loss | Mean net P&L of winning and of losing trades (₹ and %) |
| Profit factor | Σ winning net P&L / Σ losing net P&L |
| Exposure | Mean and distribution of invested / equity; days at the 60% cap |
| Number of trades | Fills by side; rejections by reason; unfilled orders |
| Rank IC (secondary for P and A1) | As defined for S, also per quarter and per regime |
| Prediction calibration | Scores are ranks, not calibrated returns. Decile analysis: mean realised excess return by score decile, the slope of realised on score rank, and top-3 minus bottom-3 spread with a bootstrap CI |
| Performance across market regimes | All secondary metrics split by regime (section 3) |
| Risk-control activations | Counts and dates for each overlay control and the kill switch |
| Validity | Session coverage, incidents, corrections and missed deadlines |

**Daily return definition.** r_d = E_d / E_{d−1} − 1 on closing equity, sessions only, with no annualisation inside.

## 3. Regime definitions (fixed before the start)

Regimes are defined at decision time T from the NIFTY 50 price index only, using data up to T:
- **trend:** up if the index's 60-session return is > 0, down otherwise;
- **volatility:** high if the 20-session realised volatility of daily index returns is above **a threshold fixed at freeze**: the median of that statistic over the accepted 2023–2026 ranges, computed once from accepted data, recorded in the manifest, and never re-estimated.

This gives four regimes. They are descriptive only: there are no regime-specific pass rules and no regime-conditional strategy.

## 4. Statistical methodology

| Topic | Method [proposal] |
|---|---|
| Confidence intervals | Moving-block bootstrap with 10-session blocks (matching the target horizon), 10,000 resamples, seed fixed in the manifest. This is the existing `models.evaluation.block_bootstrap_ci` used in Phase 3, called with `n_boot=10000` (its default is 2,000) |
| Overlap | The 10-session target overlaps across days. The block bootstrap handles the autocorrelation; Newey–West (lag 10) reported as a cross-check |
| Noise floor for IC | **Label-shuffle control** at the end: 100 permutations of realised returns within each session give the null distribution of mean IC. Phase 3 showed the bootstrap alone understates noise. The real IC is reported as a percentile of this null |
| Factor comparators (descriptive) | IC of single parameter-free factors (20-session return, i.e. reversal) on the same sessions, to show whether the model adds anything beyond them |
| Multiplicity | One primary per track. Secondary metrics carry no tests, or are reported as exploratory with intervals only |
| Missing data | Sessions without committed decisions or scores are **excluded** from IC, and kept in portfolio returns (the portfolio exists every day). Reported counts |
| Survivorship | Point-in-time membership; leavers' forced exits included (engine rule) |
| Costs | Primary: `zerodha_retail`, 10 bp. Sensitivity: 25 bp and `flat20`. **Primary conclusions use the primary cost variant only** |
| Reproducibility | The evaluator runs on the verified ledger and stored snapshots; it reproduces the committed decisions before computing anything |

## 5. Acceptance and decision rules

**Validity first.** If the evaluation is compromised (plan document, section 9.3), the report states this and makes **no** performance claim.

| Track | Outcome rules |
|---|---|
| **S** | **PASS:** primary pass rule met **and** the real IC above the 95th percentile of the label-shuffle null. **INCONCLUSIVE:** the CI includes 0 but its upper bound ≥ 0.05 (a practically relevant effect not excluded). **FAIL:** otherwise. A PASS only **permits** you to authorise development of a low-turnover strategy using this signal; such a strategy then needs its own pre-registration and a new forward period |
| **P** | **Operational PASS:** realised costs per fill reconcile with the cost model to the paisa; accounting invariants hold every session; at least 95% coverage; every incident explained. Its returns are reported as the forward benchmark, not as evidence of AURA skill |
| **A1** | **PASS** only if both primary criteria pass. **INCONCLUSIVE** if the CI is too wide to exclude a practically relevant effect. **FAIL** otherwise. A PASS is evidence for one strategy, after costs, pre-tax, in one market period. It is not proof of future profitability. Any live-money use would need a separate decision and phase |

**Prohibited during and after the evaluation:**
- tuning any threshold, feature, rule or parameter on forward results;
- choosing a different model or strategy because of forward results and reporting it under this evaluation;
- re-defining metrics, regimes or windows after the start;
- excluding sessions or trades for any reason not listed in the plan.

Exploratory analyses after the final report are allowed only if labelled as such. They can never change this evaluation's outcome.

## 6. Reporting template (final report)

1. Validity: coverage, incidents, corrections, ledger verification, freeze integrity.
2. The primary result per track, with CI and the shuffle percentile, and the PASS / INCONCLUSIVE / FAIL decision.
3. Secondary metrics in tables, by track, by benchmark and by regime.
4. Cost breakdown and sensitivity.
5. Limitations:
   - simulated fills;
   - pre-tax results;
   - research dividend convention;
   - a single market period;
   - limited power, as quantified in section 1.
6. An explicit statement that the 2019–2022 sealed dataset was not used.

**No implementation or model evaluation was performed in preparing this document.**
