# Phase 8A: Pre-Implementation Engineering Design

**Status:**
- Design only. No implementation code was written. No source file, configuration, test or database was changed.
- No model was run, no backtest was run, and no prediction was generated.
- The sealed 2019–2022 dataset was not accessed.
- Nothing was committed or pushed.

**Revision 19 (2026-12-08). Documentation only: your approval of the D25-DC1 conflict-classification split recorded (section 32).**
- The split (mapping conflict → TRANSITION_UNRESOLVED; any other conflict → MISSING_DATA; both counted in n_gap; both raise an incident) is now **approved by you**.
- It is marked so in 18.1, 19.1, 30.2, the test plan (6.8 C4, 10 G2-MEM-07), I15 and the register. The rule text in 18.1 is unchanged.
- The five-step precedence order and the rest of D25 are unchanged. X = 3 and Y = 5 stay unapproved and inactive, BE-series exits stay unapproved, and the BE-close question stays open.
- Recorded in the register only. **It is not yet in a D23/I14 approval record**; D23 is still pending. Not G1 approval; nothing implemented, committed or pushed.

**Revision 18 (2026-12-08). Documentation only: your approval of the D25-DC1 evidence precedence recorded (section 31).**
- The five-step order (TRANSITION_RESOLVED → PRE_LISTING → SUSPENDED → TRANSITION_UNRESOLVED → MISSING_DATA, first match wins) and the conflict rule (conflicting evidence goes to a class counted in n_gap and raises an incident) are now **approved by you**.
- They are marked so in 18.1, 19.1, 30.2, the test plan (6.8 C4, 10 G2-MEM-07) and I15. The text of the steps is unchanged.
- The rest of D25-DC1 (identifier mapping) stays a Revision 17 clarification. Nothing else changed: X = 3 and Y = 5 stay unapproved and inactive, BE-series exits stay unapproved, and the BE-close question stays open.
- The approval is recorded in the register only. **It is not yet in a D23/I14 approval record**; D23 is still pending. Not G1 approval; nothing implemented, committed or pushed.

**Revision 17 (2026-12-08). Documentation only: your D25 approval recorded and clarifications D25-DC1–DC6 (section 30).**
- D25 is **APPROVED (core)**, with your stated exclusions and clarifications: the five classes, mechanical evidence-based classification, the four counts, the trigger **forms** and the EQ full-exit evidence process.
- **Not approved:** X = 3 and Y = 5 (D18 parameters; unapproved and inactive), and BE-series exits (D25-BE; they need TB5 evidence and your separate approval).
- Clarifications D25-DC1–DC6 are written into 18.1 and 19.1, with cross-references in 5.3, 10, 17.3, 19.4, 20.3, 29.1, 29.2 and 29.6, the register and the I14/I15 drafts. (They are numbered D25-DC1…DC6 so they are not confused with the Revision 16 corrections DC1–DC13.)
- No other decision or status changed. No threshold activated. This is not G1 approval. Nothing implemented, committed or pushed.

**Revision 16 (2026-12-08). Documentation only: your approvals recorded and corrections DC1–DC13 (section 29).**
- Your approvals are written in, with their scope and dependencies: D4, D5 (K = 5) with D26, D7, D8, D21 option (b), D24 (with its six clarifications, genesis seeding and the four leaver-exit rules) and D27. Your new **D5/D24 clarification** is also recorded: index-leaver exits are exempt from the K = 5 expiry.
- **Corrections DC1–DC13:**
  - D21's four clarifications;
  - D24 in 7.1 and 17.3;
  - D22 consolidation in the register;
  - the 18.1 band reference;
  - the L1 / L2 (with SCENARIO) / L3 mapping;
  - T-scope;
  - TB2 recorded;
  - CI versions;
  - CA-X register row;
  - I14 and I15 drafts;
  - lint and CI proposal;
  - §14 E16.
- **Every pending decision stays pending.** No D18 value is approved or activated. No PRODUCTION profile exists.

**Revision 14, TB8 documentation consistency fix (2026-12-07).** Section 27. Section 6.5 (C4) is corrected to D29-T and D29-R, and conflicting references are marked superseded in 1, 2, 4.1–4.3, 10, 12, 14, 21 and 22.3. No decision or approval status changed.

**Revision 15 (2026-12-07). Documentation only.** Section 28. Your D11, D18 and G4 classification decisions, and corrections A1–A4 from the final consistency audit. Your decisions: the R1–R3 floors and the 13-VOID warning are D11 validity and integrity rules (not D18); the 50% bhavcopy row-count threshold and the 5-session classification-snapshot staleness are D18 parameters; the 20-session rehearsal length is a G4 entry criterion (not D18). The authoritative lists are in 28.2. No approval status changed, no value was approved or activated, and no threshold changed. The Revision 14 and TB8 history (sections 26–27) is unchanged.

**Revision 14 (2026-12-07). Documentation only: your decisions recorded (section 26).**
- **D6: DESIGN APPROVED** — implementation and permanent repository test verification pending. p = 1% unapproved (D18).
- **D29-T: ACCEPTED.** The two security-file publication exceptions are analysed.
- **D29-R: CONDITIONALLY APPROVED** for paper-trading simulation design only, not for live trading or broker execution. Conditions: field definitions unconfirmed by an NSE specification; opening-price nature uncertain; fail closed.
- Superseded wording marked. Limitations consolidated (26.4).

**Revision 13 (2026-12-07).**
- New section 25:
  - the 13 T-D6-ORDER cases run against the real, unchanged `Engine._buy` in a scratchpad harness: 13/13 pass (20/20 checks). This also finds a real-charge cash-loop undershoot of up to 2 shares in 2.0% of cash-bound draws;
  - V4 obtained: NSE's daily security file (`NSE_CM_security_<T>.csv.gz`), 704 files, verified against 35,048 member-sessions. Every range is explained; the rounding convention changed on 2025-12-09; the file applies dividend and split adjustments;
  - proposed D29-R amendment: use the exchange's own `PricRg` and `BidIntrvl`.
- The review decision you relayed is recorded as relayed, awaiting your confirmation.

**Revision 12 (2026-12-07).**
- New section 24, answering your six points on Revision 11:
  - 24.1: official file timing and effective session. The file dated D governs session D (proved by NSE/MSD/60677 and 61893). Last-Modified of all 973 files: 968 are consistent with publication on the previous session's evening, and 3 were re-uploaded after their session. New rule D29-T: only evidence fetched after T's close and anchored before S's open is used, with no retroactive replacement and fail-closed on missing files;
  - 24.2: HDFC reconciled with SEBI 2.5.2. Dynamic by category (NIFTY 50 membership and its own F&O verified); "unverified" withdrawn; table corrected;
  - 24.3: the special sessions of 2 Mar and 18 May 2024, with their circulars and files;
  - 24.4: candidate-base interval intersection; inward rounding labelled an inferred simulator convention;
  - 24.5: D6's RV versus RV′ reconciled with the engine's order of operations, plus test T-D6-ORDER;
  - 24.6: coverage reconciled (48,737 = 972 × 50 + 137).

**Revision 11 (2026-12-07).**
- New section 23:
  - D6 is written separately for buys and sells, with engine-preserving handling of carried orders and corporate actions;
  - D29 distinguishes fixed price bands from dynamic operating ranges, with official sources (SEBI master circular; NSE/FAOP/62241, 63405, 64627, 64995; NSE/CMTR/62174, 67133);
  - the regime of every NIFTY 50 constituent is verified for every session 2023–2026 from 973 dated band-change files;
  - an empirical check finds opens bounded at ±10% with limits rounded inward to the tick;
  - base-price rules, the exact one-tick test and a revised D29-R.

**Revision 10 (2026-12-07).**
- D3 recorded as APPROVED (your wording).
- D6 final wording drafted: CA ratio, verification, carried orders, records.
- D29 investigated (section 22): no band logic exists in the code; the design's `bh`-based rules are look-ahead, and the flag is uninterpretable for NIFTY 50 stocks; a point-in-time-safe replacement (D29-R) is proposed.

**Revision 9 (D3 and D6, 2026-12-07).**
- New section 21.
- D6 now uses previous-session volume; the look-ahead in the T+1 rule is removed.
- D3's band is defined as relative ±20% (from the existing code), with examples.
- The same-session band-hit rule (E3) is flagged as proposed item D29.

**Revision 8 (consistency review before freeze, 2026-12-07).**
- New section 20: findings F1–F8.
- One small gap fixed (F2: recognition gains excluded from the C2 weekly loss).
- Confirmations for D10/D22, D25, D28 and D8.
- No other section redesigned.

**Revision 7 (pre-freeze clarification, 2026-12-07).**
- New section 19:
  - one D25/D22 counting scheme (n_gap, n_excused, n_prelist, n_stale), withdrawing a Revision 5 sentence;
  - D22 peaks, stale entry and resumption, with protections against silent drawdown improvement;
  - D28 reservations (they reduce withdrawable cash) and settlement-calendar transitions;
  - broker assumptions B1–B10, unverified;
  - the frozen-design checklist.
- Section 19 governs over sections 3, 6, 14, 17 and 18.

**Revision 6 (final technical clarification, 2026-12-07).**
- New section 18:
  - D25 missing-price classes and exit evidence;
  - D28 market rules versus broker policy, with exact ledger quantities and broker assumptions B1–B8;
  - D11 denominator, window and examples (the 26-VOID meaning);
  - D22 equity definitions, dual-trigger risk controls and uncertainty disclosure;
  - D8/D18 testing confirmation.
- Corrects one Revision 5 statement (full upfront funds is broker practice, not regulation).
- Section 18 governs over sections 3, 6, 14 and 17.

**Revision 5 (clarification pass, 2026-12-07).**
- New section 17 covers D4 (dividend receivable), D23 (approval records), D24 (point-in-time membership), D25 (missing prices, with evidence), D28 (settlement-aware cash: no same-day reuse), D8/D18 (test layers L1–L3), D21 (integrity override), D16 (Windows interpreter availability), D22 (stale valuation effects) and D11 (worked examples).
- It also introduces **reported equity** and **risk equity**.
- Section 17 governs where it conflicts with sections 3, 6 or 14.

**Revision 4 (final design review, 2026-12-07).**
- Section 6 is rewritten as the precise D8 specification: formulas, periods, triggers, resets, interactions, failure behaviour, invariants P1–P7, and the test matrix. Every threshold stays unapproved and inactive.
- Section 3 is corrected: decide on all tradable members, then eligibility removes orders; supersession; fractional entitlements.
- Per-security price coverage (D25).
- New sections: 14 (execution and look-ahead review), 15 (infrastructure readiness checklist and gates G0–G6), 16 (contradictions fixed).
- D9 is verified against the **current** NSE Indices structure (July 2023).
- T0 records your local checksum verification; full model verification is still pending.

The decision register (Revision 4) governs every status.

**Revision 3 (2026-12-07, your decisions).**
- D1: ₹1,00,000 retained provisionally; the methodology is unchanged.
- D9: classification accepted provisionally. Its labels are Sector level; the control is renamed and stays inactive.
- D10, D11, D13 and D17 decided as recorded in the register.
- New: the corporate-action exit-failure specification (CA-X; section 5.4 below).
- The model preservation bundle was delivered.

The decision register (Revision 3) governs where the two documents differ.

**Revision 2 (decision resolution).** This revision applies [PHASE8A_DECISION_REGISTER.md](PHASE8A_DECISION_REGISTER.md):
- T0 verification;
- the D1 capital arithmetic;
- D9 sector-source verification;
- the D10, D11, D13 and D17 specifications;
- three concepts kept separate (theoretical reference, executable paper portfolio, shadow predictions);
- no silent weight redistribution.

The sections changed are 1.4, 1.6, 5.5, 6.2, 6.4, 7.1, 7.2, 8.3, 8.4, 9, 11 (T0), 12 and 13. Where the register and this document differ, the register governs.

**Approved direction (Option R):**
- Paper-trade an equal-weight 60% benchmark. Simulated capital: **₹1,00,000, retained provisionally (Revision 3)**. Realised exposure (about 22%) is reported separately from the theoretical 60% reference.
- Run the frozen linear model in shadow mode only.
- 500 eligible sessions: an integrity-only audit at session 250, and the final evaluation at session 500.
- **The evaluation is not authorised to start.** Implementation also waits for approval of this design.

**Companion documents:**
- [PHASE8_FORWARD_PAPER_TRADING_PLAN.md](PHASE8_FORWARD_PAPER_TRADING_PLAN.md)
- [PHASE8_MODEL_FREEZE_SPEC.md](PHASE8_MODEL_FREEZE_SPEC.md)
- [PHASE8_EVALUATION_METRICS.md](PHASE8_EVALUATION_METRICS.md)

Proposals that need your decision are marked **[DECISION Dn]** and collected in section 13.

---

## 1. Repository inspection findings

Inspected at commit `ef8d87d`, branch `claude/funny-tesla-tho6av`. The working tree was clean.

### 1.1 Backtesting engine (`src/aura/backtesting/engine.py`, 396 lines)

**How a run works.** `Engine.run(data, strategy)` steps through one whole range. On each session i it:
1. fills the previous close's orders at the open, sells first;
2. checks stops;
3. values positions at the close;
4. on the last session, **sells everything at the close** (`range_end`);
5. runs `_check` (the accounting invariants);
6. records the equity row;
7. places scheduled `leaves_index` exits;
8. calls `strategy.on_close(Context)`;
9. rejects duplicate orders (same security and side).

**Why it cannot be used as is for forward trading:**
- It needs the whole range in memory (a `BacktestData`).
- It always liquidates on the last session.
- It keeps all state in local variables, so nothing can be resumed or persisted between days.

**What can be reused without editing `engine.py`:**

| Component | Reuse |
|---|---|
| `Engine._buy` | Whole-share sizing. Limits: 10% per position and 60% invested, both against the **previous close's equity**. Shrinks quantity to the cash available. Itemised costs. Rejection codes |
| `Engine._sell` | Full and partial whole-share sales, slippage, DP charge once per security per day, realised P&L |
| `Engine._check` | Reconciles cash and units against the fill records, independently of the running totals. Needs an extension for corporate-action share changes (section 3.6) |
| `MarketData.bar`, `Context` | The strategy-facing view (`tradable`, `members`, `positions`, `buy`, `sell`, `next_session`) |

`_buy` and `_sell` are private methods. Reusing them is a deliberate coupling, pinned by an equivalence test (task T3).

### 1.2 Orders, fills, execution and portfolio

- `orders.py`:
  - `Order`, `Fill` (with an audit ledger: `requested`, `cash_after`, `shares_after`, `realised_pnl`), `Rejection` and `OrderBook`;
  - 11 rejection codes.
  - `Fill` has **no** `fill_kind` field. Phase 8A adds a forward-only record type (section 3.4) and does not change `Fill`.
- `execution.py`: `ExecutionModel(slippage_bps=10)`:
  - adverse proportional slippage;
  - a stop fills at the open on a gap.
- `portfolio.py`:
  - `PortfolioConstraints(initial_capital=100000, max_position_fraction=0.10, max_invested_fraction=0.60, risk_per_trade_fraction=0.005)`.
  - It rejects any fraction above 1, so leverage is impossible.
  - `Position` is held in **adjusted units**. Dividends are treated as reinvested (the total-return research convention).
- `results.py`: `BacktestResult.build` and `fingerprint()`, a SHA-256 of the equity curve and fills.

### 1.3 Transaction costs (`src/aura/costs/`)

- `CostModel(broker="zerodha_retail", product="delivery")`.
- Uses dated rate schedules (`reference/costs/statutory_rates.csv`, `broker_profiles.csv`).
- Components: brokerage, STT, exchange transaction charge, IPFT, SEBI fee, stamp duty, DP charge and GST. All are rounded to the paisa with `Decimal`.
- Handles same-day aggregation (`prior_value_today`) and the once-per-day DP charge (`dp_charged_today`).
- **Reused unchanged.**
- **Forward implication:** the schedules are dated. A statutory change during the 500 sessions needs a **new dated row** added under review. This is the only permitted kind of cost-file change; the start guard verifies the file hashes.

### 1.4 Linear model and frozen checkpoint

- `aura.models.linear_baseline.RidgeWindows(window, alpha, scaler, model)`. Its `predict(X)` applies the training-fitted `RobustScaler`, then Ridge.
- Artefact: `models/phase3/phase3_v1_stage1/foldC/linear_seed0.pkl`
  - SHA-256 `73c488c88ecdb9c87283538026d708a0a0c2180ee48b94e19f22069ec019178a`;
  - L = 20, α = 100;
  - trained on ranges 1–3.
- Inputs come from `sequences.step_values`:
  - 20 `features.FEATURES` plus 4 `SEQUENCE_FEATURES`;
  - stock-level inputs are **scaled across each session's members**, so a prediction depends on which members are present;
  - the warm-up is `MAX_WARMUP = 35` sessions plus the 20-session window, so about 55 sessions of history are needed before the first score.
- Environment at freeze: scikit-learn 1.9.1, numpy 2.5.3 and pandas 3.0.5, all installed here.
- **CRITICAL: the artefact lives only in this ephemeral container.** `/models/` is in `.gitignore`. If the container is reclaimed, the frozen checkpoint is lost. A closed-form Ridge could be retrained, but a pickle is not guaranteed to be byte-identical, and retraining is prohibited. See blocker B1.
- **T0 status (Revision 2):**
  - The required files are identified and hashed: the pickle, plus the Phase 3 manifest `a3b0dfab…718f`.
  - A preservation bundle was built and restored into a fresh directory, and all checksums passed.
  - Predictions on synthetic inputs are **bitwise equal** before and after restoration, on **Python 3.13.18 and 3.12.3** (numpy 2.5.3, scikit-learn 1.9.1). The model code is unchanged since `f51e1bc`.
  - **The off-host copy is NOT done: no destination or credentials are available.** Details are in the decision register, T0.
- **T0 status (Revision 4), as you reported, on Windows:**
  - The archive SHA-256 matches.
  - All 8 files listed in `SHA256SUMS` pass.
  - The checkpoint SHA-256 matches `73c488c8…178a`.
  - **Still pending on your side:** full model loading and synthetic-prediction verification (`README_VERIFY.md` step 2).
  - The checkpoint in this container is unchanged and was not deleted.
  - **T0 is not fully verified.**

### 1.5 Strategy interfaces

- `Strategy.reset()` / `on_close(ctx)`.
- `EqualWeight(invested_fraction, band=0.20)`:
  - rebalances at the first session's close and at each month-end close;
  - target = fraction × equity / number of tradable members;
  - trades only holdings more than 20% from target;
  - sells non-members.
  - It **places no stops** and **does not use `risk_per_trade_fraction`**.
- `PredictionStrategy` / `SequenceModelStrategy`: top-3 selection, 2× ATR(14) stop and 0.5% risk sizing. Not used in Phase 8A (the shadow model places no orders).

**Finding: two of the six "existing controls" never act on this portfolio.** The 2× ATR stop and the 0.5% risk-per-trade belong to the prediction strategy. The equal-weight benchmark never triggers them.

| Control | Acts on equal-weight 60%? |
|---|---|
| 10% per stock | Yes (engine) |
| 60% invested | Yes (engine) |
| Duplicate-order rejection | Yes (engine) |
| No short selling | Yes (engine: `NOT_HELD`) |
| 2× ATR stop | **No**: the benchmark sets no stops |
| 0.5% risk per trade | **No**: the benchmark sizes by equal weight |

The two inactive controls stay unchanged in code. **[DECISION D7]**

### 1.6 The whole-share problem at ₹1,00,000 (blocking design issue)

I read the accepted data for 2026-12-03 as a descriptive check, not a backtest. At ₹1,00,000 the equal-weight target is ₹1,200 per stock, and **29 of the 50 NIFTY 50 members trade above ₹1,200.** With whole shares, those 29 get zero shares (`BELOW_ONE_SHARE`), and the portfolio is about **22% invested, not 60%**.

| Simulated capital | Members that get 0 shares | Invested at first rebalance |
|---|---|---|
| ₹1,00,000 | 29 / 50 | 22.1% |
| ₹5,00,000 | 5 / 50 | 47.5% |
| ₹10,00,000 | 2 / 50 | 52.7% |

Notes:
- Computed from 2026-12-03 closes with 10 bp slippage. It is illustrative only: the real first rebalance uses the evaluation start's prices.
- At ₹1,00,000 the strategy is an equal-weight portfolio of the **21 cheapest constituents**, about 22% invested, and not a NIFTY 50 equal-weight benchmark.
- The engine behaves correctly; this is a consequence of the frozen capital and whole shares.

This must be decided before the methodology is frozen. **[DECISION D1]**

**Revision 2: full arithmetic in the decision register, D1.** Key figures:
- One share of every constituent needs at least **₹11,33,633**.
- Realised exposure is always at least 58% only above ₹40.79 lakh, and always at least 59% only above ₹68.02 lakh (on 2026-12-03 prices).
- Once the target is several shares of the most expensive stock (about ₹20 lakh and above), expected realised exposure ≈ 60% − Σprices / (2C), with Σprices = ₹1,25,710.
- **₹10 lakh gives 52.65%, not 60%.**
- **Revision 3: not adopted. ₹1,00,000 is retained provisionally**; the analysis is kept in the register's Appendix A. Revision 2 had recommended ₹32,00,000: Expected shortfall about 2 pp; 58.0% on 2026-12-03 and at least 57.5% over 64 sessions; every constituent covered with 2.8× price headroom; round-trip cost per position 0.26%, against 1.47% at ₹1 lakh.
- Target exposure (60%) and realised exposure are reported separately every session.

### 1.7 Corporate-action gateway

`load_backtest_data` calls `guard_price_access` (sealed) and then `check_universe`, which runs four checks:
- `assert_universe_verified`;
- `assert_no_member_discontinuity`;
- `assert_no_member_unverified_event`;
- `assert_member_price_coverage`.

Any failure refuses the **whole range**. Prices come only through `_prices_for_security(..., allow_unverified=False)`, which raises `UnverifiedAdjustmentError` **per security**.

Supporting data:
- `corporate_actions` carries `known_by` (the first public listing date), `parse_status` and the ratio columns.
- `nse_pr.py` parses the daily Bc file (ex-dates, purposes). Matching of bundle member names is case-insensitive; current bundles name members `bc04122026.csv`.

**Phase 8A leaves all of this unchanged** (section 5).

### 1.8 Sealed-dataset protection (`src/aura/sealed.py`)

- `guard_price_access`, `guard_write` and `guard_ingest_range`.
- `APPROVED_EVALUATION_PROTOCOLS = {}`.
- A database-marker table and a reference-directory marker.
- The forward package calls `guard_price_access` on every price read and adds no exemption.

### 1.9 Architecture tests

- `tests/test_backtest_gate_architecture.py`:
  - an AST scan lists every caller of guarded price functions (`ALLOWED`) and every raw SQL use (`ALLOWED_SQL`);
  - research packages may not import the database or pipeline;
  - torch is confined to the deep-learning package.
- `tests/test_sealed.py`: there is no bypass parameter, and sealed ranges are refused.
- The forward data path will be **one new allowlisted entry** with a written reason (section 5.3). That is the review mechanism the test was designed for.

### 1.10 Database and persistence

- PostgreSQL 16, schema in `db/schema.sql` plus migrations 0002–0006.
- Databases:
  - `aura_real`: accepted data, 2023-01-02 to 2026-12-03;
  - `aura_test`;
  - `aura_sealed_2019_2022`: marked as sealed.
- The server runs in this container (`/var/tmp/aura-pgdata`, port 5433), which is **ephemeral**.
- Raw files (`data/`, 799 MB) and models (`models/`, 8.2 MB) are also ephemeral and gitignored.
- No table stores portfolio state, orders or records. Results are written as CSV/JSON under `reports/` (gitignored).

### 1.11 CLI and configuration

- Commands: `aura db | ingest | build | reconcile | quality | prices | sealed | inspect | report | check | backtest-data | universe | backtest | research` (argparse). The database is reached through `_connect()`.
- `.env` holds `AURA_DATABASE_URL`.
- Experiment configurations are TOML (`experiments/phase2.toml`, `phase3.toml`); their SHA-256 is recorded in results.
- Phase 8A adds `experiments/phase8a.toml` (frozen) and `aura forward …` sub-commands.

### 1.12 Logging, reporting and CI

- `logging.basicConfig` in the CLI. Reports are Markdown under `docs/`.
- CI (`.github/workflows`): Python **3.12** with a Postgres 16 service; runs `pytest -q`.
- The local environment is Python **3.13.18**. **The interpreter version used at freeze must be pinned on the host** (section 9).

### 1.13 Official price-band sources (inspected 2026-12-07)

| File | Content | Timing | Provenance |
|---|---|---|---|
| `content/equities/sec_list.csv` | Symbol, Series, Name, Band (2/5/10/20/40 or "No Band"), Remarks | **Current snapshot only; not archived by date** | Fetch time plus HTTP `Last-Modified` (observed Fri 04 Dec 2026 14:46 GMT) |
| `content/equities/eq_band_changes_DDMMYYYY.csv` | Sr, Symbol, Series, Name, From, To | Dated daily list of band revisions | File date plus `Last-Modified` |
| `bhDDMMYYYY.csv` in `PRddmmyy.zip` | SYMBOL, SERIES, SECURITY, HIGH/LOW (H or L) | Post-session: "securities which have hit their price bands during the day" (bundle readme) | Bundle SHA-256 and file date |

- Every NIFTY 50 constituent checked (for example RELIANCE, HDFCBANK, INFY, TCS and SBIN) shows **"No Band"**. They are derivatives-traded stocks with **dynamic intraday price bands**, which NSE does not publish as a daily file. **[Superseded (TB8, Revision 14 documentation fix): NSE does publish each security's start-of-day operating range and tick in the daily security file `NSE_CM_security_<T>.csv.gz` (`PricRg`, `BidIntrvl`; design 25.2). The controlling rules are D29-T (26.2) and D29-R (26.3). `bh` is audit only.]**
- The PR bundle's `pd` file also gives `PREV_CL_PR` and OHLC per symbol.

---

## 2. Proposed architecture

```
                         ┌───────────────────────────── persistent host (section 9) ─────────────────────────────┐
 NSE archives ──fetch──▶ │ ingest (existing pipeline, forward DB)   ──▶  aura_forward (PostgreSQL)                │
 (bhavcopy, PR, CA,      │ band files (new: forward/bands.py)       ──▶  band_files / band_status tables          │
  ind_close_all,         │                                                                                        │
  sec_list, band chg)    │  forward/data.py  (forward gateway: guard_price_access + per-security restriction)     │
                         │        │                                                                               │
                         │        ▼                                                                               │
                         │  forward/eligibility.py ──▶ eligible set + CA exclusions/exit orders (audit)           │
                         │        │                                                                               │
                         │        ▼                                                                               │
                         │  benchmark: strategies.EqualWeight (unchanged) via forward Context                     │
                         │        │ intended orders                                                               │
                         │        ▼                                                                               │
                         │  forward/risk.py (restrict-only overlay; independent; disabled until approved)         │
                         │        │ committed orders                                                              │
                         │        ▼                                                                               │
                         │  forward/session.py (one session: fills at open via Engine._buy/_sell, CA events,      │
                         │                      valuation, accounting check)  ── fills marked SIMULATED           │
                         │        │                                                                               │
                         │  forward/shadow.py (frozen linear model, hash-verified; writes scores only) ── separate│
                         │        │                                                                               │
                         │        ▼                                                                               │
                         │  forward/ledger.py (hash-chained append-only records: files + DB mirror) ──▶ backup    │
                         │  forward/anchor.py (record hash → git branch forward-ledger-anchors before 08:45 IST)  │
                         │  forward/runner.py (stages, locks, deadlines, VOID, recovery)                          │
                         │  forward/audit.py (session 250 integrity-only) · forward/final.py (session 500 only)   │
                         └────────────────────────────────────────────────────────────────────────────────────────┘
```

### 2.1 Principles

1. **No existing module changes.** `engine.py`, `backtest_data.py`, `pipeline.py`, `costs/`, `strategies/` and `models/` are not edited. Only tests and the architecture allowlist gain entries.
2. **One-way data flow.**
   - The shadow model reads the same market snapshot and writes only `shadow` records. Nothing in the benchmark or risk path imports `forward/shadow.py` (enforced by an architecture test).
   - The risk engine imports no strategy or model module.
3. **Restrict-only layers.** Eligibility, the risk overlay and band checks can only remove orders, shrink buys, or (where approved) add exits. They never enlarge a buy or loosen an engine limit.
4. **Decisions are committed before execution.** The orders decided at T's close are hashed and anchored before T+1 opens. Fills are simulated after T+1's data is published, from the anchored orders only.
5. **Fail closed.** Missing, stale or inconsistent inputs produce *no new orders* and an incident record, never an assumed fill.

### 2.2 Module structure (all new, under `src/aura/forward/`)

| Module | Responsibility |
|---|---|
| `__init__.py` | Package docstring stating the restrictions |
| `config.py` | Loads and validates `experiments/phase8a.toml`. Computes the freeze manifest (file hashes, package versions, model hash, code hashes) |
| `data.py` | **Forward gateway.** Session-level market snapshot through `guard_price_access` and `_prices_for_security`, with per-security restriction instead of whole-range refusal |
| `snapshot.py` | Canonical serialisation of the inputs used. Gives the snapshot ID (SHA-256) |
| `bands.py` | Ingestion of the official band files, provenance, staleness, and per-security pre-trade and post-session band status. **[Superseded (TB8, Revision 14 documentation fix): it ingests `eq_band_changes_<S>`, `sec_list` and `NSE_CM_security_<T>` for execution at S under D29-T (26.2) and D29-R (26.3). Post-session `bh` is audit only.]** |
| `eligibility.py` | Corporate-action eligibility: exclusions, forced pre-ex-date exits, audit rows |
| `state.py` | `ForwardState`: cash, positions in **raw shares**, open orders, fill history, CA ledger, peak equity, week-start equity. Serialisation and reconstruction |
| `session.py` | One-session state machine (section 3) |
| `execution.py` | Feasibility gate on top of `Engine._buy/_sell`: band evidence, liquidity cap, unfilled and partial handling, `SimulatedFill` |
| `risk.py` | The five new controls. Pure functions of (state, snapshot, config). Imports no strategy or model |
| `shadow.py` | Hash-verified load of the frozen linear model; scores and ranks; `shadow` record. Never imported by the benchmark or risk path |
| `ledger.py` | Record types, canonical JSON, hash chain, append-only writer, verifier, corrections |
| `store.py` | Durable storage: write-once files and an append-only PostgreSQL mirror; backup and restore verification |
| `anchor.py` | Commit and push record hashes to `forward-ledger-anchors`; deadline evidence |
| `runner.py` | Daily stages, idempotency, locks, deadlines, VOID, recovery |
| `audit.py` | Session-250 integrity audit (no returns or IC) |
| `final.py` | Session-500 evaluator behind a guard |
| `guards.py` | Evaluation-start guard; no-broker assertions |

Other new files:
- CLI: `aura forward {init, ingest-bands, run-session, verify, backup, restore-check, anchor, kill, resume, audit-250, final, status}` in `src/aura/cli.py`. This is the one existing file edited, additively: a new sub-parser only.
- `experiments/phase8a.toml` and `experiments/phase8a_risk.toml`.
- Migration `0007_forward.sql`, **applied only to `aura_forward`**. The runner refuses to apply it elsewhere (database-marker check, the same pattern as `sealed.py`).

---

## 3. Forward engine design

### 3.1 State

`ForwardState` is persisted in every `portfolio_state` record and is reconstructible from the record chain. It holds:
- `cash` (₹, float rounded to the paisa at each step);
- `positions`: security_id → {symbol, **shares** (whole shares), cost_basis, entry_date, entry_session_no, fees_paid, slippage_paid};
- `open_orders`: orders committed at the last decision and not yet executed or expired, each with `age`;
- `fills`: append-only list of `SimulatedFill`;
- `ca_events`: append-only list of applied corporate-action entries (split, bonus, dividend);
- `session_no` (valid-session counter, D11), and `risk_state` (peak equity, week-start equity, active halts, kill switch; derived from the chain, section 6.1).

**Why raw shares, not adjusted units.** In the backtest, adjusted units are consistent because the whole range is adjusted once, anchored at the range end. Forward, the anchor moves every day, so units persisted yesterday would be on a different scale today. Raw shares are what a real account holds. Corporate actions are applied **explicitly** as dated ledger entries:
- a verified split, bonus or consolidation multiplies shares by the verified ratio and leaves the cost basis unchanged. *Revision 4:* if the result is not a whole number, shares are **floored**, and the fractional entitlement is recorded as unrecognised until a verified cash-in-lieu amount exists (D27). No fractional share is ever held or invented;
- a dividend credits cash (**[DECISION D4]**: on the ex-date versus the payment date).

**Engine reuse with a one-session market view.** Within a single session, `ForwardMarketView` sets `adj_* = raw` for that session's bar. Then `Engine._buy` computes `units = qty × open / adj_open = qty`: units equal shares exactly, and `_sell` sells whole shares. All limit, cash, cost and rejection logic is the engine's own.

### 3.2 Session cycle (session T, run after T's end-of-day data is published)

| Stage | Input | Action | Record |
|---|---|---|---|
| S0 lock | — | Acquire a PostgreSQL advisory lock on (`forward`, T) and a host lock file. Refuse if the T record exists and is not a correction | — |
| S1 data | Ingested T data | Freshness checks (C4, section 6.5). Build the session snapshot through `forward/data.py` | `snapshot` |
| S2 CA | Verified actions with ex-date = T | Apply verified splits, bonuses and dividends to state (before the open of T) | `ca_applied` |
| S3 execute | Orders committed at T−1 (anchored) | Feasibility gate (bands, liquidity, data), then `Engine._buy/_sell` at T's open, sells first. Unfilled and partial orders are recorded | `execution` |
| S4 value | T close | Value at the raw close. Run the accounting check (section 3.6) | `portfolio_state` |
| S5 decide | Context(T) with **all** tradable members (D20: no redistribution) | `EqualWeight.on_close` gives intended orders | `benchmark_decision` |
| S6 eligibility | Corporate-action calendar, bands, membership | **Removes** the orders of excluded constituents (their weight stays as cash). Adds corporate-action exits (CA-X) | `eligibility` |
| S7 risk | Filtered orders, state | Restrict-only overlay C1–C5 (section 6) | `risk_decisions` |
| S8 shadow | Snapshot (read-only) | Frozen linear scores and ranks | `shadow` |
| S9 commit | S1–S8 | Daily record, hash-chained | `daily` (wrapper) |
| S10 anchor | Record hash | Commit and push to `forward-ledger-anchors`. Must be accepted by GitHub before **08:45 IST on T+1** | `anchor` |
| S11 backup | Store | Off-host backup and verification | `backup_receipt` |

**Timing.**
- T's bhavcopy has historically been published at a median of 16:41 IST, and as late as 23:34.
- The runner starts at 18:00 IST and retries every 30 minutes until 06:30 IST.
- If S9 has not happened by 08:30, or S10 is not confirmed by 08:45, **T's decision is VOID**.

### 3.3 Order lifecycle

```
INTENDED (S6) ─risk─▶ COMMITTED (S7, anchored S10) ─T+1 open─▶ FILLED | PARTIALLY_FILLED | UNFILLED
                 └─▶ BLOCKED_BY_RISK / EXCLUDED_BY_ELIGIBILITY (terminal, recorded)
UNFILLED / remainder of PARTIAL ─▶ carried to the next open while age ≤ K, else EXPIRED      [DECISION D5]
CARRIED, then a new decision for the same (security, side) ─▶ SUPERSEDED (the new order replaces it) [D26]
CARRIED buy, then C1–C3 trigger ─▶ CANCELLED_RISK; any order, then the kill switch ─▶ CANCELLED_KILL (CA exits: D21)
CA exit (CA-X) ─▶ retried every open until FILLED (exempt from K)
Index-leaver exit (D24 rules 1–4) ─▶ retried every open until FILLED (exempt from K; D5/D24 clarification, Revision 16)
COMMITTED of a VOID decision ─▶ CANCELLED_VOID (never executed)
```

Every state change is a row in a ledger record. Nothing is updated in place.

**Revision 16:** D5 (K = 5) and D26 are **APPROVED** (2026-12-07). The K = 5 expiry does not apply to two kinds of exit: corporate-action exits (CA-X) and index-leaver exits (D24 rule 4; your D5/D24 clarification of 2026-12-08). Both are retried at every open under the applicable exit rules until filled (29.2). The exemption removes only the expiry. Every evidence, integrity, VOID, kill-switch and execution rule still applies.

**Revision 4 (D26, pending; approved 2026-12-07, see Revision 16 above).** A carried order and a new decision for the same (security, side) would otherwise trigger the engine's duplicate rejection. The carried order is marked `SUPERSEDED`, and only the new order is committed. Carried orders keep their original target value; limits are re-applied by the engine at the fill.

### 3.4 `SimulatedFill`

`SimulatedFill` is a forward-only frozen dataclass that wraps the engine's `Fill`. It adds:
- `fill_kind = "SIMULATED"`: the constructor rejects any other value, and there is no other kind;
- `order_status`;
- `requested_qty_or_value` and `filled_qty`;
- `feasibility` (the band and liquidity evidence used, with source hashes);
- `snapshot_id`.

Costs are itemised from `CostBreakdown.as_dict()`: brokerage, STT, exchange, IPFT, SEBI, stamp duty, DP and GST, plus slippage.

### 3.5 Recovery and duplicate execution

- **Idempotency.** Each stage writes exactly one record of its type for session T. A stage runs only if its record is absent. A crash between stages resumes at the first missing stage.
- **Atomic writes.** Each record is written to a temp file and fsynced, then hard-linked into place with `os.link`, which fails if the target exists; then the directory is fsynced. A record is therefore either absent or complete. The PostgreSQL mirror insert runs in the same logical stage, and a mismatch between file and database is detected at startup.
- **State recovery.** At every start, state is rebuilt from the chain: genesis, then fills and CA entries in order. It must equal the last `portfolio_state` record exactly (cash to the paisa, shares exactly). Any difference halts the runner with an incident and needs manual review.
- **Duplicate runs.**
  - Primary protection: PostgreSQL advisory lock plus a lock file with PID and host. A stale lock is broken only after its PID has been checked.
  - Secondary protection: the write-once record filenames.
  - Third protection: the chain itself, because two records with the same `prev_hash` are a verifier failure.

### 3.6 Daily accounting verification

The check mirrors `Engine._check`, extended with corporate-action entries. Every session it verifies:
- cash = initial − Σ(buy value + fees) + Σ(sell value − fees) + Σ(dividend credits);
- shares per security = Σ fill quantities + Σ CA share changes;
- no negative cash;
- no non-positive holdings;
- every holding has a fill;
- equity − initial = realised + unrealised, both net of costs;
- invested fraction ≤ 0.60 and each position ≤ 10% **at the fill** (the engine's rule; market drift afterwards is recorded, not forced back).

A failure raises `AccountingError`, writes an incident and halts the runner. The session is not committed.

### 3.7 Equivalence with the backtest engine

For a synthetic range with no corporate actions:
- the forward cycle run session by session, with no carry-over and no feasibility rejections;
- must produce **the same fills, costs and equity** as `Engine.run` on that range, for every session except the last (where the engine liquidates).

This proves the reuse is faithful. It is acceptance criterion A3.1.

---

## 4. Price-band methodology

### 4.1 Pre-trade information versus post-session evidence

**[Superseded (TB8, Revision 14 documentation fix): for execution at S, the band-change file is `eq_band_changes_<S>` (dated S, published on T's evening), not `eq_band_changes_<T>`. The limits come from `NSE_CM_security_<T>` (`PricRg`). The post-session row is **audit only** and never a prerequisite for execution. Controlling: D29-T (26.2), D29-R (26.3).]**

| Kind | Available when | Source | Use |
|---|---|---|---|
| **Pre-trade** | By T's evening, for T+1 | `sec_list.csv` (fetched daily, stored with `Last-Modified`); `eq_band_changes_<T>.csv` | Band category per security for T+1: a fixed percentage or "No Band" (dynamic). Records which regime applies. Never a price limit for a "No Band" security |
| **Post-session** | After T+1's close | `bh<T+1>.csv`; T+1 OHLC and `PREV_CL_PR` from the `pd` file or bhavcopy | Evidence that the security hit its upper (H) or lower (L) band **at some time during T+1** |

### 4.2 Execution-feasibility rules (simulated fill at T+1's open)

**[Superseded (TB8, Revision 14 documentation fix): rules 1–4 and the labelled limitation below are superseded. Rule 1's computed limit is replaced by the exchange's `PricRg` and tick `BidIntrvl` (D29-R, 26.3). Rules 2–4 (`bh`-based and locked-session) are withdrawn: `bh` is audit only. Missing or invalid evidence is governed by D29-T (24.1.3 item 4; 26.2) and recorded as `BAND_EVIDENCE_UNAVAILABLE`. The historical wording is kept for the record.]**

1. **Fixed-band security** (band b% known pre-trade):
   - the price limits are `PREV_CL_PR × (1 ± b/100)`, using NSE's own previous close (from the official file, not computed);
   - a buy is **unfilled** if T+1's open ≥ the upper limit minus one tick;
   - a sell is **unfilled** if the open ≤ the lower limit plus one tick.
   - Where NSE's rounding of the limit to the tick is not published, the one-tick margin is the conservative stand-in, and the limit is never reported as NSE's value.
**Revision 10: rules 2–4 are UNDER REVIEW (D29, section 22.3). They use same-session information, and the `bh` flag is uninterpretable for dynamic-band stocks. They are retained until a replacement is approved.**

2. **"No Band" (dynamic band) security**, which includes every current NIFTY 50 member:
   - **no limit price is computed**. The intraday dynamic band is not published as a file, and its values are not invented;
   - the conservative approximation: a **buy** is unfilled if the security appears in `bh<T+1>` with **H**, and a **sell** is unfilled if it appears with **L**.
3. **Locked session** (open = high = low = close, the whole session at one price, and the security appears in `bh`): unfilled on the blocked side, for any band type.
4. **Missing or stale evidence:**
   - if the band category for T+1, or the `bh<T+1>` file, is missing or fails validation, **no order executes at T+1's open**;
   - the order is recorded `UNFILLED_BAND_EVIDENCE_UNAVAILABLE` and carried over under D5;
   - unrestricted execution is never assumed.

**Labelled limitation (reported with every fill decision).** `bh` says only that the band was hit *at some time during the day*, not when.
- So the rule is a **conservative approximation**. It can reject a buy that would really have filled at the open (if the band was hit only later), and it cannot prove any open fill was feasible.
- A band hit at the open that later moved away is still treated as blocking, which is conservative.
- It is never described as exact opening-auction feasibility.

### 4.3 Ingestion and provenance

`forward/bands.py`, `band_files` table:
- url, local path, SHA-256, size, fetch time (UTC and IST), HTTP `Last-Modified`, file date, parse status and row count.

`band_status` table (one row per security per session):
- symbol, series, the resolved `security_id`, band category, the source file ids, and pre-trade or post-session.

Identifier mapping:
- `(symbol, series)` is resolved to `security_id` through the existing `SymbolResolver` on the session date, so a symbol change is handled.
- Unmapped EQ-series symbols that are index members raise an incident. Others are ignored.

Validation:
- header exactly as observed;
- band ∈ {2, 5, 10, 20, 40, "No Band"} (an unknown value means the security's status is UNKNOWN);
- no duplicate (symbol, series);
- the file date matches the requested date;
- `Last-Modified` is not older than the previous session. **[Revision 12: replaced by D29-T, section 24.1.3: after T's close, fetched and anchored before S's open.]**

Staleness: **[Superseded (TB8, Revision 14 documentation fix): the three lines below are replaced by D29-T items 2–6 (24.1.3; 26.2) and D29-R item 6 (26.3). `sec_list` and `eq_band_changes_<S>` must have `Last-Modified` after **T's close**, and must be fetched, validated, hashed and anchored in T's record before 08:45 IST on S. A missing file means no opening fill on either side at S. A missing `bh` never affects execution.]**
- `sec_list` is stale if `Last-Modified` is before the close of T−1, or if the fetch failed;
- a stale or missing `sec_list` makes every member's status UNKNOWN, so no buys can be committed for T+1;
- a missing `bh<T+1>` makes executions at T+1 unfilled (rule 4).

Raw files are kept in the forward store (not in Git). Their hashes go into the snapshot.

### 4.4 Liquidity and partial fills

**Superseded by section 21.1 (Revision 9): the cap now uses the previous session's traded quantity; same-session volume is never used.** ~~A simulated fill may not exceed **p% of the security's T+1 traded quantity** (`TOTTRDQTY`, post-session evidence).~~
- Proposed p = 1% **[DECISION D6]**.
- An order larger than this fills `floor(p% × qty)` shares, and the rest is carried over or expires (D5).
- Zero traded quantity means unfilled.

At ₹1,00,000 this cap will essentially never bind for NIFTY 50 stocks. It exists so the rule is defined, not assumed.

### 4.5 Market-wide halts

If T+1 is a calendar session but NSE halted trading (a market-wide circuit breaker at or near the open), the official files show it as a missing or abnormal session.
- **Rule:** if T+1's bhavcopy is missing or the index has no open, no fills happen and orders carry over.
- Detecting an intraday halt precisely is out of scope, and this is a documented limitation.

---

## 5. Corporate-action eligibility design

### 5.1 The historical gateway is unchanged

- `check_universe` and `load_backtest_data` keep refusing whole ranges.
- Phase 1 restrictions, the sealed dataset and its controls are untouched.
- The forward layer is a separate code path with its own tests.

### 5.2 Event classification (per member, looking ahead from T)

Each corporate action with `known_by ≤ T` and `ex_date > T` is classified:

| Class | Condition | Treatment |
|---|---|---|
| **RESOLVED** | Split, consolidation or bonus with `parse_status = 'parsed'`, ratio from an official source, and verified ex-date (`EX_DT` present in the Bc file); or a dividend with a cash amount | Stays eligible. Applied at the ex-date (S2) |
| **UNRESOLVED** | Rights, demerger, "other", `needs_review`, missing ratio or amount, or **no verified ex-date** (a record date only) | **Excluded from new allocations from the first session the event is known.** If held: **forced exit** (below) |
| **UNKNOWN STATUS** | Corporate-action data for T is missing or stale | No new buys for any security (fail closed). Existing positions held. Incident |

**Ex-date rules:**
- An ex-date is verified only when the official Bc file gives `EX_DT`, or the CF-CA export gives it, with source provenance.
- A record date alone is not an ex-date.
- An ex-date is never inferred. Adjustment ratios are never invented: an unresolved event is never adjusted, only avoided.

### 5.3 Forward gateway (`forward/data.py`)

For each member it calls the existing `_prices_for_security(..., allow_discontinuities=False, allow_unverified=False)`.
- `UnverifiedAdjustmentError` or `PriceDiscontinuityError` for one security marks **that security** RESTRICTED (excluded, exit if held) and is recorded. It does not stop the session.
- Membership verification remains a **whole-universe** check: an unverified membership refuses the session.
- *Revision 4 (D25, pending; **[Revision 17: D25 core APPROVED 2026-12-08 (section 30); the value 3 stays an unapproved, inactive D18 parameter]**):* price coverage is checked **per security**. A member without a price is `NO_PRICE` for that session. If ≥ 3 members have no price, the decision is VOID (C4). A whole-universe coverage check would VOID every session during a single suspension. The historical `check_universe` keeps its whole-range coverage check, unchanged.
- `guard_price_access` is called first, and the sealed period stays unreachable.

This adds one `ALLOWED` entry to the architecture test:
`("forward/data.py", "load_forward_snapshot", "_prices_for_security")`.
Its reason: "forward gateway: per-security restriction, no override". The test still fails for any other new caller.

### 5.4 Treatment of existing positions

- **Planned exit (superseded by Revision 3; see the register, CA-X).**
  - The exit is committed at the **first** decision close at which the event is known, and retried at every open until it fills. It is exempt from the K = 5 expiry.
  - Every failure cause is recorded and changes neither cash nor shares: market closed, suspended or no price, invalid open (never substituted by another price), band-blocked, band evidence missing, liquidity partial, decision VOID, kill switch (D21).
  - Held-through and long-suspension handling, late resolution booked forward only, and the tests are all in CA-X.
  - The original rule (commit at E−2) was:
  - a sell order is committed at the close of the session **two sessions before E**;
  - it fills at the open of the last session before E;
  - reason `ca_unresolved_exit`.
- **Late discovery.** If the event becomes known later than that, the exit is placed at the next possible open and recorded `LATE_CA_DISCOVERY`.
- **Held through the ex-date** (late discovery, or the exit unfilled because of bands):
  - the shares are valued at the **raw close**;
  - any entitlement (rights, demerged shares) is valued at **zero** until verified;
  - this understates value, which is conservative;
  - the exit is retried each session.
- **Re-entry.** An excluded security becomes eligible again only at the next scheduled rebalance after its ex-date, and only if the event has been resolved (verified ratio recorded) or has passed with no unresolved restriction remaining in the strategy's look-back.
- **Audit.** Every exclusion, exit and re-entry is an `eligibility` record row: security, event id, class, reason, source file hash and dates.

### 5.5 Naming

**Revision 2: no silent redistribution (D20), replacing the earlier "eligible-universe" design.**
- `EqualWeight` keeps its unchanged target, 0.60 × equity / N, with N = all point-in-time members with a price that session.
- The eligibility layer only **removes** the orders of excluded constituents, after the strategy has run. Their weight stays in cash as **excluded-weight cash**, and is never spread over the others.
- Each daily record lists every constituent below target, with a reason code: `BELOW_ONE_SHARE`, `CA_UNRESOLVED`, `BAND_BLOCKED`, `NO_PRICE`, `RISK_BLOCKED`, `LIQUIDITY_PARTIAL`, `UNFILLED_CARRIED`.
- The only residual reallocation is a member with no price on that session. The engine has always left such members out of N, and it is recorded each time.
- Name: **"whole-share executable equal-weight 60% paper portfolio (NIFTY 50 constituents, exclusions listed)"**. It is never called the NIFTY 50 equal-weight benchmark.
- The theoretical reference is a separate concept (section 7.1).

### 5.6 Accounting integrity

- Exits are ordinary simulated sells, with costs.
- Applied corporate-action entries are part of the reconciliation in section 3.6.
- No position is ever re-priced with an invented ratio.

---

## 6. Risk-control specifications (D8). All five are INACTIVE, and every threshold is UNAPPROVED.

**Revision 4.** This section replaces the Revision 1–3 text and is the precise specification for D8. Status of each part:
- **The five controls are a proposal.** Making them mandatory is D8, pending your approval. **[Revision 16: D8 APPROVED (2026-12-07): the C1–C5 specifications and their mandatory status before the official start. Every threshold stays UNAPPROVED and INACTIVE (D18), and no control is active.]**
- **The thresholds and numeric parameters are unapproved:** 25% classification-group, 4% weekly loss, 15% drawdown, θ_recover, and the stale-data parameters marked [P].
- **What is approved:** only the drawdown *behaviour* (D10: halt buys, sells allowed, manual reset) and keeping every threshold disabled.

Nothing here may be activated until you approve it explicitly. Activation needs, per control: `enabled = true`, a threshold (where the control has one), and an `approval_ref` that matches an `approval` record in the chain (D23).

### 6.1 Rules common to every control

**Configuration.** `experiments/phase8a_risk.toml` (created at implementation, after approval) contains, per control:

```
enabled = false
threshold = <none>
approval_ref = ""
```

- The defaults ship disabled, with **no thresholds filled in**.
- The proposed values appear only in documents.

**Start guard.** The evaluation-start guard refuses to write the official genesis unless every control that D8 makes mandatory is enabled, has its approved parameters, and has a matching approval record.

**Invariants: risk controls never increase permitted exposure or loosen any restriction.** Each is enforced by a property-based test over random states and order sets.

| # | Invariant |
|---|---|
| P1 | The overlay's output orders are a subset of its input orders (matched by order id). **No control ever creates a buy** |
| P2 | For every buy, value_out ≤ value_in |
| P3 | Controls C1–C4 never remove or shrink a **sell**. Only the kill switch (C5) cancels sells, and corporate-action exits are subject to D21 |
| P4 | No control reads or writes `PortfolioConstraints` (10%, 60%, 0.5%), `CostModel`, `ExecutionModel`, the duplicate rule, the no-short rule, eligibility exclusions or band rules. The engine's own checks run **after** the overlay, unchanged |
| P5 | A disabled control is the identity function. It is not evaluated, and records `status: DISABLED` (no "would trigger" values, so nothing can tempt anyone to tune a threshold) |
| P6 | Output is a deterministic function of (persisted state, snapshot, configuration). After a restart, the same inputs give the same decisions |
| P7 | When a control **cannot be computed** (missing input, exception), it **fails closed**: all buys are blocked with `CONTROL_UNAVAILABLE:<control>`, sells are unaffected, and an incident is recorded. A missing input never relaxes a control |

**Measurement conventions.**
- Times: IST.
- E_t is paper-portfolio closing equity on the **official** chain: cash plus Σ whole shares × official raw close, after all simulated costs, including credited dividends. A position without a valid close is valued at its last valid close and flagged `STALE_VALUATION` (D22).
- "Close of T" means the decision run for T, after T's accounting check passes.
- Risk state (peak equity, week-start equity, active halts, kill switch) is **derived from the chain** at every start and must equal the last persisted `risk_state`. A difference halts the runner (an accounting-class incident).

**Order of application (at the close of T, on the strategy's intended orders):**
1. C5 kill switch.
2. C4 stale data.
3. Eligibility: corporate-action, band and pre-trade exclusions (section 5, D20). Not a risk control; restrict-only.
4. C3 drawdown.
5. C2 weekly loss.
6. C1 classification group.
7. The engine at the fill: 10% per position, 60% invested, cash, duplicates, no-short.

Every control's status is recorded, and the first one that blocks an order is recorded as its binding reason.

**Pending carried orders.** When C1–C3 trigger, carried-over buys (D5) for the affected scope are cancelled with `CANCELLED_RISK`, because a carried buy would add exposure that the control now forbids. Carried sells are kept.

### 6.2 C1: classification-group exposure limit (CGEL)

Provisional. It is **not** called a sector cap until the D9 methodology is approved. Proposed L = 25%: **unapproved, inactive.**

| Item | Specification |
|---|---|
| Group | The constituent's label in the latest valid daily snapshot of the NSE Indices `ind_nifty50list.csv` fetched on or before T. Revision 4 verification: the labels are **Sector-level** names of the NSE Indices structure (July 2023 version, the current one; see the register, D9). Group = Sector, provisionally |
| Measurement period | Point-in-time, at each close of T |
| Formula | G_g,T = Σ over i in g of (shares_i × close_i,T). Projected P_g = G_g,T + Σ (committed and carried buy values in g) |
| Rule | For each intended buy b, in security-id order (deterministic): allowed = max(0, L × E_T − P_g); value_out = min(value_in, allowed); if floor(value_out / (close_b,T × 1.001)) < 1 the buy is **blocked** (`CGEL`); otherwise P_g += value_out |
| Effect | Blocks or shrinks **new buys only.** No forced selling. A drift breach (G_g,T / E_T > L) is recorded each session as `CGEL_DRIFT_BREACH` |
| Reset | None: it is evaluated per order |
| Interaction | Applied after C3 and C2. The engine's 10% and 60% limits still apply afterwards. Sells are ignored. Not expected to bind often at target (the largest group is 12 / 50 × 60% = 14.4%), but how often it binds is measured, not assumed |
| Failure behaviour | Constituent not in the snapshot: group `UNMAPPED` (not exempt) plus an incident. Snapshot fetch failed today: the previous snapshot is used if fetched within the last [P] 5 scheduled sessions, otherwise P7 (all buys blocked). A label change applies from its snapshot date, never back-dated |

### 6.3 C2: weekly loss limit (WLL)

Proposed L = 4%: **unapproved, inactive.**

| Item | Specification |
|---|---|
| Measurement period | ISO calendar week (Monday to Sunday, IST) |
| Week-start reference | W = E at the close of the **last scheduled session before the week's first scheduled session**. For the week containing genesis, W = initial capital |
| Formula | r_T = E_T / W − 1 at each close T in the week. No external cash flows exist (a paper portfolio), so no flow adjustment is needed |
| Trigger | r_T ≤ −L |
| Effect | All new buys blocked at T's close and at every later close **in the same ISO week**; carried buys cancelled. Sells continue. No liquidation |
| Reset | Automatic: the first close of the next ISO week is evaluated against the new W. The blocked buys are **not** re-sent; the benchmark's next scheduled rebalance handles them, and each is recorded as a deviation |
| Interaction | Subordinate to C3 (if C3 blocks, C2 is recorded but not binding). Independent of C1 |
| Failure behaviour | W or E_T unavailable (data VOID, reconstruction failure): P7 for that decision |

### 6.4 C3: maximum drawdown (DDC)

**Behaviour approved (D10). θ (proposed 15%) and θ_recover (proposed θ − 5 pp) are unapproved and inactive.**

| Item | Specification |
|---|---|
| Measurement period | From genesis, at each close (official chain only) |
| Formula | Peak_T = max(E_s) over s ≤ T, with Peak at genesis = initial capital. **Never reset.** DD_T = 1 − E_T / Peak_T |
| Trigger | DD_T ≥ θ at a close. State `DRAWDOWN_HALT` |
| Effect | All new buys blocked (including rebalance top-ups); carried buys cancelled. Positions held. Sells continue (trims, index exits, corporate-action exits) |
| Reset | Manual: a review note, then `risk-reset --control drawdown --approval-ref`, which writes a `risk_reset` record. Refused if the kill switch is active, the chain is unverified, an accounting check failed, data is stale, or DD_T ≥ θ_recover |
| Recovery | Buying resumes only when DD_T < θ_recover at a close **and** a valid `risk_reset` exists |
| Interaction | Overrides C2 and C1. The benchmark methodology is unchanged, and blocked orders are recorded as deviations. The theoretical reference is never affected |
| Failure behaviour | Peak or E_T not reconstructible: P7 (all buys blocked) plus an incident |

### 6.5 C4: stale-data protection (SDP)

**[TB8 documentation consistency fix (Revision 14):** the band rows of the table below are corrected to D29-T (26.2) and D29-R (26.3). The superseded rows are kept after the table.**]**

Threshold-light. The parameters marked [P] are proposals and unapproved. Evaluated before every decision and every execution.

| Input | Stale or missing if | Effect | Reset |
|---|---|---|---|
| Bhavcopy for T | Absent; file trade date ≠ T; parse failure; row count < [P] 50% of the trailing-20-session median | Decision **VOID (data unavailable)** | Automatic once valid |
| Member prices for T | A member has no row, or close equal to the previous close with traded quantity 0 | **Per security:** `NO_PRICE` (no buy, valued at last valid close, flagged). If **≥ [P] 3 members** lack a price, the decision is VOID (data unavailable). *Revision 4 fix:* the earlier rule ("any member missing means VOID") would have VOIDed every session of a single suspension. The forward gateway checks price coverage per security, while membership verification stays whole-universe (D25) | Automatic |
| Index levels for T (NIFTY 50 and NIFTY50 Equal Weight) | Absent | Decision VOID (needed for references and features) | Automatic |
| Membership | Membership not verified through T+1 (official changes not ingested for an announced effective date ≤ T+1, D24) | Decision VOID | Automatic once the changes are ingested |
| Corporate-action data | Bc file for T absent or unparsed, or CF-CA refresh failed | No new buys (corporate-action status UNKNOWN). Sells allowed | Automatic |
| Band regime evidence for execution at S (D29-T) | `eq_band_changes_<S>.csv` (**the file dated S**, published on T's evening) or the `sec_list` published after T's close is absent; or its `Last-Modified` is before T's close; or it fails validation (header, band values, duplicates, member consistency: D29-T item 3); or it was **not fetched, validated, hashed and anchored in T's record before 08:45 IST on S** | **No opening fill on either side at S** (`BAND_EVIDENCE_UNAVAILABLE`): for every security if a file is missing or invalid, for the affected security if only its row fails. Orders carried (D5, D26); CA-X exits retried. The decision itself is not VOIDed by this row | Automatic, per session |
| Opening-limit evidence for execution at S (D29-R, conditionally approved for paper-trading simulation design only) | `NSE_CM_security_<T>.csv.gz` is missing, invalid, stale or inconsistent (26.3 item 6), or was not anchored in T's record before 08:45 IST on S | **No opening fill** for the affected securities at S (`BAND_EVIDENCE_UNAVAILABLE`). An assumed range is never used | Automatic, per session |
| Late replacement of any file above | Re-fetched after the cut-off with a different SHA-256 | Incident `BAND_FILE_REPLACED`. **The execution decision at S is never re-evaluated**: no retroactive change to fills, cash or positions. Affected fills are flagged `REGIME_EVIDENCE_REVISED` | — |
| Band-hit file `bh<S>` (post-session) | — | **Audit only. Never a prerequisite for execution.** Its absence never blocks a fill, and its content never accepts or rejects one. Fills on days a security appears in it are counted and reported | — |
| Classification snapshot | See C1 | See C1 | Automatic |
| Calendar | T+1 not in the published calendar | Decision VOID | Automatic |
| Clock | Offset > [P] 1 s from NTP | Run refused (`CLOCK_UNSYNCED`) | Automatic once synchronised |

**Superseded C4 band rows (pre-TB8 wording, kept for the record; not in effect):**

| Input | Stale or missing if | Effect | Reset |
|---|---|---|---|
| Band data (pre-trade) [SUPERSEDED] | `sec_list` Last-Modified before T's close, or fetch failed; `eq_band_changes_<T>` absent | No new buys | Automatic |
| Band data (post-session, execution) [SUPERSEDED] | `bh<T+1>` absent or invalid | No fills at T+1 (`UNFILLED_BAND_EVIDENCE_UNAVAILABLE`); orders carried (D5, D26) | Automatic |

Why they were superseded:
- the pre-trade row used `eq_band_changes_<T>` (the file for session T) instead of the file dated S;
- it blocked only buys, where D29-T fails closed on both sides;
- the post-session row made the same-session `bh` file an execution prerequisite, which is look-ahead (22.3).

**Failure behaviour.** If the stale-data check itself errors, the decision is VOID (fail closed).

**Interaction.** It runs before everything except the kill switch. It never loosens anything: its only outputs are VOID, buy blocks and no-fill.

### 6.6 C5: emergency kill switch (EKS)

| Item | Specification |
|---|---|
| Triggers | Manual: `aura forward kill --reason`, which writes a `kill_switch` record plus a host flag file. Automatic: accounting failure; chain-verification failure; state- or risk-state reconstruction mismatch; anchor-repository history rewrite detected. **[Revision 16 (D21 clarification 2): this is the controlling trigger list, and the register's D8 C5 row is aligned to it. Each trigger maps to an integrity category in 17.7 (29.3). A clock offset over the limit and a data failure are C4 conditions that VOID the session; they are not automatic kill-switch triggers. Repeated VOIDs lead to a D11 validity review (R1, pending); they are not an automatic kill-switch trigger either. Making either of them an automatic trigger would be a new decision, which has not been made.]** |
| Effect | Committed and carried orders are cancelled (`CANCELLED_KILL`); no new orders; positions held and valued daily; the shadow recorder continues (no orders). **Corporate-action exits: D21 (pending)**. Option (a): cancelled like everything else. Option (b), recommended: they continue, because they only reduce risk. **[Revision 16: D21 option (b) APPROVED with the integrity override (2026-12-08). CA exits continue only under a manual kill switch whose reason code is on the closed non-integrity list, and only in a session that is not VOID. Under any integrity trigger, already-committed CA exits are cancelled (`CANCELLED_KILL`) and none are committed (17.7, 29.3). Index-leaver exits are not CA exits: D21 does not cover them, so a kill switch cancels them like any other order (29.2).]** |
| Liquidation | Only by a separate, per-incident approval (`--liquidate --approval-ref`) |
| Reset | `aura forward resume --approval-ref`, which writes `kill_switch_release`. Never automatic. Refused while an automatic trigger's cause is unresolved |
| Failure behaviour | If the flag file and the chain disagree, the switch is treated as **active** (fail closed) |
| Exposure note | The kill switch freezes trading. It never raises any limit, but by cancelling trims it can leave exposure above what the plan would have produced. This is recorded, and it is what "freeze" means |

### 6.7 Existing controls are not modified

- 10% per position and 60% invested stay in `PortfolioConstraints`. The start guard asserts they equal `phase2.toml`.
- Duplicate rejection and no-short (`NOT_HELD`) remain the engine's.
- The ATR stop and 0.5% risk per trade remain in code, unchanged, and do not act on the equal-weight benchmark (D7).

### 6.8 Risk-control test cases (all synthetic)

| Scenario | C1 CGEL | C2 WLL | C3 DDC | C4 SDP | C5 EKS |
|---|---|---|---|---|---|
| Disabled (default) | Identity; `DISABLED` recorded | Same | Same | Same | Same |
| Enabled without `approval_ref` | Configuration refused | Same | Same | Same | Same |
| Normal operation | Buy below the limit passes unchanged | r above −L: no effect | DD below θ: no effect | All inputs fresh: no effect | Inactive: no effect |
| Breach | Buy shrunk to the limit; under one share means blocked; drift breach recorded with no sell | r = −L exactly triggers; −L + ε does not; buys blocked for the rest of the week; sells pass | DD = θ exactly triggers; buys blocked; sells pass; carried buys cancelled | Each row of 6.5 triggers its effect | Manual trigger cancels orders; no new orders |
| Reset or recovery | n/a | New ISO week re-evaluates; first-week W = capital; holiday weeks | Reset refused while DD ≥ θ_recover or the kill switch is active; buying resumes only with DD < θ_recover **and** a reset record | Recovers automatically when data is valid | Resume needs an approval reference; refused while the cause is unresolved |
| Stale data | Snapshot older than 5 sessions: buys blocked | Stale E: P7 | Stale E: P7 | — | Kill switch still applies |
| Missing data | Unmapped constituent goes to `UNMAPPED` plus an incident | Missing W: P7 | Missing peak: P7 | ≥ 3 members missing: VOID; 1–2 missing: per-security `NO_PRICE` | Flag and chain disagree: active |
| Restart | Same output after restart (P6) | Restart mid-week: same W and state | Restart during a halt: the halt persists | Restart mid-run resumes at the first missing stage | Restart keeps the switch active |
| Kill switch active | Not evaluated (frozen) | Not evaluated | Not evaluated | Still evaluated (for records) | D21 (a) versus (b) for corporate-action exits **[Revision 16: D21 (b) approved. Tests: a carve-out under a listed non-integrity reason; no carve-out for an unlisted or missing reason code (fails closed); no carve-out under an integrity trigger; a committed CA exit is cancelled when an integrity kill switch fires; no orders in a VOID session; index-leaver exits cancelled under any kill switch]** |
| Invariants | P1–P7 property tests over random states and orders, including "no control creates or enlarges a buy" and "the engine's 10% and 60% checks are still applied afterwards" |

---

## 7. Benchmark and shadow-model design

### 7.1 Benchmark methodology (to freeze in `phase8a.toml` before genesis)

| Item | Proposal |
|---|---|
| Three concepts (Revision 2) | **(1) Theoretical reference:** the official NSE "NIFTY50 Equal Weight" price index, 60% constant mix with zero-yield cash. It is already in the verified `ind_close_all` ingestion (972 sessions) **[D19]**. **(2) The whole-share executable paper portfolio** (this table). **(3) Shadow predictions** (section 7.2). They are computed and recorded separately |
| Universe | **[Revision 16, D24 APPROVED: the universe for the decision at T is the NIFTY 50 members effective at T+1 (the fill session), as known at T's cut-off, keyed by `security_id` and ISIN (17.3). Index leavers exit under D24 rules 1–4 (17.3, 29.2). The test-only equivalence with `Engine.run` runs both engines on the same universe. The existing engine and strategy code is unchanged.]** ~~NIFTY 50 point-in-time members (existing membership build) on T with a price on T.~~ *(superseded, pre-D24 wording)* Excluded constituents (section 5, bands, risk) stay in the universe and their orders are removed (D20, pending). Index changes are normally announced in advance. Under D24 rule 1, a removal known before the previous session's cut-off exits at the open of the last member session, which is the same timing as the existing `leaves_index` rule |
| Weighting | Equal: target = 0.60 × equity_T / N_tradable (the unchanged `EqualWeight`). **No redistribution**: an excluded constituent's weight stays as excluded-weight cash (D20) |
| Capital | **₹1,00,000, retained provisionally (Revision 3, D1).** Realised exposure (about 22% on 2026-12-03 arithmetic) is reported separately from the theoretical 60% reference. ₹32,00,000 analysed, not adopted |
| Rebalance | First session's close, then the last session of each calendar month (unchanged). Band 20% (unchanged) |
| Rounding | Whole shares, floor (engine). The residual stays in cash. A security whose target is under one share gets none (`BELOW_ONE_SHARE`). **Effect at ₹1,00,000: section 1.6, [DECISION D1]** |
| Cash | Uninvested and unremunerated (no interest, as in Phase 2) |
| Settlement | T+1 settlement is not modelled, and same-day sale proceeds can fund buys, as in the engine. Counted and reported |
| Corporate actions | Raw shares. Verified split, bonus or consolidation adjust shares. Dividends as cash ([D4]). Unresolved events are excluded or exited (section 5) |
| Costs | `zerodha_retail` delivery with 10 bp slippage (primary). Sensitivity: 25 bp, and `flat20` (reported only) |
| References | NIFTY 50 **price-return** index (official `ind_close_all`). **It is not a total-return benchmark, and is never described as one.** Also cash |
| TRI | Investigated separately (the NSE Indices historical TRI data on niftyindices.com is the candidate official source). Not introduced until verified and approved **[D12]** |

### 7.2 Shadow model

- **Load.**
  1. Read the file bytes.
  2. Check the SHA-256 against `73c488c8…178a`. **On a mismatch, refuse before unpickling** (a tampered pickle can execute code).
  3. Check the type is `RidgeWindows` with `window == 20` and `alpha == 100`.
  4. Check `sklearn.__version__ == "1.9.1"` (and the numpy and pandas versions) against the freeze manifest. A mismatch refuses.
- **Feature-code hash.** SHA-256 of `models/features.py`, `models/sequences.py`, `models/scaling.py`, `models/linear_baseline.py`, plus `INPUT_FEATURES`. It must equal the manifest.
- **Inputs.**
  - Panels for the members tradable at T from the forward snapshot, with the same `step_values` function.
  - A member without a complete 20-session window, or one that is RESTRICTED, is **not scored** and recorded as `MISSING:<reason>`.
  - Excluding a restricted member changes the cross-sectional scaling of the others. This is documented, and is the same rule as training (windows never cross restricted events).
  - **Revision 2: universe frozen and independent of execution.**
    - The shadow universe is the point-in-time NIFTY 50 members with a complete, valid input window: the training rule.
    - Cross-sectional scaling uses the members' statistics, exactly as in `scaling.cross_sectional`.
    - **The paper portfolio's exclusions** (capital/whole-share, bands, liquidity, risk blocks, corporate-action *exits*) **never change the shadow universe or its scaling.**
    - The only gap is **data validity**: a member whose adjusted inputs cannot be built without crossing an unresolved event has no finite inputs. `cross_sectional` then leaves it out of the statistics, as training would have. This is recorded as `MISSING:DATA_VALIDITY`.
    - The shadow stage reads the snapshot, not the eligibility or risk output (enforced by an import-architecture test).
- **Output.** A `shadow` record: {security_id, symbol, score, rank} for each scored member, the count of missing members, the model hash, the feature hash and the snapshot ID.
- **Isolation.**
  - The benchmark and risk modules never import `forward/shadow.py`.
  - The runner writes shadow output **after** `benchmark_decision` and `risk_decisions` are fixed.
  - A test checks that removing the shadow stage leaves the benchmark records byte-identical.
- **No learning.** No fit, no partial_fit and no write-back. The model file is opened read-only, and its hash is checked every session.
- **Other models.**
  - A hard-coded allowlist: the portfolio strategy class must be `EqualWeight`, and the shadow class must be `RidgeWindows`.
  - An architecture test: `aura.forward` imports no `xgboost`, `torch`, `aura.models.deep`, `xgboost_model` or `xgboost_regressor`.
  - No Transformer, TFT, PatchTST or ensemble code exists, and none is added.

### 7.3 Evaluation methodology freeze (from section 11 of the Phase 8A brief)

The following are added to `PHASE8_EVALUATION_METRICS.md` at freeze:

**Benchmark metrics:**
- net cumulative return, maximum drawdown, turnover, itemised transaction costs, exposure;
- Sharpe and Sortino (rf = 0, √248);
- **tracking error**: sd(r_portfolio − r_NIFTY50 PR) × √248, against the price-return index, labelled as such.

**Shadow metrics:**
- rank IC (Spearman, 10-session open-to-open excess return), with a 90% moving-block bootstrap CI (10-session blocks, 10,000 resamples, fixed seed);
- number of valid evaluation sessions;
- missing predictions (per session and in total);
- **ranking stability**: mean Spearman correlation between the rank vectors of sessions t and t+1, and of t and t+10, on common members.

**Rules:**
- The final IC is computed **once**, by `final.py`, after session 500 and chain verification.
- No intermediate shadow result is computed by any tool; `audit.py` cannot import the metric functions (architecture test).

**Documented limitations:**
- overlapping 10-session targets create serial correlation, which the block bootstrap and the Newey–West cross-check only partly address;
- 500 sessions cover one or two market regimes, so the result is regime-specific;
- detectable IC is about 0.05 (metrics document, section 1).

---

## 8. Immutable record architecture

### 8.1 Record format

Each record is one canonical JSON object:
- UTF-8 with sorted keys and no whitespace;
- floats as strings in fixed formats (₹ amounts to 2 decimals, prices to 2, shares as integers, scores to 10 significant digits);
- no NaN.

```
{ "schema": "aura.forward.v1", "type": "<type>", "session_date": "YYYY-MM-DD",
  "session_no": n, "seq": global_sequence_number, "created_utc": "...", "created_ist": "...+05:30",
  "host": "<host id>", "code_commit": "<git sha>", "manifest_sha256": "...",
  "prev_hash": "<64 hex>", "payload": {...}, "record_hash": "<sha256 of all fields above>" }
```

### 8.2 The daily record

The `daily` record payload (session T) contains:
- trading date, IST timestamp, snapshot ID (and the source-file hashes);
- benchmark allocations (targets, intended orders);
- linear shadow predictions and ranks;
- model, feature-code and configuration hashes;
- risk decisions (per control: status, values, binding reason);
- simulated orders (committed for T+1);
- simulated fills executed at T's open, with itemised costs;
- portfolio accounting (cash, positions, invested, equity, realised and unrealised, check result);
- the benchmark reference level (NIFTY 50 PR close);
- eligibility exclusions;
- incident references.

It also carries `prev_hash` (the previous record's hash) and its own `record_hash`.

Stage records (`snapshot`, `execution`, and so on) are chained individually. The `daily` record contains their hashes, so one hash per session commits to everything.

Other record types:
`genesis`, `approval`, `ca_applied`, `eligibility`, `incident`, `correction`, `void`, `kill_switch`, `kill_switch_release`, `risk_reset`, `anchor_receipt`, `backup_receipt`, `audit_250`, `evaluation_closed`.

### 8.3 Rules

- **Append-only.** A record is never modified or deleted. The file store is write-once (`os.link`, mode 0444). The PostgreSQL mirror table has `UPDATE` and `DELETE` revoked from the runner role, and a trigger that raises on either.
- **Corrections.** A `correction` record names the hash of the record it corrects, the field paths, the old and new values, the reason and an approval reference. Evaluators apply corrections in order. The original stays in the chain.
- **VOID.** If a session's `daily` record is not anchored by 08:45 IST on T+1:
  - a `void` record is written for T: its committed orders are `CANCELLED_VOID`, and no decision from T executes;
  - fills of orders anchored for T−1, executed at T's open, remain valid: they were committed before T opened, and they are recorded in the `void` record's execution section;
  - VOID sessions do not count towards the 500 **[DECISION D11]**.
  - **Revision 2 (register, D11).** Definitions: scheduled session, valid session, VOID (operational) and VOID (data unavailable).
    - The evaluation ends at the **500th valid session or the 525th scheduled session, whichever comes first** (extension capped at 5%). Otherwise it is INCOMPLETE and never extended further.
    - Operational VOID above 5%, or 3 in a row, triggers a validity review. Above 10% the evaluation is COMPROMISED.
    - The 11 sessions after the end supply shadow labels only.
- **Verification** (`aura forward verify`):
  1. recompute every hash;
  2. check every `prev_hash` link, a single genesis and no forks (no two records with the same `prev_hash`);
  3. check the sequence numbers are contiguous;
  4. check the file store and the database mirror are identical;
  5. check every anchored hash matches;
  6. rebuild state and compare it with the last `portfolio_state`.

### 8.4 Git anchoring

- **Branch:** `forward-ledger-anchors`. **Creating it needs your permission [D13].**
  - It is an orphan branch holding only `anchors/YYYY/YYYY-MM-DD.json`: {session_date, session_no, daily_record_hash, chain_seq, created_ist}.
  - **No prices, no positions and no credentials** go into Git.
- **Timestamp evidence.** The committer date is client-set and can be faked, so the deadline evidence is:
  1. GitHub's server-side push time (the repository activity or events API, read back and stored in an `anchor_receipt`);
  2. optionally, an RFC 3161 timestamp token from a public timestamp authority **[D14]**.
- **Branch protection** (repository settings; your action): no force-push, no deletion on `forward-ledger-anchors`.
- **Push credential.** A repository deploy key with write access on the host, stored outside the repository (for example `/etc/aura/anchor_key`, mode 0400). Never in Git or `.env`.
- **Revision 2 (register, D13).** GitHub deploy keys are repository-scoped, not branch-scoped.
  - **Approved (D13):** the `forward-ledger-anchors` branch lives in a **dedicated private repository**, so the host's write key cannot reach the code repository and its protections stay untouched.
  - Each anchor commit adds exactly one new file; the verifier rejects modifications, deletions and duplicates.
  - Deadline evidence comes from GitHub's push-activity timestamp plus a recommended RFC 3161 token. No trusted timestamp means VOID.

### 8.5 Durable storage and backup

| Layer | Content | Location |
|---|---|---|
| Primary | Record files and raw source files (bhavcopy, PR bundles, band files), plus snapshot files | Host disk: `/srv/aura/forward/{ledger,snapshots,raw}` |
| Mirror | `forward_records` table (append-only) | `aura_forward` PostgreSQL on the host |
| Off-host backup | Daily encrypted, versioned backup of the forward store and a `pg_dump` of `aura_forward` | Object storage with versioning and object lock (WORM), in a different provider or region **[D15]** |
| Anchor | Daily record hash | GitHub `forward-ledger-anchors` |
| Frozen artefacts | Model `.pkl`, the freeze manifest, the environment lock file | Off-host backup **now** (B1), and on the host |

**Recovery:**
1. Restore the store and the database dump to a new host.
2. Run `aura forward verify`: hashes, links, anchors and state rebuild.
3. Resume only if verification passes.

A **monthly restore drill** restores the latest backup to a scratch directory and verifies it. Its result is written as a record.

---

## 9. Database and hosting requirements

**No persistent host exists.** This container is ephemeral, so nothing is deployed and the runner is not installed.

| Requirement | Specification |
|---|---|
| Compute | Linux VM or dedicated host, always on. 2 vCPU, 4–8 GB RAM, 60 GB SSD. A UPS-backed or cloud VM |
| Software | The pinned Python (the version the freeze uses: **3.13.x as used here, or a deliberate re-pin with a re-hash [D16]**), with a lock file of exact package versions (numpy 2.5.3, pandas 3.0.5, scikit-learn 1.9.1). PostgreSQL 16 |
| Database | `aura_forward`, separate from `aura_real`, with an `AURA_FORWARD` marker table. It needs look-back history: at least 55 sessions before the start for the shadow model. Proposed: ingest from official sources from 2026-06-01 **[D17]**. `aura_real`'s accepted range is not extended. **Revision 2:** warm-up data is used only for look-back and system testing (never for tuning the model, benchmark, thresholds or protocol). Records carry `chain_kind` REHEARSAL or OFFICIAL; rehearsal chains are never anchored officially and have no metric functions. The overlap with `aura_real` is cross-checked, never edited |
| Scheduler | systemd timers: ingest and run at 18:00 IST, retried every 30 minutes to 06:30, anchor deadline 08:45. The `TZ=Asia/Kolkata` service, with logic in UTC and IST conversion explicit |
| Time | `chrony` against at least 3 NTP sources. Run refused if the offset is > 1 s. The offset is logged in every record |
| Network (outbound HTTPS only) | `nsearchives.nseindia.com`, `www.nseindia.com` (corporate-action API, if used), `www.niftyindices.com` (constituents, TRI investigation), `github.com` (SSH or HTTPS push), NTP (UDP 123), the backup endpoint, and the alert endpoint. No inbound ports except SSH from your IP |
| Credentials | Deploy key (anchor branch only), backup credentials and alert token in `/etc/aura/` (root-owned, 0400) or a secrets manager. **None in Git**, and the runner refuses to start if the repository contains `.env` |
| Monitoring | A dead-man's-switch ping on each successful stage, so a missed ping alerts. Alerts on: data not published by 23:45, VOID, accounting or chain failure, kill switch, clock offset, disk > 80%, backup failure |
| Failed-run recovery | Idempotent stages (section 3.5). The runner resumes after a crash at the first missing stage |
| Duplicate-run prevention | Advisory lock, lock file and write-once records |
| Missed sessions | Detected against the NSE calendar. A missed decision becomes VOID (section 8.3). Pending orders carry over under D5. More than 5% VOID sessions, or 3 consecutive, triggers a validity review (plan section 9.3) |
| Backups | Daily off-host plus monthly restore drill (section 8.5) |
| Access | Single operator account, SSH keys only, unattended security updates, full-disk encryption |

---

## 10. Testing plan

All tests use **synthetic data** (the existing `tests/synthetic.py` and `tests/backtest_synthetic.py` patterns) in `aura_test`. No model is evaluated and no backtest is run on real data. The shadow model is tested with a **synthetic** `RidgeWindows` fitted on random arrays, and the hash check is tested with a temporary file.

| Area | Test file | Key cases |
|---|---|---|
| Session-by-session execution | `test_forward_session.py` | Orders decided at T fill only at T+1's open; nothing fills at T's close; sells before buys; whole shares; carry-over and expiry (D5); equivalence with `Engine.run` (section 3.7) **[Revision 16: the expiry at K = 5 applies to ordinary carried orders only. CA exits and index-leaver exits are retried past K (D5/D24 clarification), and an exempt exit still never fills without valid evidence. The `Engine.run` equivalence uses the same universe for both engines (7.1)]** |
| Point-in-time membership and leaver exits (D24) | `test_forward_membership.py` | **[Added, Revision 16]** G2-MEM-01 universe at T = members effective at T+1 as known at T's cut-off (add and remove boundaries); G2-MEM-02/03 announcement before or after the cut-off, with the anchored fetch time as proof; G2-MEM-04 missing constituent file → VOID; G2-MEM-05 file and table mismatch → VOID; G2-MEM-06 rename with the same ISIN keyed by `security_id`; G2-MEM-07 ISIN change verified or unverified (D25 classes, ~~pending~~ **[Revision 17: approved 2026-12-08; precedence per 18.1, D25-DC1]** **[Revision 18: that precedence order and its conflict rule are approved by you]** **[Revision 19: an ambiguous or conflicting mapping is TRANSITION_UNRESOLVED, in n_gap, with an incident (approved split)]**); G2-MEM-08 pre-listing constituent (D25 PRE_LISTING, ~~pending~~ **[Revision 17: approved 2026-12-08; a leaver exit is deferred, not discarded, D25-DC3]**; CA-X pending); **G2-MEM-09** rule 1: removal known before the previous session's cut-off → sell at the open of the last member session; **G2-MEM-10** rule 2: late announcement before the effective date → sell at the first feasible open after discovery; **G2-MEM-11** rule 3: discovery after the effective date → `MEMBERSHIP_LATE`, earlier decisions byte-identical, sell at the first feasible open after discovery; **G2-MEM-12** rule 4: an exit failing for a missing price, band limit (D29-R) or liquidity (D6) is retried each session **past K = 5** and **never expires**, while VOID sessions, an active kill switch and missing evidence still block it (no bypass); G2-MEM-13 the shadow model uses the same universe; G2-MEM-14 genesis seeding verified against the constituent file, with a mismatch refusing genesis |
| Accounting invariants | `test_forward_accounting.py` | Cash and share reconciliation including CA entries; a deliberately corrupted state raises `AccountingError` and halts; state rebuild from the chain equals the stored state |
| Transaction costs | `test_forward_costs.py` | Itemised costs equal `CostModel` for each fill; same-day aggregation; DP charged once per security per day; independent reference (`tests/cost_reference.py`) |
| Corporate-action exclusions | `test_forward_eligibility.py` | Unresolved event: excluded from buys from `known_by`; held position exits at the open before the ex-date; late discovery; held through the ex-date and valued conservatively; verified split adjusts shares; record date only counts as unresolved; no ratio is ever invented; audit rows |
| Gateway not weakened | `test_backtest_gate_architecture.py` (+1 entry), `test_forward_gateway.py` | Historical `load_backtest_data` still refuses the whole range; the forward path restricts only the affected security; any other new caller still fails the scan |
| Price bands | `test_forward_bands.py` | Fixed-band limit from `PREV_CL_PR` blocks a buy at the upper limit; "No Band" plus `bh` H blocks a buy and L blocks a sell; missing `bh` means unfilled; stale `sec_list` means no buys; unknown band value means UNKNOWN; provenance stored; parser on the real headers observed in section 1.13 (synthetic rows) **[Superseded (TB8, Revision 14 documentation fix): the `bh` cases and the `PREV_CL_PR` limit are replaced. Tests must cover limits from `PricRg` and tick from `BidIntrvl` (26.3); `eq_band_changes_<S>` and `sec_list` selection and validation (D29-T); fail closed when any file is missing, invalid, late or unanchored; a late replacement raising an incident with no retroactive change; and `bh` absence having no effect on execution.]** |
| Liquidity execution (D6) | `test_forward_liquidity.py` | **[Added, Revision 15]** The permanent T-D6-ORDER suite (24.5; TB1, a prerequisite): all 13 cases a–m and the randomised property test, run against the real feasibility layer (F1–F3) and the unchanged `Engine._buy` and `Engine._sell` (E1–E7); cap_S = floor(p × V_T × min(1, r)); TV = min(RV, (cap_S + ½) × p_fill); cap 0 → no engine call (`LIQUIDITY_ZERO_CAP`); the cash loop's undershoot recorded, not corrected; p taken only from a profile, never hard-coded. Runs in CI on 3.12 and 3.13. A prerequisite before implementation can be considered verified (26.1). The scratchpad harness (25.1) does not substitute for it |
| Missing market data | `test_forward_stale.py` | Missing bhavcopy, missing member, missing index level, wrong file date: VOID or no buys as specified |
| Stale data | same | `sec_list` Last-Modified older than T−1; zero-volume unchanged close; calendar gap; clock offset > 1 s refuses the run **[Superseded (TB8, Revision 14 documentation fix): `sec_list` and `eq_band_changes_<S>` must be after **T's close**, not T−1 (D29-T).]** |
| Duplicate daily runs | `test_forward_runner.py` | A second concurrent run is refused by the lock; a rerun after completion is a no-op; a crash injected between each pair of stages resumes and gives the same final chain as an uninterrupted run |
| Hash chain | `test_forward_ledger.py` | Canonical serialisation is stable; a one-byte change is detected; a broken link, a fork or a sequence gap is detected; overwrite is impossible (`os.link` refuses); the database mirror refuses UPDATE and DELETE; a correction links to its target and leaves it intact |
| Backup restoration | `test_forward_store.py` | Back up, delete locally, restore and verify; tampering with the backup is detected; a database or file mismatch is detected |
| Anchoring and deadline | `test_forward_anchor.py` | Against a local bare repository: the anchor contains only hashes (scanned for prices and keys); a push after 08:45 (mocked server time) gives VOID; anchor mismatch is detected |
| Risk triggers | `test_forward_risk.py` | Each control: disabled means not evaluated; enabled without `approval_ref` is refused; trigger exactly at and around the threshold; the specified effect; reset; restrict-only (a property test over random order sets); order of application |
| Kill switch | same | Manual and automatic triggers cancel committed orders; no new orders; resume needs an approval reference; shadow keeps recording |
| Simulated fills only | `test_forward_no_broker.py` | `SimulatedFill` rejects any `fill_kind` other than SIMULATED; an AST scan of `aura.forward` finds no imports of broker SDKs (`kiteconnect`, `smartapi`, `upstox`, `dhanhq`, `fyers`, `breeze`, `alice_blue`, `ib_insync`, and others) and no HTTP POST or PUT except the allowlisted anchor (git) and backup modules; no module reads `*_API_KEY`, `*_SECRET` or `ACCESS_TOKEN` environment variables; a repository-wide scan finds no broker hostnames |
| Model isolation | `test_forward_isolation.py` | Risk and benchmark modules don't import shadow, strategies-models, xgboost or torch; removing the shadow stage leaves benchmark records byte-identical; a model hash mismatch refuses before unpickling; a version mismatch refuses |
| Sealed dataset | `test_forward_sealed.py` | The forward gateway refuses a sealed database, a sealed reference directory and sealed dates; the migration refuses a non-forward database; `APPROVED_EVALUATION_PROTOCOLS` is still `{}` |
| Session-250 audit | `test_forward_audit.py` | Outputs only integrity fields (coverage, incidents, chain, accounting, costs reconciliation, risk-control activations, logging); contains no return, equity ratio, P&L or IC (key scan); cannot import the metric functions |
| Session-500 guard | `test_forward_final.py` | Refuses with fewer than 500 valid sessions, an unverified chain, no `evaluation_closed` record or no approval reference; on a synthetic 500-session chain computes the frozen metrics exactly once (a second call refuses) |
| Start guard | `test_forward_guards.py` | Genesis refused if any mandatory control is unapproved, the manifest hashes differ, the model hash differs, there is no approved start date, or the host check fails |

Real-data tests (marked `realdata`, read-only, accepted `aura_real` only):
- band-file parsing of stored official files;
- forward-gateway restriction behaviour on a known 2023–2026 event.

**No model scoring on real data, and no simulation over real data.**

---

## 11. Ordered implementation tasks

Each task lists its files, dependencies, acceptance criteria, unit tests, integration tests and failure conditions.

**[Revision 16, implementation scope (DC7)]:**
- **G1 and G2** cover **T1–T11** (repository code and tests) plus **T13's documents** for that code.
- **T12** (host readiness, systemd units, runbook, rehearsal) belongs to **G3 and G4**. It needs the persistent host and D15–D17.
- **T0** is **operational** (model preservation). It is not repository implementation.

### T0. Preserve the frozen artefacts (before any code; operational)

| Item | Detail |
|---|---|
| Files | None in Git. Copy `models/phase3/phase3_v1_stage1/foldC/linear_seed0.pkl`, the freeze manifest inputs and an environment lock (`pip freeze`) to approved off-host storage |
| Dependencies | D15 (backup location) |
| Acceptance | The restored copy's SHA-256 equals `73c488c8…178a`, and synthetic-input predictions match digest `2a407bcc…01e0` (bitwise, or max \|diff\| ≤ 1e-12 on other hardware). **Revision 2:** local restore and the 3.13/3.12 checks PASS. **Revision 4:** you report the archive, the 8 file checksums and the checkpoint SHA-256 verified on Windows; full load and prediction verification is still pending; the persistent backup destination is D15. **[Revision 16 (DC8): TB2 PASSED by your report of 2026-12-07, on your local copy: "RESULT: ALL CHECKS PASSED", exit code 0, Python 3.13.17 64-bit, synthetic prediction digest `2a407bccb479b4d1613ac8489c8cb81547b2cc20d2aca271955b54d2ec2001e0`, original archive SHA-256 `bbdc40fa24749037b6f2b895b71b98324421a978e75937870153fc35ffac7340`. This is a user-reported local verification. **Host verification (I4, G3) is not done.** The second persistent copy (TB3) is open. The persistent backup destination is D15 (blocked).]** |
| Unit tests | — |
| Integration tests | A restore-and-hash check |
| Failure | The container is reclaimed first, so the checkpoint is lost and Option R's shadow track cannot proceed as pre-registered |

### T1. Configuration and freeze manifest

| Item | Detail |
|---|---|
| Files | `experiments/phase8a.toml` (new), `experiments/phase8a_risk.toml` (new, all disabled), `src/aura/forward/config.py` |
| Dependencies | D1–D6, D11 |
| Acceptance | The manifest lists the hashes of the configurations, cost files, model, feature code and package versions. 10% and 60% equal `phase2.toml`. Risk thresholds are absent |
| Unit tests | Validation rejects leverage, a missing field, or a risk control enabled without approval |
| Integration tests | Manifest reproducibility (same inputs give the same hash) |
| Failure | Any drift from `phase2.toml` limits or the cost-file hashes |

### T2. Ledger and store

| Item | Detail |
|---|---|
| Files | `forward/ledger.py`, `forward/store.py`, migration `0007_forward.sql` |
| Dependencies | T1 |
| Acceptance | Write-once; chain verification; corrections; database mirror with the append-only trigger; backup and restore verification |
| Unit tests | `test_forward_ledger.py`, `test_forward_store.py` |
| Integration tests | Crash-injection resume; mirror consistency |
| Failure | Any overwrite is possible; a verification gap |

### T3. Forward state and session executor

| Item | Detail |
|---|---|
| Files | `forward/state.py`, `forward/session.py`, `forward/execution.py` (`SimulatedFill`, `ForwardMarketView`) |
| Dependencies | T1, T2 |
| Acceptance | Equivalence with `Engine.run` (section 3.7); accounting check including CA entries; `engine.py` unchanged (diff check) |
| Unit tests | `test_forward_session.py`, `test_forward_accounting.py`, `test_forward_costs.py` |
| Integration tests | A 60-session synthetic run with state persisted and reloaded every session gives the same result as uninterrupted |
| Failure | Equivalence mismatch; any engine edit |

### T4. Forward gateway and snapshot

| Item | Detail |
|---|---|
| Files | `forward/data.py`, `forward/snapshot.py`, one entry in `tests/test_backtest_gate_architecture.py` |
| Dependencies | T3; D17 (forward database) |
| Acceptance | Per-security restriction; whole-universe membership check; per-security price coverage with the ≥ 3 missing → VOID rule (D25); `guard_price_access` first; snapshot ID stable |
| Unit tests | `test_forward_gateway.py`, `test_forward_sealed.py` |
| Integration tests | On `aura_test` synthetic data with an injected unresolved event |
| Failure | The historical gateway's behaviour changes (existing tests fail) |

### T5. Price-band ingestion and feasibility

**[Revision 15: the rows marked [SUPERSEDED] are replaced by the rows after them; they referred to the superseded section 4 rules. Controlling decisions: D29-T (26.2), D29-R (26.3), D6 (26.1).]**

| Item | Detail |
|---|---|
| Files | `forward/bands.py`, the feasibility part of `forward/execution.py`, tables in `0007` |
| Dependencies | T2, T4 |
| [SUPERSEDED] Acceptance | Section 4 rules; provenance stored; stale and missing handling; approximation label on every decision |
| [SUPERSEDED] Unit tests | `test_forward_bands.py` |
| [SUPERSEDED] Integration tests | Parse real stored official files (realdata) |
| [SUPERSEDED] Failure | Any computed limit for a "No Band" security; any fill when evidence is missing |
| Scope (Revision 15) | Band evidence (D29-T), opening-fill limits (D29-R) and the liquidity cap (D6): the whole forward feasibility layer F1–F3 |
| Decisions | D29-T ACCEPTED (26.2); D29-R CONDITIONALLY APPROVED for paper-trading simulation design only (26.3); D6 DESIGN APPROVED (26.1). p and d are D18 parameters: unapproved and inactive |
| Acceptance | **D29-T:** `eq_band_changes_<S>` and the `sec_list` published after T's close, and `NSE_CM_security_<T>.csv.gz`, fetched after T's close, validated, hashed and anchored in T's record before 08:45 IST on S; missing or invalid → no opening fill on either side (`BAND_EVIDENCE_UNAVAILABLE`); a replacement after the cut-off → `BAND_FILE_REPLACED` incident, no retroactive change. **D29-R:** limits [L, U] = `PricRg`, tick = `BidIntrvl` ÷ 100, for every member including "No Band" securities; buy unfilled if open ≥ U − τ, sell unfilled if open ≤ L + τ, open outside [L − τ, U + τ] → incident; recomputation, regime and candidate bases are cross-checks only; fail closed per 26.3 item 6; `bh` audit only. **D6:** F1–F3 then the unchanged engine (24.5). Provenance stored; every fill labelled with D29-R's opening-price modelling assumption (26.3, V8). The `bh`-era approximation label is no longer required |
| Unit tests | `test_forward_bands.py` (the D29-T and D29-R cases of section 10); `test_forward_liquidity.py` (T-D6-ORDER, section 10) |
| Integration tests | Parse real stored official band-change, `sec_list` and security files (realdata) |
| Failure | Any limit for a member not taken from `PricRg`; any fill when evidence is missing, invalid, late or unanchored; any use of S's high, low, close, volume or `bh` in a fill decision; any T-D6-ORDER case failing; any edit to `engine.py` |
| Prerequisite (TB1) | The permanent T-D6-ORDER suite (all 13 cases a–m and the property test) passes in the repository's CI. Scratchpad evidence (25.1: 13 cases, 3,000 random comparisons) is design-validation evidence only and does not count as repository test verification |

### T6. Corporate-action eligibility

| Item | Detail |
|---|---|
| Files | `forward/eligibility.py` |
| Dependencies | T4 |
| Acceptance | Section 5 rules; audit rows; benchmark named "eligible-universe" |
| Unit tests | `test_forward_eligibility.py` |
| Integration tests | A synthetic month with a split (resolved), a demerger (unresolved, held) and a late discovery |
| Failure | An invented ratio or ex-date; the gateway weakened |

### T7. Risk overlay

| Item | Detail |
|---|---|
| Files | `forward/risk.py`, `forward/guards.py` (start guard) |
| Dependencies | T3, T6; D8–D10 for activation (implementation can proceed with everything disabled) |
| Acceptance | Section 6; disabled by default; restrict-only property; independence |
| Unit tests | `test_forward_risk.py`, `test_forward_guards.py` |
| Integration tests | The kill switch during a synthetic run |
| Failure | Any path where the overlay enlarges an order, or a control acts while disabled |

### T8. Shadow recorder

| Item | Detail |
|---|---|
| Files | `forward/shadow.py` |
| Dependencies | T0, T4 |
| Acceptance | Hash before unpickle; version checks; missing reasons; isolation (byte-identical benchmark) |
| Unit tests | `test_forward_isolation.py` (synthetic model) |
| Integration tests | — (no real scoring before approval) |
| Failure | Any import from the benchmark or risk path; any fit call |

### T9. Runner, anchor, VOID and recovery

| Item | Detail |
|---|---|
| Files | `forward/runner.py`, `forward/anchor.py`, CLI sub-parser in `cli.py` |
| Dependencies | T2–T8; D13 for the real branch (tests use a local bare repository) |
| Acceptance | Stages are idempotent; locks; deadline gives VOID; the anchor holds hashes only |
| Unit tests | `test_forward_runner.py`, `test_forward_anchor.py` |
| Integration tests | A full synthetic 30-session lifecycle with crashes, a duplicate run, a late anchor and the kill switch |
| Failure | Two records for one stage; an anchor containing data |

### T10. No-broker enforcement and security checks

| Item | Detail |
|---|---|
| Files | `tests/test_forward_no_broker.py` |
| Dependencies | T3–T9 |
| Acceptance | All scans pass; `SimulatedFill` is invariant |
| Unit tests | As listed |
| Integration tests | A repository-wide scan |
| Failure | Any broker import, credential read or non-allowlisted network write |

### T11. Session-250 audit and session-500 evaluator

| Item | Detail |
|---|---|
| Files | `forward/audit.py`, `forward/final.py`, additions to `PHASE8_EVALUATION_METRICS.md` (tracking error, ranking stability, missing predictions) |
| Dependencies | T2, T9 |
| Acceptance | The audit outputs no performance; the final evaluator is guarded and single-use |
| Unit tests | `test_forward_audit.py`, `test_forward_final.py` |
| Integration tests | A synthetic 500-session chain |
| Failure | Any performance number before session 500 |

### T12. Operational readiness (host, needs D15–D17)

| Item | Detail |
|---|---|
| Files | Systemd units and runbook in `deploy/` (templates, no secrets) |
| Dependencies | A persistent host provisioned by you |
| Acceptance | A dry-run **rehearsal** on the host. It is labelled REHEARSAL, uses a separate chain, is not anchored to the evaluation branch, and **computes no metrics** |
| Unit tests | — |
| Integration tests | The restore drill; a failover drill (crash, clock skew, missing NSE file) |
| Failure | Any check fails; anything is run on the evaluation chain |

### T13. Deliverables and audit

| Item | Detail |
|---|---|
| Files | `docs/PHASE8A_IMPLEMENTATION_REPORT.md`, `PHASE8A_RISK_CONTROL_SPEC.md`, `PHASE8A_OPERATIONAL_READINESS.md`, `PHASE8A_TEST_REPORT.md` |
| Dependencies | ~~T1–T12~~ **[Revision 16 (DC7)]** T1–T11 for T13's documents on the code (G2). T12 for its operational-readiness content, which is completed in G3/G4 |
| Acceptance | The full suite, lint at baseline, CI green on 3.12, a clean-clone test, and honest PASS / FAIL / NOT VERIFIED labels **[Revision 16 (DC9): aligned with G2. CI green on **3.12 and 3.13**. The 3.13 CI job needs a workflow change within the G1 file scope. The host interpreter pin stays D16 (pending). The proposed CI matrix and lint pin are in 29.5]** |
| Unit tests | — |
| Integration tests | — |
| Failure | Declaring readiness on CI alone |

---

## 12. Dependencies and blockers

| ID | Blocker | Blocks | Owner |
|---|---|---|---|
| **B1** | The frozen linear model exists only in this ephemeral container (gitignored). Bundle prepared and verified locally (Revision 2); not yet off-host | T0, then T8 and the whole shadow track | You: provide a destination and credential, or accept a file download (D15), **urgently** |
| **B2** | No persistent host | T12; the evaluation start | You |
| **B3** | Whole-share infeasibility at ₹1,00,000 (section 1.6; arithmetic in the register, D1) | The benchmark freeze (T1) | You: D1 (recommended ₹32,00,000) |
| **B4** | No sector classification in the repository. The source is verified for current coverage (50/50); no history exists | Sector-cap activation | You: D9 (source approval) and D18 (threshold) |
| **B5** | No forward database or look-back ingestion; `aura_real`'s accepted range ends 2026-12-03 | T4 on real data; rehearsal | You: D17 |
| **B6** | The `forward-ledger-anchors` branch needs permission; branch protection is a repository setting | Real anchoring | You: D13 |
| **B7** | NIFTY 50 TRI not available from a verified source | TRI reference only (the PR index is used) | Investigation, D12 |
| **B8** | Dynamic-band feasibility can only be approximated from post-session `bh` data | None (documented limitation) | — **[Superseded (TB8, Revision 14 documentation fix): the limits are now taken from NSE's security file (`PricRg`; D29-R, 26.3); `bh` is audit only. D29-R limitations: 26.4.]** |
| **B9** | CI runs Python 3.12 while the freeze environment is 3.13 | Reproducibility claim | D16 |

---

## 13. Decisions requiring your approval

**[Revision 16: D4, D5 (K = 5), D7, D8, D21, D24, D26 and D27 are APPROVED (section 29). The proposal column below is the original Revision 1 text and is superseded where the register differs. Current statuses: the register.]**

**Revision 2:** [PHASE8A_DECISION_REGISTER.md](PHASE8A_DECISION_REGISTER.md) is now the authoritative list. It sorts every decision into: can be approved now, needs your input, or blocked by infrastructure. It adds D19 (theoretical reference = the official NIFTY50 Equal Weight price index) and D20 (no silent redistribution). It replaces the D1 recommendation below.

| ID | Decision | Proposal / options |
|---|---|---|
| **D1** | **Capital and whole-share infeasibility** | (a) Keep ₹1,00,000 and report that the "60%" benchmark is in practice about 22% invested in about 21 cheap stocks (honest, but a poor benchmark); (b) raise simulated capital to ₹10,00,000 (about 53% invested, 2 stocks unbuyable); (c) keep ₹1,00,000 and let the equal-weight target apply only to stocks where one share fits (changes the strategy). ~~Recommendation: (b)~~ Revision 2 recommended ₹32,00,000. **Revision 3: ₹1,00,000 retained provisionally** (register, D1) |
| D2 | Start date | To be approved after readiness; not before T12 passes |
| D3 | Benchmark name | "Eligible-universe equal-weight 60% (NIFTY 50 constituents)" |
| D4 | Dividend treatment in the paper portfolio | Credit cash at the ex-date (simple, slightly early), or at the verified payment date (realistic, needs payment-date data). Recommendation: ex-date, documented |
| D5 | Unfilled and partial order carry-over | Carry to the next open for up to K = 5 sessions, then expire. Recommendation: K = 5 |
| D6 | Liquidity participation cap | **Revision 9:** 1% of the previous session's traded quantity (21.1) | **[Revision 15: p = 1% is a proposal and is NOT approved; it is a D18 parameter (28.2). D6's execution design is DESIGN APPROVED (26.1); implementation and permanent repository tests are pending. Current status: the register.]**
| D7 | ATR stop and 0.5% risk per trade | Acknowledge that they do not act on the equal-weight benchmark; no change to them |
| D8 | Mandatory controls before start | Stale-data protection and the kill switch: mandatory. Drawdown, weekly loss and sector cap: mandatory as specified (your section 4) |
| D9 | Sector source | NSE Indices NIFTY 50 constituent file, "Industry" column, stored daily from the start |
| D10 | Drawdown effect | Halt new buys with a manual reset (proposed), or reduce exposure |
| D11 | Session counting | 500 sessions = non-VOID decision sessions; VOID sessions extend the calendar; validity review if VOID > 5% or 3 in a row | **[Revision 15: these rates, the R1–R3 floors and the 13-VOID warning are D11 validity and integrity rules, not D18 (28.2).]**
| D12 | TRI source | Investigate the NSE Indices historical TRI data; no use until verified and approved |
| D13 | Anchor branch | Create orphan branch `forward-ledger-anchors`, with branch protection set by you |
| D14 | Independent timestamp | Optional RFC 3161 timestamp per anchor |
| D15 | Backup location | Object storage with versioning and object lock (provider of your choice) |
| D16 | Pinned Python | 3.13 (as frozen); CI adds a 3.13 job |
| D17 | Forward database | New `aura_forward`, look-back from 2026-06-01 from official sources |
| D18 | Thresholds | 25% / 4% / 15%: activation only on your explicit approval | **[Revision 15: the full D18 list is in 28.2.]**
| D29 | Opening-fill price limits | **[Added, Revision 15]** D29-T ACCEPTED (26.2); D29-R CONDITIONALLY APPROVED for paper-trading simulation design only, not for live trading or broker execution (26.3) |

---

---

## 14. Execution and accounting review: realism and look-ahead (Revision 4)

**Rule:** no order is treated as filled without execution evidence. Missing, invalid or stale evidence means no fill (sections 4.2 and 6.5, P7, CA-X).

| # | Assumption | Realism | Look-ahead? | Handling |
|---|---|---|---|---|
| E1 | Decisions at T's close use only data published for T (bhavcopy, index, Bc, band files, membership known by T) | Matches an end-of-day process | **None.** Inputs are dated ≤ T and are available by the evening of T | Inputs are hashed in the snapshot. Cut-off 06:30 IST; anchor by 08:45 **[TB8 note:** execution evidence for S includes `eq_band_changes_<S>`, which is dated S but published on T's evening and anchored before S's open (D29-T). That is not look-ahead.**]** |
| E2 | Fill at T+1's official open × (1 + 10 bp) for buys (× (1 − 10 bp) for sells) | The open is the pre-open auction price, a realistic reference for an order placed before the open. The 10 bp slippage is an **assumption** (not measured); sensitivity at 25 bp | None: the fill price is the actual T+1 open | Label "assumed slippage" |
| E3 | Band rule uses `bh<T+1>`, which lists band hits **at any time during T+1** | Approximation: the timing of the hit is unknown | **Yes, post-session information**, used only to *remove* fills | It can only reject. Bias: buys rejected on days a stock hit its upper band (often strong days) and sells on lower-band days, so it is **systematically adverse** to the paper portfolio (understates it), never favourable. The count of band-rejected orders is reported. Labelled "conservative approximation" **[Superseded (TB8, Revision 14 documentation fix): E3 is withdrawn. Opening fills use only pre-open evidence and the official open (D29-T 26.2, D29-R 26.3); `bh` is audit only.]** |
| E4 | Liquidity cap: **Revision 9:** 1% of the **previous** session's traded quantity (21.1) | Conservative approximation | **None** (the earlier T+1 rule used future information and is withdrawn) | Missing or zero volume → no fill. At ₹1,00,000 it does not bind |
| E5 | The open must be valid (> 0, within [low, high]) | — | None | Otherwise `NO_VALID_OPEN`. No substitute price ever |
| E6 | Carry-over (D5): an unfilled order retries for up to 5 opens at its **original** target value | A real investor would re-decide | None (the order was committed before each open) | Limits re-applied at each fill. Supersession rule D26. Reported |
| E7 | Same-day sale proceeds may fund buys (unchanged engine behaviour) | Indian equity settles T+1. Same-day use of sale proceeds depends on broker practice (**not verified**) | None | **Superseded by 17.5:** settlement-aware cash, no same-day reuse (D28 pending) |
| E8 | Costs: dated statutory and broker schedules (`zerodha_retail`, delivery); DP charge once per scrip per sell day; GST; stamp duty | Verified schedules (Phase 2.1) | None | A statutory change needs a new dated row under review |
| E9 | Dividends credited as cash at the ex-date (D4) | Real cash arrives later (payment date). TDS ignored (pre-tax) | None, but cash becomes usable earlier than in reality | **D4 is now PROPOSED with two options:** (a) cash at the ex-date (simple; usable-cash timing optimistic; labelled); (b) a receivable at the ex-date (in equity, not spendable) that becomes cash at a **verified** payment date. (b) needs a payment-date source; Bc files do not give one. **Revision 5: (b) is specified in 17.1, with pending-indefinitely handling** |
| E10 | Verified split, bonus or consolidation applied before the open of the ex-date | Correct when the ratio is verified by T−1's evening | None | Otherwise CA-X. Fractional entitlements floored, residue unrecognised (D27) |
| E11 | Unresolved corporate action held through E: valued at the raw close, entitlement zero | Conservative (understates) | None | CA-X; later resolution recognised forward only |
| E12 | Suspended security valued at its last valid close (D22) | Can **overstate** if it resumes lower | None | `STALE_VALUATION` flag, "stale-valued exposure" reported, validity review at 20 sessions. **D22 pending** |
| E13 | Membership changes are used from their official effective date, as known at T | Matches announcements | None forward. **Rehearsal on warm-up data uses events known later**, which is look-ahead, but rehearsal produces no performance figures (D17) | D24 (membership update procedure) |
| E14 | Theoretical reference = 0.60 × the NIFTY50 Equal Weight index's close-to-close return | Not tradable; timing differs from open fills | None | Labelled reference only; price return; NSE's own rebalancing |
| E15 | Shadow features at T's close; labels T+1 open → T+11 open; IC only at the end | — | None (labels unused until the end) | Section 7.3 |
| E16 | ~~Fixed-band limits use NSE's `PREV_CL_PR`~~ **[SUPERSEDED (Revision 16, DC13).]** Opening-fill limits for every member come from the exchange's own `PricRg`, with tick = `BidIntrvl` ÷ 100, in `NSE_CM_security_<T>`. The file is selected under D29-T: `eq_band_changes_<S>` and the `sec_list` published after T's close, fetched and anchored before 08:45 IST on S. The one-tick test applies, and the rule fails closed. `PREV_CL_PR` survives only as a base-price input to the recomputation cross-check (D29-R, 26.3; 23.2.4). It never sets a limit. `bh` is audit only | Official (D29-R conditions apply: field definitions not confirmed by an NSE specification; V8) | None: the files are published on T's evening and anchored before S's open | 26.2, 26.3 |

**Conclusion.**
- No assumption gives the paper portfolio a favourable look-ahead.
- Two use post-session information (E3, E4), and both can only reject fills. They are labelled as adverse-biased approximations.
- Three are possibly optimistic and are pending your decision: E7 same-day proceeds (D28), E9 dividend cash timing (D4), E12 suspension valuation (D22).
- **Revision 5:** E7 and E9 are resolved conservatively in 17.5 and 17.1. E12 is limited by risk equity (17.9, 17.11).

---

## 15. Infrastructure readiness checklist (Revision 4)

Status key: **Decided** means you have approved it; **Proposed** means awaiting your decision; **Not provisioned** means it does not exist yet.

| # | Requirement | Decision | Provisioning | Verification before start |
|---|---|---|---|---|
| I1 | Persistent host (Linux, always on, 2 vCPU, 4–8 GB, 60 GB SSD, disk encryption, SSH keys only) | Required (design) | **Not provisioned** | Host checklist; uptime monitoring |
| I2 | Time synchronisation (chrony, ≥ 3 NTP sources, offset ≤ 1 s) | Proposed (the 1 s parameter) | Not provisioned | Offset logged in every record; refusal tested |
| I3 | Python 3.13.18 with a locked environment (numpy 2.5.3, scikit-learn 1.9.1, pandas 3.0.5, scipy 1.18.1) | D16 proposed | Not provisioned | Environment hashed into the freeze manifest |
| I4 | Frozen model on the host | T0 | **Your copies: checksums verified. Full load and prediction verification pending.** Host copy not provisioned. **[Revision 16: TB2 PASSED by your report (local copy; 11, T0). The host copy is still not provisioned or verified]** | `verify_bundle.py` gives ALL CHECKS PASSED **on the host** |
| I5 | PostgreSQL 16 and `aura_forward` (marker, migrations, append-only role) | D17 **decided** | Not provisioned | Marker check; UPDATE and DELETE refused |
| I6 | Warm-up data 2026-06-01 → (re-ingested, cross-checked against `aura_real`) | D17 decided | Not done | Row-hash cross-check report |
| I7 | Network allowlist: nsearchives.nseindia.com, www.nseindia.com, www.niftyindices.com, github.com, NTP, the timestamp authority, the backup endpoint, alerts | Required | Not provisioned | Connectivity check per host |
| I8 | Anchor repository (private) with branch `forward-ledger-anchors`, deploy key, protections (no force push or deletion, linear history, optional signed commits) | D13 **decided** | **Not created (your action)** | Push test; activity-endpoint timestamp readable (**unverified**); duplicate-rejection test |
| I9 | Independent timestamps (RFC 3161 authority) | D14 proposed | Not provisioned | Token verification test |
| I10 | Backup storage: versioned, object-locked, encrypted (records, database dumps, raw files, model) | **D15 blocked** (destination) | Not provisioned | Restore drill: verify the chain from backup |
| I11 | Monitoring and alerting (dead-man's switch per stage; alerts for VOID, incidents, kill switch, clock, disk, backup) | Required | Not provisioned | Alert test for each condition |
| I12 | Crash recovery and duplicate-run prevention (idempotent stages, advisory lock, lock file, write-once records) | Design complete | Implemented at T9 | Crash-injection and duplicate-run drills on the host |
| I13 | Secrets (deploy key, backup and alert credentials) in `/etc/aura` (0400) or a secrets manager; none in Git | Required | Not provisioned | Repository scan; runner refuses if `.env` is in the repository |
| I14 | Approval-record procedure (how your approvals become chain records) | **D23 proposed** **[Revision 16: a draft is in `docs/phase8/I14_APPROVAL_RECORD_PROCEDURE.md`. Its D23-dependent elements are marked PENDING]** | — | Start guard rejects a missing or unmatched approval |
| I15 | Membership-update procedure (who ingests NIFTY changes, by when) | **D24 proposed** **[Revision 16: D24 APPROVED. A draft is in `docs/phase8/I15_MEMBERSHIP_UPDATE_PROCEDURE.md`; operator details are marked for your review]** | — | C4 VOIDs when membership is not verified through T+1 |
| I16 | Runbook (daily operation, incidents, restore, kill switch, reset) | Required | T12 | Reviewed by you |

**Readiness gates (in order; each needs the previous):**
1. **G0:** design approved (this review).
2. **G1:** implementation authorised.
3. **G2:** T1–T11 implemented, full test suite and CI (3.12 and 3.13) green, lint at baseline, clean clone. **CI alone is not readiness.** **[Revision 16: plus T13's documents for that code. T12 belongs to G3/G4, and T0 is operational (11, DC7).]**
4. **G3:** I1–I13 provisioned and verified on the host.
5. **G4:** rehearsal on the host for [P] 20 consecutive scheduled sessions with zero unexplained incidents, plus restore, crash and duplicate drills. No metrics computed. **[Revision 15: the 20-session length is a G4 entry criterion, not a D18 parameter. The value is proposed and not approved.]**
6. **G5:** D8 mandatory controls and their thresholds (D18) approved and activated by approval records.
7. **G6:** start date (D2) approved, after which the official genesis is written.

---

## 16. Contradictions and ambiguities fixed in Revision 4

| # | Was | Now |
|---|---|---|
| X1 | Session cycle: `EqualWeight` ran on the "eligible set", which redistributes weight | The strategy sees all tradable members; eligibility then removes orders; the weight stays as cash (D20) |
| X2 | Stale data: "any index member missing means decision VOID", while the gateway required whole-universe price coverage. One suspension would VOID every session | Per-security `NO_PRICE`; ≥ 3 missing means VOID (D25) |
| X3 | The overlay "never drops sells", but the kill switch cancels all orders | P3: C1–C4 never touch sells; only C5 cancels them, with corporate-action exits under D21 |
| X4 | Stale-data protection labelled "mandatory" | Mandatory status is D8, pending |
| X5 | Corporate-action exit at E−2 (design 5.4) versus CA-X (first opportunity) | CA-X governs |
| X6 | "Eligible-universe equal-weight benchmark" naming (5.5, D3) | Paper-portfolio name per D20 / D3 |
| X7 | Anchor branch in the code repository (8.4) | Separate private repository (D13) |
| X8 | S1 referred to section 6.4 for freshness checks | Section 6.5 (C4) |
| X9 | "session_no (eligible-session counter)" | Valid-session counter (D11) |
| X10 | Carried orders could collide with new decisions (duplicate rejection) | Supersession rule (D26) |
| X11 | A verified bonus or split could create fractional shares | Floor, with the residue unrecognised (D27) |
| X12 | D4 marked "can be approved now", but the payment-date timing was unresolved | D4 is PROPOSED with options (E9) |
| X13 | "Sector cap" terminology | "Classification-group exposure limit (NSE Indices Sector level, provisional)" |
| X14 | Weekly loss: first-week reference and carried buys undefined | W = capital in the genesis week; carried buys cancelled at the trigger |
| X15 | "Benchmark" used for both the paper portfolio and the reference | Terminology: **theoretical reference** (concept 1), **paper portfolio** (concept 2), **shadow predictions** (concept 3) |


---

## 17. Clarification pass (Revision 5)

Where this section conflicts with sections 3, 6 or 14, **this section governs**. Every item is a proposal; none is in effect.

### 17.1 D4: Dividends as an ex-date receivable, recognised as cash on the payment date

| Step | Rule |
|---|---|
| Entitlement | Holders at the close of the session before the ex-date E, including buys filled on E−1. Under T+1 settlement the ex-date equals the record date, and a buy on E−1 settles on E |
| Amount | Shares × the **verified** dividend per share (Bc file, plus the company announcement). Gross amount; TDS is not modelled (labelled pre-tax). An unverified amount is not booked (CA-X) |
| At E | A `dividend_receivable` record, status `PENDING_PAYMENT`. **Not cash and not buying power** |
| Cash recognition | Only on **evidence of the payment date P**: the company's filing on NSE stating the payment or dispatch date, stored with its URL, retrieval time and SHA-256. Cash is credited at the **close of P**, so it becomes buying power for the decision at P and fills at P+1 |
| No evidence | The receivable stays `PENDING_PAYMENT` **indefinitely**. It never converts to cash automatically, and no assumed date is used. At E + 30 calendar days without evidence: incident `DIVIDEND_PAYMENT_UNVERIFIED`. Thirty days is the statutory payment deadline under Companies Act 2013 s.127, which I have not re-verified in this pass; it is used **only** as an alert, never as a cash date |
| Cancellation or revision | A reversal or adjustment record, effective forward. Earlier records are never edited |
| Equity | Reported equity **includes** pending receivables (a legal entitlement), shown as its own line. Risk equity (17.11) **excludes** them |
| End of evaluation | Pending receivables are reported separately: "unpaid at end". The final results are shown with and without them |

**Consequence:** the ex-date price drop appears as a loss in risk equity until the cash is evidenced. This is conservative. At ₹1,00,000, dividends are small.

**Evidence gap:** the Bc file has no payment date, so the operator must fetch the company's filing. This is a manual step: procedure D24-style, with evidence hashed.

### 17.2 D23: Immutable approval records

**Record (`approval`, canonical JSON, hash-chained in a separate `APPROVALS` chain):**

| Field | Content |
|---|---|
| `approval_id` | `APR-NNNN`, sequential |
| `decision_id` | For example `D10.theta` or `D19` (one parameter or decision per record) |
| `approved_value` | Canonical JSON of the exact value, for example `{"theta":0.15}` or `{"option":"b"}` |
| `status` | `APPROVED`, `APPROVED_PROVISIONAL`, `REJECTED` or `WITHDRAWN` |
| `documents` | For each referenced document: path, **SHA-256 of the exact bytes**, and the Git commit if committed. *The documents are currently uncommitted, so their file hash identifies the version. Committing them before approval, which needs your permission, would add a commit reference* |
| `approver` | Your name or role as you give it |
| `approval_text` and `approval_text_sha256` | Your approval message verbatim |
| `source` | Channel and reference (for example the session URL), plus the message time |
| `approved_at` | Your stated time (IST) |
| `recorded_at` | Host time, plus the clock offset |
| `tsa_token` | RFC 3161 token over the record hash (D14) |
| `approver_signature` | **Recommended:** your own SSH or GPG signature over the record hash (`ssh-keygen -Y sign`). Without it, the record proves only that the operator transcribed an approval, not that you gave it |
| `supersedes`, `amendment_reason`, `effective_from` | Used for amendments |
| `prev_hash`, `record_hash` | Chain fields |

**Immutability:**
- The record is written once (`os.link`).
- It is mirrored into the database, with a trigger rejecting UPDATE and DELETE.
- Its hash goes to the anchor repository (`approvals/APR-NNNN.json`), plus the RFC 3161 token.

**Enforcement:** the start guard, threshold activation, kill-switch reset and `risk_reset` each look up a matching `APPROVED` record, checking its value and document hash. They refuse if none matches.

**Amendments** are a new record with `supersedes`. The old one stays. `effective_from` is always the **next** decision after recording, never earlier.

| Timing | Allowed? |
|---|---|
| Before the official genesis | Any amendment |
| After genesis: tightening a risk restriction | Allowed and disclosed |
| After genesis: loosening a restriction or changing a frozen item (model, capital, strategy, session rules, reference, costs) | Allowed only by labelling the evaluation **AMENDED**, with results split at the change date. A loosening of a mandatory control labels it **COMPROMISED** |
| Withdrawal of a mandatory control's approval | Kill switch |

### 17.3 D24: Prospective membership changes without survivorship bias

- **Point-in-time table.** `forward_membership(security_id, isin, symbol_at_time, start, end_exclusive, announcement_ref, announcement_date, known_at_record)`.
  - Keyed by **security and ISIN**, never by today's symbol. The raw-symbol query in 17.4 shows why: renames such as TMPV and ETERNAL look "missing" under a symbol key.
- **Universe at decision T** = members effective at **T+1**, the fill session, **as known by T's cut-off**.
  - Removed stocks stay in the history and are exited per the strategy's rules.
  - Added stocks become eligible from their effective date.
  - No stock is ever dropped from past records, and the current constituent list is never applied to past sessions.
- **Ingestion.**
  - Daily: the NSE Indices constituent file plus the index-change press releases.
  - A change is entered when announced (normally weeks ahead), with the announcement hash.
  - At each decision, the constituent file must agree with the table for T. A mismatch means VOID (C4) until reconciled.
- **Late discovery** (a change missed in time):
  - Decisions already made **stand unchanged**.
  - Incident `MEMBERSHIP_LATE`.
  - The correction is a new record applied from the next decision.
  - An impact note lists the affected sessions, and the results report them.
  - Never retroactive.
- **Demerger pre-listing constituents** (NSE keeps the spun-off company in the index before it lists): a member with no price. ~~It is handled as `NO_PRICE` (17.4)~~ **[Revision 16, DC3 / 9(f): section 18 governs. It is the D25 class PRE_LISTING (18.1, ~~D25 pending~~ **[Revision 17: D25 core APPROVED 2026-12-08]**), which doesn't count toward the VOID count, with its entitlement unvalued until listing.]** It receives entitlement via CA-X (pending) and D27 (approved).
- **Theoretical reference:** NSE's index applies its own changes; nothing to do.
- **Shadow model:** uses the same point-in-time membership.
- **Rehearsal:** replays use membership known later, which is look-ahead. Acceptable only because rehearsal has no metrics (E13).

**[Revision 16: D24 APPROVED (2026-12-08). The approved clarifications and conditions follow (DC3). They govern over any conflicting earlier wording in this document.]**
1. **Timing (9(a)):** the universe at decision T is the members effective at **T+1**, as known at T's cut-off. Design 7.1 is corrected to match.
2. **Proof of announcement (9(b)):** a change counts as known only from the system's own **anchored fetch time** of the press release or constituent file, the same principle as D29-T. HTTP `Last-Modified` is not proof. A change first fetched after T's cut-off is a **late discovery**: decision T stands, and the change applies from the next decision.
3. **Missing constituent file (9(c)):** if the constituent file for the decision is missing, invalid or unanchored, the session is **VOID** (C4). There is no fallback to an earlier file and no new parameter.
4. **ISIN changes (9(d)):** membership continues on the same `security_id` only when the ISIN change is verified (D25 class TRANSITION_RESOLVED). Otherwise the member is TRANSITION_UNRESOLVED. These class names are D25's, and ~~D25 is **PENDING**~~ **[Revision 17: D25 core APPROVED 2026-12-08 (section 30); identifier mapping and evidence precedence in 18.1 (D25-DC1)]**.
5. **Mergers and demergers (9(e)):** the index removal date, the parent's exit and the entrant's first date come from the NSE Indices change press release. The parent's exit follows the leaver rules below. Any corporate-action exit or entitlement follows CA-X (**PENDING**) and D27 (approved). The entrant is eligible from its effective date.
6. **Section reference (9(f)):** pre-listing constituents point to 18.1 (corrected above).
7. **Genesis seeding and verification (9(h)):**
   - At genesis, `forward_membership` is seeded from the Phase 1 point-in-time membership build, for the intervals covering the genesis decision and its T+1, plus any change already announced, recorded with its announcement hash.
   - The seed is verified against the NSE Indices constituent file fetched and anchored on the genesis date, by `security_id` and ISIN.
   - A mismatch **refuses genesis** (start guard) until it is reconciled.
8. **Leaver exits (your rules 1–4, approved 2026-12-08), for a held security leaving the index:**
   1. **Timely announcement:** if the removal is known before the previous session's cut-off, sell at the **open of the last member session**. This is the existing `leaves_index` timing.
   2. **Late announcement before the effective date:** sell at the **first feasible open after discovery**.
   3. **Discovery after the effective date:** record `MEMBERSHIP_LATE` and sell at the **first feasible open after discovery**. Earlier decisions stand (late-discovery rule above, forward only).
   4. **Failed exit** because of a missing price, a band limit or liquidity: keep retrying under the applicable exit rules until execution is feasible. **The exit is exempt from the K = 5 expiry** (your D5/D24 clarification, 2026-12-08). It still never bypasses the evidence, integrity, VOID, kill-switch, membership or execution rules (29.2).

   "First feasible open after discovery" means the open following the first non-VOID decision at whose cut-off the change is known, filled only on valid evidence. The I15 procedure (draft) describes ingestion.

### 17.4 D25: Missing member prices, and why 3

**Evidence** (read-only, accepted `aura_real`, 972 sessions 2023-01-02 → 2026-12-03, no returns computed). Joining members to EQ rows by raw symbol gives:

| Members without a price | Sessions |
|---|---|
| 0 | 205 |
| 1 | 696 |
| 2 | 71 |
| ≥ 3 | 0 |

Every case is one of:
- a **rename artefact**: TMPV was the earlier TATAMOTORS symbol (697 sessions), and ETERNAL was earlier ZOMATO (7 sessions). These are resolved by keying on security id (D24);
- a **pre-listing demerger constituent**: JIOFIN (31 sessions, 2023), ITCHOTELS (26, 2025), TMCV (22, 2025) and KWIL (55, 2025–26).

With renames resolved, at most **one** member at a time lacked a price, on about 134 sessions (13.8%). I matched these events by symbol and date; I did not re-verify them individually in this pass. The sealed dataset was not used.

**Why 3:**
- "Any missing → VOID" would have voided about 13.8% of sessions, and every demerger would compromise the evaluation.
- A threshold of 2 would void a session whenever a pre-listing constituent coincides with one suspension, which is plausible.
- Three simultaneous gaps never occurred in 972 sessions. Three gaps at once points to a file or ingestion fault rather than security-specific events.
- **It is a judgment, not a statistical calibration.** It stays a D18 parameter.

| Missing members at T | Session validity | Portfolio valuation | Comparison with the reference | Stock eligibility |
|---|---|---|---|---|
| 0 | Valid (if other checks pass) | Normal | Normal | Normal |
| 1 or 2 | **Valid.** Incident only if a gap is unexplained (not a known suspension or pre-listing constituent) | A held missing stock is at its last valid close, `STALE_VALUATION` (17.9); included in reported equity, excluded from risk equity | The reference is unaffected (official index). That day is flagged with the count and stale-valued exposure | The missing stock gets `NO_PRICE`: no buys and no trims; its weight stays cash (D20); full exits (index exit, CA-X) are still committed, with no price needed for quantity, and fill only on valid T+1 evidence. Other members are unaffected. Shadow excludes it from that day's cross-section |
| ≥ 3 | **VOID** (data-unavailable if the official file lacks rows; operational if our ingestion is at fault) | Same valuation rules; the day stays in the return series, flagged | Both daily returns are kept so cumulative series stay continuous; the day is flagged VOID | No new orders for any stock. Orders anchored the previous day still fill on valid evidence. No shadow predictions |

**Persistent case:** three simultaneous long suspensions would void every session. That is a validity-review trigger (17.10), not something to work around.

### 17.5 D28: Settlement-aware cash (replaces E7 and the earlier D28 proposal)

**Facts:**
- NSE cash equities settle **T+1** for all scrips (SEBI's phased move, complete 27 January 2023).
- Delivery buys need full funds upfront. **(Revision 6 correction: this is broker practice, not regulation; see section 18.)**
- Same-day use of sale proceeds is **broker policy, not a regulatory right**. Practices vary, including partial credit and the need for early pay-in of shares. **NOT VERIFIED** for any broker.
- Sale proceeds become withdrawable only after pay-out.

**Ledger states** (per fill session S):

| State | Contents | In buying power? | Withdrawable? |
|---|---|---|---|
| `settled_cash` | Initial capital, settled proceeds, paid dividends, minus settled buys and costs | Yes, minus reservations | Yes, minus reservations |
| `unsettled_proceeds` | Net sale value of sells filled at S (after sell-side charges), settling at S+1 | **No** | No |
| `buy_obligation` | Buys filled at S, debited from settled cash at the fill (upfront) | — | — |
| `dividend_receivable` | 17.1 | No | No |
| `unsettled_holdings` | Shares bought at S, credited at S+1 pay-out | — | **Not sellable before the S+2 open**, which avoids buy-today-sell-tomorrow short-delivery risk |

**Buying power at a fill** = settled cash − cash reserved for earlier fills at the same open.
- Proceeds of a sell filled at S become settled at **S+1** and usable for buys **at the S+2 open** (decision at S+1).
- **Same-day reuse is not permitted.** It depends on broker policy that cannot be evidenced, and the restrict-only principle forbids assuming the favourable case.

**Buy sizing:**
- Shares = min(target, floor(buying power ÷ (open × (1 + slippage) × (1 + cost estimate)))).
- A shortfall is a partial fill `CASH_LIMITED`. The remainder follows the D5 carry-over.

**Consequences:**
- At a monthly rebalance, buys that need the same day's sale proceeds wait at least one session (two opens).
- With a 40% cash floor and ~22% realised exposure at ₹1,00,000, this should rarely bind. **The rehearsal measures how often.**
- `Engine.run` equivalence no longer holds for production configuration. The forward engine keeps a **test-only** "settlement off" mode to prove the shared fill and cost code is unchanged, and adds independent settlement tests.
- The historical engine and all Phase 2/3 results are untouched.

**Withdrawable cash** is reported only; the simulation never withdraws.

### 17.6 D8 and D18: Testing controls without approved thresholds

| Layer | What runs | Threshold values | Where | Can it affect the official chain? |
|---|---|---|---|---|
| **L1 implementation tests** | Unit, property and integration tests per design 6.8 (normal, breach, stale, missing, restart, kill switch, interactions, restrict-only) | Test fixtures in test code | CI on synthetic data | No |
| **L2 rehearsal drills** | 20-session host rehearsal on the REHEARSAL chain (a) in **shadow mode** at the *proposed* values (would-trigger logs, no effect) and (b) in **drill mode** at deliberately non-production values chosen to trigger (for example λ = 0.25%, θ = 0.5%, κ = 5%), with real effects on rehearsal orders | `risk_profile.kind = REHEARSAL_DRILL`, hash-recorded, `test_only=true` | Host, rehearsal chain only | No: the start guard refuses any profile not of kind PRODUCTION, and refuses REHEARSAL chain records |
| **L3 production activation** | The five controls with your approved values | `risk_profile.kind = PRODUCTION`; each value must match an `APPROVED` D23 record | Official chain, from genesis | Yes; this is the only layer that does |

**L2 drill plan** (each control exercised at least once):
- **C4:** a delayed or removed input file, a stale membership file, a clock-offset injection, and 3 forced `NO_PRICE` members.
- **C5:** a manual kill switch, a reset with and without an approval record, and the D21 carve-out allowed versus refused.
- **C2 and C3:** drill thresholds, the manual reset procedure (including refused resets), and a process kill while halted followed by a restart.
- **C1:** a drill κ and the `UNMAPPED` group.

If a market-driven condition does not occur in the 20 sessions, it is exercised on a separate **SCENARIO** chain with synthetic price files labelled `SYNTHETIC`, never mixed with rehearsal or official data. Drill incidents are labelled *planned*; the "zero unexplained incidents" gate excludes them.

**Passing drills does not approve any threshold.** Drill values are never proposals.

**[Revision 16, controlling layer mapping (DC6; your D8 approval of 2026-12-07 covers L1, L2 and L3):]**
- **L1** = implementation tests in CI on synthetic data. Thresholds are test fixtures.
- **L2** = rehearsal drills on the host's REHEARSAL chain. This **includes the SCENARIO chain** (synthetic files labelled `SYNTHETIC`), a sub-layer of L2 used when a market condition doesn't occur naturally. Values are drill or shadow values only.
- **L3** = the production activation mechanism: a PRODUCTION profile whose every value matches an APPROVED D23 record.

Wherever this document or the register says "L1/L2/SCENARIO", SCENARIO means the L2 sub-layer. Testing (L1, L2) never activates anything. **Activating any value under L3 still needs your separate D18 approval and G5.** None has been given, and no PRODUCTION profile exists.

### 17.7 D21: Integrity failures override the corporate-action carve-out (confirmation)

**Confirmed.** Corporate-action exits **cannot** bypass chain, clock, data or accounting integrity failures:
1. If the kill switch's trigger is chain, clock, data validity or accounting integrity, there is **no carve-out**: no orders at all.
2. A manual kill switch without a reason code is treated as an integrity trigger (fail closed).
3. Independently of the kill switch, a session that is VOID under C4, the chain check or the clock check commits **no** orders, CA exits included.
4. Every CA exit fill still needs valid T+1 evidence: open price, band evidence, file hashes.

**[Revision 16: D21 option (b) APPROVED with this integrity override (2026-12-08). The four approved documentation clarifications (DC2):]**
1. **Closed list of manual non-integrity reason codes.**
   - A manual kill switch qualifies for the CA-exit carve-out only if its reason code is on a closed list of permitted non-integrity codes.
   - Any code not on the list, and a missing code, is treated as an integrity trigger (fails closed).
   - **The entries of the list are PENDING your approval. None are proposed or approved in this revision.** Until you approve entries, the list is empty, so every manual kill switch is treated as integrity class and there is no carve-out.
2. **Trigger lists reconciled.**
   - Section 6.6's automatic triggers are the controlling list. The register's D8 C5 row is aligned to it.
   - Mapping: accounting failure → accounting integrity; state- or risk-state reconstruction mismatch → accounting integrity; chain-verification failure → chain integrity; anchor-repository history rewrite → chain integrity.
   - Clock and data failures are C4 conditions (the session is VOID, so item 3 above applies). Repeated VOIDs lead to a D11 review (R1, pending). Neither is an automatic kill-switch trigger, and making one so would be a new decision.
3. **One wording for the integrity categories:** "chain, clock, data-validity or accounting integrity" (this section) is used throughout. The register's earlier "chain, integrity, clock or data failure" is aligned to it.
4. **Already-committed CA exits:** when an integrity-class kill switch fires (automatic, or manual with an unlisted or missing code), every committed or carried CA exit is **cancelled** (`CANCELLED_KILL`), and none are committed while it is active.

Under a qualifying non-integrity manual kill switch, CA exits are committed and attempted only in **non-VOID** sessions, recorded `kill_switch_exempt=ca_exit`. **D21 does not approve CA-X** (still pending), and it does not cover index-leaver exits, which are cancelled under any kill switch (29.2).

### 17.8 D16: The Python environment

| Interpreter | Status |
|---|---|
| **3.13.18** | The pinned production interpreter for the Linux host. Model verified here bitwise |
| Windows availability of 3.13.18 | **NOT VERIFIED.** python.org was not reachable from this container. NuGet's official `python` package lists Windows builds up to **3.13.17**, not 3.13.18, which suggests 3.13.18 may have no official Windows installer (a source-only release) |
| **3.12.3** | Windows build exists (NuGet 3.12.3). **Tested here**: the bundle verifier passes, and predictions are bitwise equal to 3.13.18 |
| Wheels | win_amd64 wheels for cp312 and cp313 exist on PyPI for numpy 2.5.3, scikit-learn 1.9.1, scipy 1.18.1 and pandas 3.0.5 (checked 2026-12-07) |

**Recommendation for your Windows check:** Python 3.12.3, the tested alternative, with `requirements-model.txt`. Or 3.13.17, which is **untested**. A pass on either verifies portability only; the production pin remains 3.13.18 on the Linux host.

**Your Windows installation is not yet fully verified:** checksums PASS, but load and prediction verification is pending. **[Revision 16: superseded by your TB2 report of 2026-12-07: ALL CHECKS PASSED on Python 3.13.17 64-bit, exit code 0 (11, T0). D16 stays PENDING.]**

### 17.9 D22: Effect of stale-valued holdings

| Measure | Treatment |
|---|---|
| Reported equity | Includes the holding at its last valid close; line "stale-valued holdings" |
| Risk equity (C2, C3) | **Excludes** stale-valued holdings from the first missing session. This is more conservative and can only restrict |
| Drawdown | C3 uses risk equity, and its peak is also on risk equity, so stale values cannot inflate the peak. The reported drawdown on reported equity is shown alongside |
| Exposure | Realised exposure includes stale holdings at their last close; stale-valued exposure is shown separately. C1 counts them at the last close (more restrictive) |
| Session validity | A stale holding does not VOID a session. ~~If it is a current member, it counts toward the D25 missing-member count.~~ **Withdrawn in Revision 7: validity depends only on the D25 class (19.1).** At 20 sessions: incident plus validity review (register D22) |
| Resumption | The first valid close replaces the value; the jump appears in that day's return |

### 17.10 D11: VOID-rate examples

Definitions:
- operational VOID rate = VOID(operational) ÷ scheduled sessions so far;
- data-unavailable VOIDs are counted separately.

**Proposed small-sample floors (new):**
- Review needs a rate > 5% **and** at least 3 operational VOIDs.
- COMPROMISED needs a rate > 10% **and** at least 10 operational VOIDs.
- Three consecutive VOIDs of **any** type trigger a review.

| Scheduled | Operational VOIDs | Other | Outcome |
|---|---|---|---|
| 20 | 2 (10%) | — | Rate > 5% but only 2 VOIDs: no review (floor). Without the floor, a review |
| 60 | 3 (5.0%) | — | Not > 5%: no review |
| 60 | 4 (6.7%) | — | **Review** |
| 100 | 10 (10.0%) | — | Not > 10%: review only |
| 120 | 13 (10.8%) | — | **COMPROMISED** |
| 303 | 4 (1.3%) | Sessions 301–303 all VOID | **Review** (three consecutive) |
| 525 | 20 op + 6 data | 499 valid | **INCOMPLETE** (N = 499), not compromised (rate 3.8%) |

**Note.** Reaching 500 valid within 525 scheduled sessions allows at most **25 VOIDs of any type**. So the 10% rule (≥ 53 at 525) can bind only *early* in the run. In practice it is an early-stop rule; the cap makes the evaluation INCOMPLETE first.

### 17.11 Two equity measures (introduced by 17.1, 17.5 and 17.9)

| Measure | Definition | Used for |
|---|---|---|
| Reported equity | settled cash + unsettled proceeds + pending dividend receivables + holdings at close (stale at last valid close) | Results, return series, comparison with the reference |
| Risk equity | reported equity − pending dividend receivables − stale-valued holdings | C2 weekly loss, C3 drawdown and its peak |

Risk equity ≤ reported equity always, so the controls can only become more restrictive. Both are reported every session.

---

## 18. Final technical clarification (Revision 6)

This section governs where it conflicts with sections 3, 6, 14 or 17. Every item is a proposal; **nothing is in effect**. Every threshold is unapproved and inactive.

**Correction to 17.5.** Revision 5 stated "delivery buys need full funds upfront" as a fact. That is **broker practice, not the regulatory rule**. The regulatory requirement (SEBI's upfront-margin framework) is collection of margin (VaR + ELM) at the trade, with full pay-in at settlement. I state this from knowledge; I have not re-verified it against the circular in this pass. The simulator's full-value requirement is therefore a **conservative modelling assumption** (B3 below), not a regulatory claim.

### 18.1 D25: Classifying a member without a valid close

**Classification.** It is done mechanically from evidence published by T's cut-off, hashed and stored. The operator cannot reclassify after the cut-off to rescue a session.

**[Revision 17: D25 core APPROVED (2026-12-08; section 30). Clarifications D25-DC1, D25-DC2 and D25-DC5 follow.]**

**Identifier mapping (D25-DC1).** Before classification, each current member (M_T, D24) is resolved by `security_id` to its known ISIN and symbol. The sources are the membership table (D24) and the symbol-change and ISIN-change circulars, or verified CA records, published by T's cut-off. Rows are matched by ISIN or `security_id`, never by today's symbol alone.
- A member with exactly one valid row under its known identifiers is **priced**. It has no D25 class and counts nowhere.
- Every other member receives **exactly one** class, by the first matching step below.

**Evidence precedence (D25-DC1).** **[Revision 18: this five-step order and the conflict rule below are approved by you (2026-12-08); recorded in the register only, not yet in a D23/I14 approval record. The step wording is unchanged from Revision 17.]** The first step that matches decides the class:
1. **TRANSITION_RESOLVED:** exactly one valid row exists under an identifier mapped from the member by evidence published by the cut-off, and that row is mapped to no other member.
2. **PRE_LISTING:** the NSE Indices inclusion notice names the member, and the exchange's files show it is not yet listed.
3. **SUSPENDED:** official suspension evidence published by the cut-off is in force at T (D25-DC2), and no exchange file for T shows the security trading.
4. **TRANSITION_UNRESOLVED:** no valid row under the known identifiers, and a rename or ISIN change is suspected but not evidenced. Also any ambiguous mapping: two candidate rows for one member, or one row mapped to two members.
5. **MISSING_DATA:** every other case. This includes an invalid row, and a suspension contradicted by the exchange's files.

**Conflicting evidence fails closed.** If the evidence supports two classes in a way these steps do not settle, the member takes the class that counts in n_gap: TRANSITION_UNRESOLVED for a mapping conflict, MISSING_DATA otherwise. An incident is raised. **[Revision 18: approved by you (2026-12-08), in your words: "Conflicting evidence must fall into a class counted in `n_gap` and must create an incident."]** **[Revision 19: the split in this paragraph (mapping conflict → TRANSITION_UNRESOLVED; any other conflict → MISSING_DATA; both counted in n_gap; both raise an incident) is approved by you (2026-12-08); register record only, not yet in a D23/I14 approval record. A member with conflicting evidence is never resolved into an ordinary valid state: it is never priced, TRANSITION_RESOLVED, SUSPENDED or PRE_LISTING.]**

**Suspension evidence must be in force (D25-DC2).** SUSPENDED is excused only while valid official suspension evidence is in force at T. In either of these cases, while our price row is missing, the member is **MISSING_DATA** for that session:
- the exchange's files for T show the security has resumed trading;
- the suspension evidence has been withdrawn or has lapsed.

**Immutability (D25-DC5).** At T's cut-off, the following are written into the session's record and anchored with it:
- each member's class;
- its evidence references and hashes;
- the four counts (19.1).

After the cut-off they are **immutable**:
- No reclassification in either direction, whether to rescue a session or otherwise.
- Evidence published later never changes T's classes, counts or validity.
- A later finding is recorded as a new linked incident record, with an impact note, and affects only later decisions.
- Session evidence is append-only, like every chain record.

| Class | Definition | Required evidence | Counts toward the missing-data VOID count? |
|---|---|---|---|
| **TRANSITION_RESOLVED** | A symbol rename (same ISIN), or an ISIN change from a verified corporate action, where the security's row exists under its new identifier | NSE symbol-change or ISIN-change circular, or a verified CA record, mapped by `security_id` | **No.** It is not missing: the price is taken from the mapped row |
| **TRANSITION_UNRESOLVED** | No row under the known identifiers, and a rename or ISIN change is suspected but not evidenced | — | **Yes** (fail closed; our mapping fault, so an operational class) |
| **PRE_LISTING** | A demerged entity included in the index before its listing (for example JIOFIN in 2023, KWIL in 2025–26) | NSE Indices notice of inclusion, plus no listing yet | **No.** Not yet eligible to trade |
| **SUSPENDED** | Trading suspended by the exchange | NSE suspension circular, or the exchange's suspended-securities list, published by the cut-off | **No**, if evidenced. Without evidence it is MISSING_DATA. **[Revision 17, D25-DC2: only while the evidence is in force at T. If the exchange shows trading resumed, or the evidence is withdrawn or lapsed, and our row is missing, it is MISSING_DATA]** |
| **MISSING_DATA** | Expected to trade (listed, not suspended, mapped) but no valid row, or an invalid row (close ≤ 0 or outside [low, high]) | — | **Yes** |

**Rules:**
- **missing_count** = MISSING_DATA + TRANSITION_UNRESOLVED.
  - missing_count ≥ 3 → **VOID**.
  - 1–2 → session valid, plus an incident.
  - The value 3 is an unapproved D18 parameter. **[Revision 17: the form (n_gap ≥ X → VOID) is approved with D25. X = 3 stays an unapproved, inactive D18 parameter.]**
- **Safeguard against over-explaining:** if PRE_LISTING + SUSPENDED members ≥ 5 at once (~~proposed~~ **[Revision 17: the form n_excused + n_prelist ≥ Y → incident and validity review, never VOID, is approved with D25 (19.1). Y = 5 stays an unapproved, inactive D18 parameter]**), raise an incident and a validity review. This does not VOID the session. It exists so that many "explained" gaps cannot hide a data fault.
- **Evidence for 17.4:** under these classes, the 972 accepted sessions show missing_count = 0 throughout (renames → TRANSITION_RESOLVED; demerger entities → PRE_LISTING). This is inferred from the symbol and date matching in 17.4; the circulars were not re-fetched in this pass.

**Effect on each class:**

| Class | Session validity | Eligibility (D20: weight stays cash) | Valuation |
|---|---|---|---|
| TRANSITION_RESOLVED | Unaffected | Normal | Mapped row's close |
| PRE_LISTING | Unaffected | Not tradable: no orders. From listing, normal rules. **[Revision 17, D25-DC3: an outstanding exit obligation is deferred, not discarded (below)]** | Entitlement **unvalued (zero)** in both equity measures until listing (CA-X conservative rule) |
| SUSPENDED | Unaffected | No buys or trims. Exits recorded `NOT_TRADABLE` each session until a valid row reappears. **[Revision 17, D25-DC3: `NOT_TRADABLE` defers the exit; it never discards it (below)]** | Last valid close, stale (18.4) |
| MISSING_DATA / TRANSITION_UNRESOLVED | Counted (≥ 3 → VOID) | No buys or trims. Full exits may be committed (below) | Last valid close, stale (18.4) |

**Full exit when T's close is unavailable.** The quantity of a full exit is the ledger holding, so no price is needed to *commit* it. For index exits and CA-X exits:
- **Commit at T:** allowed for MISSING_DATA and TRANSITION_UNRESOLVED (the security is presumed trading). Not committed for SUSPENDED or PRE_LISTING, which are recorded `NOT_TRADABLE`.
- **[Revision 17, D25-DC3: `NOT_TRADABLE` and D24 leaver exits.]**
  - **`NOT_TRADABLE` defers an outstanding exit; it never discards it.** An index-leaver exit (D24 rules 1–4) that cannot be committed because the security is SUSPENDED or PRE_LISTING stays an open obligation. It is recorded `NOT_TRADABLE` in each session's record.
  - It is committed by the first decision at which the class no longer blocks a commit, for the next feasible open. Failed attempts are then retried under rule 4 until the exit is filled.
  - It stays exempt from the K = 5 expiry (D5/D24 clarification), so deferred sessions never end it.
  - After the effective date the security leaves M_T, so it no longer enters n_gap, n_excused or n_prelist. While held, it stays in n_stale, and its exit obligation stays open.
  - No fill is invented, and no constraint is bypassed. Every attempt still needs:
    - the fill evidence below (items 1–3), in series EQ only (item 4; D25-DC4);
    - the liquidity cap (D6);
    - a non-VOID session (C4, D11);
    - the kill-switch rules: index-leaver exits are cancelled under any kill switch and re-committed by the first decision after release (29.2).
  - CA exits are unchanged. Their own rules are CA-X (pending).
- **Fill at T+1 only on this evidence:**
  1. The security's row in the T+1 official bhavcopy, mapped by ISIN or `security_id`.
  2. A valid open (> 0, within that row's [low, high]).
  3. ~~Band evidence (section 4) using the row's official `PREV_CL_PR`.~~ **[SUPERSEDED (Revision 16, DC5).]** The opening-fill evidence is that of D29-T and D29-R:
     - `eq_band_changes_<S>` and the `sec_list` published after T's close, plus `NSE_CM_security_<T>`, fetched and anchored before 08:45 IST on S;
     - limits from `PricRg`, tick = `BidIntrvl` ÷ 100;
     - the one-tick test;
     - fail closed when any file is missing, invalid, late or unanchored;
     - `bh` audit only (26.2, 26.3).

     ~~D25 itself is still **PENDING**.~~ **[Revision 17: D25 core APPROVED 2026-12-08, including this EQ full-exit evidence process (section 30).]**
  4. Series: EQ; or **BE (trade-for-trade, compulsory delivery) for exits only — proposed, not yet approved**.

     **[Revision 17, D25-DC4.]**
     - **EQ exits** are within the approved D25 scope.
     - **BE-series exits are not approved.** They are excluded from D25 (D25-BE, B8) and need TB5 evidence and your separate approval.
     - Until then, an exit whose only T+1 row is in series BE is not filled. It stays open and is retried (D25-DC3).
     - The D29 limit source reads `PricRg` for series EQ or BE (26.2, 26.3). That is evidence handling only, not an approval of BE exits.
- **Never** a fill at the close, last traded price, VWAP, an earlier price or an estimate. Without that evidence the exit stays unfilled and is retried.

**D25 overrides none of the following (Revision 17, D25-DC6).** D25 cannot override or relax them, or create an exception to them:
- **D21 integrity restrictions.** Integrity triggers always override. D25 creates no kill-switch exception (17.7, 29.3).
- **D29 evidence.** The D29-T/D29-R price and band evidence, including the one-tick test and fail-closed handling (26.2, 26.3).
- **D5 and D26.** The carry-over rules, including K = 5 and its exemptions, and supersession (29.2).
- **D24.** Point-in-time membership and the leaver-exit rules 1–4 with their constraints (17.3, 29.2).

Where D25 appears to conflict with one of these, the other rule governs, and an incident is raised.

### 18.2 D28: Settlement, separated into regulation and broker policy

**Layer 1: market rules.** These are what the simulation models as facts.

| Rule | Status |
|---|---|
| NSE cash-equity rolling settlement **T+1** for all scrips (SEBI's phased move, complete 27 January 2023) | Known; not re-verified against the circular in this pass |
| Pay-in and pay-out on the settlement day; the settlement date follows the **NSE Clearing settlement calendar**, which can differ from the trading calendar | The calendar source must be ingested; **not yet verified as available** |
| Optional T+0 settlement (limited scrips) | Not used |

**Layer 2: broker policy.** Not universal. The simulation adopts the conservative choice for each.

| # | Policy question | Simulator assumption (conservative) | Status |
|---|---|---|---|
| B1 | Is same-day credit for sale proceeds available for new buys? | **No** | Broker-specific; **NOT VERIFIED** |
| B2 | When on S+1 is settled credit usable? | Usable only from the **S+2 open** | **NOT VERIFIED** |
| B3 | Full value or margin only for delivery buys? | **Full value** of the buy, plus estimated costs, at the fill | Broker-specific; **NOT VERIFIED** |
| B4 | When does settled credit become withdrawable? | Same as B2; reported only (the simulation never withdraws) | **NOT VERIFIED** |
| B5 | Timing of DP and other charges | Debited at the fill, as the engine does; amounts per the verified Phase 2.1 schedule | Timing **NOT VERIFIED** |
| B6 | Early pay-in or share-block requirement before a sell | Settled holdings are assumed sellable | **NOT VERIFIED** |
| B7 | Selling shares bought the previous session before their pay-out (BTST) | **Not allowed**: bought at S, sellable from the S+2 open | Broker-specific; prohibition is conservative |
| B8 | Exits in the BE series | Proposed (18.1) | **NOT VERIFIED** |

**Ledger quantities**, evaluated just before each fill batch at the open of session S:

| Symbol | Name | Definition |
|---|---|---|
| SC | Settled cash | Initial capital + settled net sale proceeds + paid dividends − settled buy obligations − settled charges |
| USP | Unsettled sale proceeds | Σ net proceeds (after sell-side charges) of sells whose settlement date has not passed |
| UBO | Unsettled buy obligations | Σ (value + charges) of buys whose settlement date has not passed |
| TDC | Trade-date cash | SC + USP − UBO. The accounting cash after all trades, as if settled |
| ABP | Available buying power | SC − UBO − Σ value already allocated to earlier buys in the same batch |
| WC | Withdrawable cash | SC − UBO (reported only). **Revision 7: SC − UBO − pending buy reservations (19.3)** |

**When proceeds can fund a purchase.** Proceeds from a sell filled at session S, whose settlement date per the NSE Clearing calendar is D (normally S+1):
- they move from USP to SC at the end of D;
- they can fund buys filled at the first open **after** D, that is at S+2 in the normal case, decided at D's close.

If the settlement calendar is not available as evidence, proceeds are not moved to SC until it is. They are never usable earlier than the S+2 open.

Under these assumptions ABP = WC. A broker granting same-day credit would make ABP > WC; that is **not** modelled.

**Buy sizing:**
- shares = min(target, floor(ABP / (open × (1 + slippage) × (1 + cost estimate)))).
- A shortfall is a partial fill `CASH_LIMITED`; the remainder carries over (D5).
- Sells and buys in the same batch do not interact: sells never fund same-batch buys.

### 18.3 D11: VOID rules, defined precisely

**Counting.**
- **Denominator:** scheduled sessions from genesis (inclusive) to the current session inclusive.
- **Window:** cumulative over the whole evaluation so far. There is no rolling window.
- Each scheduled session is exactly one of: VALID, VOID_OP (our fault: chain, anchor, accounting, ingestion, clock) or VOID_DATA (an official input not published or invalid by the cut-off).
- Label-only sessions after the end are not counted.
- Notation: N_sched = VALID + VOID_OP + VOID_DATA; r_op = VOID_OP / N_sched.

**Rules.** They are checked after every scheduled session and are independent; more than one can apply.

| Rule | Condition | Effect | Reversible? |
|---|---|---|---|
| R1 Review | r_op > 5% **and** VOID_OP ≥ 3, **or** 3 consecutive scheduled sessions VOID of any type | A review record (cause, fix); the run continues | Each trigger produces a record; no label |
| R2 Compromised | r_op > 10% **and** VOID_OP ≥ 10 | Evaluation labelled **COMPROMISED**; it continues operationally but its results carry the label | **Irreversible**: a later fall in the rate does not clear it |
| R3 Budget warning (new, proposed) | VOID_OP + VOID_DATA ≥ 13 (half of the 25 allowed) | Incident | — |
| R4 Incomplete | VALID < 500 when N_sched = 525 | Ends **INCOMPLETE** with its actual N; never extended | — |
| End | VALID reaches 500 (at N_sched = 500 + VOIDs ≤ 525) | **COMPLETE**, unless labelled COMPROMISED | — |

**The meaning of "26 VOIDs".**
- 525 − 500 = 25, so the evaluation can tolerate at most **25 VOIDs of any type**.
- At the 26th VOID, VALID can no longer reach 500. INCOMPLETE becomes **certain** at that moment.
- The run still continues to N_sched = 525 (no early stop, no extension), and the label is assigned then, with the actual N (≤ 499).
- Revision 5's example of 20 operational plus 6 data VOIDs = 26 is therefore INCOMPLETE at N = 499. It was not COMPROMISED: r_op = 3.8%.

**Examples:**

| N_sched | VOID_OP | VOID_DATA | VALID | r_op | Outcome |
|---|---|---|---|---|---|
| 60 | 3 | 1 | 56 | 5.0% | No R1 (not > 5%) |
| 60 | 4 | 0 | 56 | 6.7% | **R1 review** |
| 60 | 2 | 2 (sessions 41–43 VOID: data, data, operational) | 56 | 3.3% | **R1 review** (3 consecutive) |
| 120 | 12 | 0 | 108 | 10.0% | R1 review (not > 10%) |
| 120 | 13 | 0 | 107 | 10.8% | **R2 COMPROMISED** (+ R1, R3) |
| 120 | 5 | 9 | 106 | 4.2% | R3 budget warning (14 total) |
| 250 | 13 | 0 | 237 | 5.2% | R1 review; R3 warning |
| 250 | 26 | 0 | 224 | 10.4% | **COMPROMISED**; INCOMPLETE certain (26 VOIDs) |
| 250 | 8 | 18 | 224 | 3.2% | INCOMPLETE certain; not compromised |
| 525 | 25 | 0 | 500 | 4.8% | **COMPLETE** (ends exactly at 525) |
| 525 | 20 | 6 | 499 | 3.8% | **INCOMPLETE**, N = 499 |
| 510 | 10 | 0 | 500 | 2.0% | **COMPLETE** at N_sched = 510 |

**Relationship between the rules.**
- R2 can only fire while VOID_OP ≥ 10 and r_op > 10%. Combined with the 25-VOID budget, any R2 at N_sched ≥ 260 implies INCOMPLETE is already certain.
- So R2 mainly matters early.
- R1 and R3 are early warnings.
- R4 and End are the terminal outcomes, and COMPROMISED is an overriding label on either.

### 18.4 D22: Stale valuations, defined mathematically

**Notation, at the close of session t:**
- C^TD_t: trade-date cash (18.2).
- R_t: pending dividend receivables.
- F_t: holdings with a valid close P_{i,t}.
- S_t: stale holdings, with last valid close P^last_i.
- q_i: shares.
- Pre-listing entitlements are valued at zero in both measures.

**Definitions:**
- **Reported equity:** E^rep_t = C^TD_t + R_t + Σ_{i∈F} q_i·P_{i,t} + Σ_{i∈S} q_i·P^last_i
- **Risk equity:** E^risk_t = C^TD_t + Σ_{i∈F} q_i·P_{i,t}, so E^risk_t ≤ E^rep_t.
- **Stale value:** V^S_t = Σ_{i∈S} q_i·P^last_i

**Use in each calculation:**

| Calculation | Formula | Why it is conservative |
|---|---|---|
| Drawdown (C3) | DD^risk = 1 − E^risk/max(E^risk) **and** DD^rep = 1 − E^rep/max(E^rep). Trigger if **either** ≥ θ; recovery needs **both** < θ_recover | Dual trigger (below) |
| Weekly loss (C2) | L^risk on E^risk (W^risk = the previous week's last E^risk) **and** L^rep on E^rep. Trigger if **either** ≥ λ | As above |
| Gross exposure (reported) | (Σ_F qP + V^S) / E^rep; stale share V^S / E^rep shown separately | Nothing hidden |
| Classification-group and single-name concentration (C1) | P_g = Σ_{i∈g} q_i·P̃_i / E^risk, where P̃ is the current or last valid close | Stale holdings are **in** the numerator, and the smaller denominator is used, so the ratio can only be higher |
| Order sizing | Uses ABP (18.2), never equity | — |
| Session validity | Stale holdings do not VOID by themselves; only D25 classes count (19.1: n_gap ≥ 3 → VOID; n_excused + n_prelist ≥ 5 → review) | — |

**Could excluding stale holdings understate economic risk?**
- **For loss-based controls, no.** Risk equity values a stale long holding at zero, the worst possible outcome for a long-only position. The loss measures are therefore at least as large as under any real outcome.
- **There is one way a single measure could loosen a control.** Suppose a stale holding resumes trading mid-week. E^risk jumps from 0 to its value, and that jump could mask losses elsewhere in the same week.
  - The **dual trigger** (E^risk or E^rep, whichever breaches) closes this.
  - E^rep already contained the holding at its last close, so a resumption only shows its real change there.
- **Exposure-based risk could be understated** if stale holdings were dropped from exposure. They are not: they stay in the numerators of exposure and concentration.
- **Liquidity risk** (the holding cannot be sold) is not captured by any valuation. It is disclosed instead.

**Uncertainty disclosure** (every session with S_t non-empty; no price is invented):
- The number of stale holdings, each with its class, age in sessions and evidence reference.
- V^S_t in ₹, and as a percentage of E^rep.
- The **valuation interval [E^risk_t, E^rep_t]**, labelled "stale holdings valued from zero to their last valid close".
- A statement that the economic value is unknown; it could lie above E^rep if the security resumes higher, so E^rep is **not** an upper bound.
- The same interval in the final results, if any holding is stale at the end.

### 18.5 D8 / D18: Testing all five controls without activating thresholds (confirmation)

**Confirmed.** All five controls can be exercised without activating any unapproved production threshold:

**[Revision 16: the SCENARIO column is the L2 sub-layer (17.6 mapping). L3 is production activation and needs D18 approval.]**

| Control | L1 implementation tests (CI, synthetic) | L2 rehearsal (REHEARSAL chain; drill or shadow values) | SCENARIO chain (synthetic files) if not triggered naturally |
|---|---|---|---|
| C1 concentration | Fixture κ; per-buy blocking, UNMAPPED, stale in the numerator, sells untouched | Drill κ (for example 5%) | Yes |
| C2 weekly loss | Fixture λ; dual trigger, genesis week, carried-buy cancellation, resume | Drill λ; shadow log at the proposed 4% | Yes |
| C3 drawdown | Fixture θ; dual trigger, peak never reset, refused and accepted resets | Drill θ; reset procedure, restart while halted | Yes |
| C4 stale data | Every D25 class, the ≥ 3 rule, cut-off, clock offset, membership staleness. **[Revision 18: includes the approved D25-DC1 precedence: one case per step (TRANSITION_RESOLVED → PRE_LISTING → SUSPENDED → TRANSITION_UNRESOLVED → MISSING_DATA), cases where two steps match (first match wins), and conflicting evidence (a class counted in n_gap, plus an incident). Test design only; no test written]** **[Revision 19: with the approved split, two conflict cases: a mapping conflict → TRANSITION_UNRESOLVED, and any other conflict → MISSING_DATA. Each is counted in n_gap, raises an incident, and is never priced, TRANSITION_RESOLVED or excused. Test design only; no test written]** | Fault injection (delayed or removed file, clock offset, forced missing rows); parameters under a REHEARSAL profile | Yes |
| C5 kill switch | Manual and automatic triggers, flag and chain disagreement, D21 (a) and (b), the integrity override | Manual drill; reset with and without an approval record | Yes |

**Separation guarantees:**
1. Profiles have a kind: `TEST_FIXTURE`, `REHEARSAL_DRILL` or `PRODUCTION`.
2. The OFFICIAL chain and the start guard accept **only** PRODUCTION, and each value must match an `APPROVED` D23 record.
3. No PRODUCTION profile exists until you approve its values.
4. Therefore no official session can run before approval: the start guard requires all five controls active with approved values.
5. Proposed values (κ 25%, λ 4%, θ 15%, θ_recover, 06:30, 3 members, 1 s, ≥ 5 explained gaps, the R1–R3 floors) are **inactive** and **not approved**. Rehearsal results do not approve them. **[Revision 15: the R1–R3 floors are D11 validity and integrity rules, not D18 parameters; they remain pending under D11. The D18 list is in 28.2.]**

---

## 19. Pre-freeze clarification (Revision 7)

This section governs over sections 3, 6, 14, 17 and 18. Every item is a proposal; **nothing is in effect**. Every threshold is unapproved and inactive.

### 19.1 D25 and D22: one counting scheme

**The inconsistency.** Section 17.9 said a stale holding "counts toward the D25 missing-member count". Section 18.1 excluded evidenced suspensions from that count. A suspended holding is both stale and evidenced, so the two statements conflicted.

**Resolution.** *Stale* is a **valuation state of a holding**. It is never a validity class. Session validity depends **only** on the D25 class of each current index member. The 17.9 sentence is withdrawn.

**Four counts per decision session T.** M_T is the set of current members (point-in-time, D24); H_T is the set of holdings. Each member has exactly one D25 class (18.1). **[Revision 17, D25-DC1: this means each member without a valid row under its known identifiers. A member priced under its known identifiers has no class and counts nowhere. The mapping and the evidence precedence are in 18.1.]** **[Revision 18: the precedence order and conflict rule are approved by you (2026-12-08).]** **[Revision 19: so is the conflict split: mapping conflict → TRANSITION_UNRESOLVED, any other conflict → MISSING_DATA, both in n_gap, both with an incident.]**

| Count | Definition | Triggers |
|---|---|---|
| **n_gap** (genuine data gaps) | Members classed MISSING_DATA or TRANSITION_UNRESOLVED | **n_gap ≥ 3 → session VOID.** n_gap 1–2 → incident, session valid |
| **n_excused** (excused missing prices) | Members classed SUSPENDED with official evidence published by T's cut-off | Contributes to the review count below |
| **n_prelist** (not yet listed) | Members classed PRE_LISTING | Contributes to the review count below |
| **n_stale** (stale holdings) | Holdings in H_T, member or not, valued at their last valid close because no valid close exists for T | **No validity effect.** Valuation rules (19.2), disclosure, and the 20-session per-holding review (D22) |

**The review rule.** **n_excused + n_prelist ≥ 5 → incident plus validity review. The session is not VOID.**

**Rules for the counts:**
- **Classes are disjoint.** A member counts in at most one of n_gap, n_excused and n_prelist. TRANSITION_RESOLVED members have a price and count nowhere.
- **n_stale overlaps the others by design.**
  - A held member with a gap is in n_gap and n_stale.
  - A held suspended member is in n_excused and n_stale.
  - A held non-member without a price is in n_stale only, plus an incident.
- **Evidence expiry.** A suspension stays "excused" only while its evidence stands. If the security reappears in the exchange's files but our row is missing, it becomes MISSING_DATA that day. **[Revision 17, D25-DC2: SUSPENDED is excused only while valid official suspension evidence is in force at T. It is MISSING_DATA when the exchange's files show trading resumed, or when the evidence is withdrawn or lapsed.]**
- **All four counts are stored in every session's record and reported.**
- **[Revision 17, D25-DC5] Immutable after T's cut-off.** The classes, their evidence hashes and all four counts are anchored with the session record and never changed afterwards. Later evidence is recorded as a new linked incident record. Session evidence is append-only (18.1).
- Both thresholds (3 and 5) are D18 parameters: **unapproved**. **[Revision 17: D25 approves the trigger forms (≥ X → VOID; ≥ Y → incident and validity review). X = 3 and Y = 5 stay unapproved and inactive (28.2 items 11 and 12).]**

**Example:**
- Members: 1 suspended (evidenced, held), 1 pre-listing, 2 MISSING_DATA (one held).
- Counts: n_gap = 2 → valid, with an incident. n_excused + n_prelist = 2 → no review. n_stale = 2 (the suspended holding and the held gap).
- One more MISSING_DATA member gives n_gap = 3 → VOID.

### 19.2 D22: Risk equity, peaks and drawdown under stale status

Notation is as in 18.4. Let a_t = Σ_{i∈S_t} q_i·P^last_i be the stale value **excluded** from risk equity at t.

**Peaks are running maxima of recorded values, computed only forward:**
- Peak^risk_t = max(Peak^risk_{t−1}, E^risk_t), with Peak^risk_0 = initial capital.
- Peak^rep_t = max(Peak^rep_{t−1}, E^rep_t).
- DD^risk_t = 1 − E^risk_t / Peak^risk_t.
- DD^rep_t = 1 − E^rep_t / Peak^rep_t.

| Event | Effect on risk equity | Effect on Peak^risk | Effect on drawdown |
|---|---|---|---|
| A holding **enters** stale status at t | E^risk drops by q·P^last (the holding leaves risk equity) | **Unchanged.** A running maximum cannot fall | DD^risk rises by that amount over the peak. A C3 or C2 trigger is possible (dual trigger, 18.4) |
| Stale period continues | The holding contributes 0 | Can rise only if the *other* components set a new high | Tracks the fresh holdings only |
| The holding **returns** to valid pricing at t′ | E^risk rises by q·P_{t′} (the **actual new close**, which may be below or above P^last) | It may rise if E^risk_{t′} exceeds the old peak. That is a *higher* peak, which makes later drawdowns larger, never smaller | DD^risk falls. That is a **current** value only; see the protections below |

**A recovery from stale pricing cannot silently reset or improve a historical drawdown:**
1. **Records are append-only.** Every session record stores E^rep, E^risk, both peaks and both drawdowns. Nothing is ever recomputed. Maximum drawdown = max over **recorded** DD values (for each measure), so it can never decrease.
2. **Peaks never decrease and are never reset**, including at resumption.
3. **The C3 halt is not lifted by a resumption.** Lifting needs **both** DD^risk and DD^rep < θ_recover **and** a manual `risk_reset` record with a matching approval (D10, D23). A jump in risk equity alone changes nothing.
4. **Attribution is explicit.** Each session record splits the change in E^risk into:
   - (a) market moves of fresh holdings;
   - (b) stale entries (−q·P^last);
   - (c) stale resolutions (+q·P_{t′});
   - (d) cash flows (dividends paid, costs).

   Reports show (b) and (c) separately, so a recovery caused by resumption is visible as such.
5. **C2 dual trigger.** A mid-week resumption cannot mask other losses: the reported-equity loss is checked too (18.4).

**Separation in reports.** Every daily and final report shows reported equity and risk equity, their peaks, their drawdowns and their maximum drawdowns **side by side**, plus the valuation interval [E^risk, E^rep]. They are never merged, averaged or substituted for each other. The paper portfolio's headline return series is **reported equity**, labelled so; risk equity is labelled "conservative (stale and receivables at zero)".

### 19.3 D28: Order reservations and the settlement calendar

**Reservations.** A buy order committed at T's close (new or carried, D5) creates a reservation:
- Res_j = shares × T's close × (1 + slippage + cost estimate).
- It is **recomputed at each decision** while the order is carried.
- It is **released** when the order fills (it is replaced by the actual obligation), is cancelled, is superseded (D26) or expires.

**Revised ledger quantities** (supersedes the ABP and WC rows in 18.2):

| Symbol | Definition |
|---|---|
| ResPending | Σ reservations of committed, unfilled buy orders |
| ABP at a fill batch | SC − UBO − Σ actual cost of buys already filled earlier in the same batch. The batch's own reservations are released into it, so they are not double-counted |
| ABP for a new commitment at a decision | SC − UBO − ResPending of other orders (orders that cannot be funded are reduced, `CASH_LIMITED`) |
| **WC** | **SC − UBO − ResPending.** Yes, pending buy reservations reduce withdrawable cash |

The reason for the WC rule: an open buy order commits funds; withdrawing them would leave the order unfunded. This is conservative. That a broker blocks funds for open orders is broker policy: **B9, unverified**.

**Settlement-calendar transition.**
1. **Source.** The NSE Clearing capital-market **settlement calendar** (settlement number and type, trade date, pay-in date, pay-out date). It is ingested and hashed **before** the decision for each trade date.
   - Whether it is published in a machine-readable form, and its exact location, is **NOT VERIFIED**.
   - Until a source is approved, nothing settles (below).
2. **At each fill** (session S) record `settlement_no`, `payin_date` and `payout_date` from the calendar.
   - Sells go into USP.
   - Buys go into UBO and unsettled holdings.
3. **At the end of each session D** (evening run, before D's decision):
   - Sells with payout_date = D: USP → SC, record `settlement_completed`.
   - Buys with payin_date = D: UBO cleared against SC.
   - Buys with payout_date = D: unsettled → settled holdings.
   - Each record carries the calendar file's hash.
4. **Funding consequence.** Proceeds settled at D fund buys from the first open after D. Under normal T+1 that is the S+2 open. A settlement holiday moves D later, and the funds move later with it.
5. **Fail closed:**
   - No calendar evidence for S's settlement → USP and UBO stay unsettled, and an incident is raised. Proceeds are **never** settled by assumption.
   - The calendar disagrees with the expected T+1 → the calendar governs, and an incident is raised.
6. **Not modelled:** exchange auctions or close-outs caused by a **counterparty's** short delivery on our buys (**B10, unverified**; rare). Our own sells use settled holdings only (B7), so we never short-deliver.

**Broker assumptions B1–B10.** All remain **UNVERIFIED** for any broker and are labelled so in every report:
- B1 no same-day credit from sales;
- B2 settled credit usable from the next open;
- B3 full value required for buys;
- B4 withdrawal timing;
- B5 timing of charges;
- B6 early pay-in of shares before a sell;
- B7 no selling of shares not yet paid out to us;
- B8 exits in the BE series;
- B9 funds blocked for open orders;
- B10 counterparty short-delivery handling.

Each is the conservative choice, so verification can only relax restrictions, which would itself need a new approval record.

### 19.4 Frozen-design checklist

**[Revision 15: D3 (APPROVED 2026-12-07) and D6 (DESIGN APPROVED, Revision 14, 26.1) no longer await approval; their rows are kept and marked. D29: D29-T ACCEPTED, D29-R CONDITIONALLY APPROVED (26.2–26.3). Current statuses: the register.]**

**Already decided (not awaiting approval; Revision 15):**
- **D3:** APPROVED (2026-12-07).
- **D6:** DESIGN APPROVED (26.1); implementation and permanent repository test verification pending; p = 1% unapproved (D18).
- **D29-T:** ACCEPTED (26.2).
- **D29-R:** CONDITIONALLY APPROVED for paper-trading simulation design only; NOT approved for live trading or broker execution (26.3).
- **[Revision 16, approved by you (29.1); the rows below are kept and marked]:**
  - D4 APPROVED (the D28 dependency and the manual dividend-filing procedure are outstanding);
  - D5 APPROVED with K = 5, plus the index-leaver exemption;
  - D26 APPROVED;
  - D7 APPROVED;
  - D8 APPROVED (C1–C5, mandatory status, L1/L2/L3; no D18 value);
  - D21 APPROVED, option (b) with the integrity override (reason-code list entries pending);
  - D24 APPROVED (T+1, missing file → VOID, six clarifications, genesis seeding, leaver rules 1–4);
  - D27 APPROVED.

**A. Ready for your explicit approval** (one approval record per item or parameter, D23):

| Item | What you would approve |
|---|---|
| D3 | **[APPROVED 2026-12-07; not awaiting approval]** Paper-portfolio name and definition |
| D4 | Ex-date receivable; cash only on evidenced payment date; pending indefinitely otherwise (17.1) |
| D5 + D26 | Carry-over for up to 5 sessions at the original target; supersession |
| D6 | **[DESIGN APPROVED, Revision 14 (26.1); implementation and permanent repository tests pending; p unapproved (D18); not awaiting design approval]** Liquidity cap (restrict-only) |
| D7 | ATR stop and per-trade risk not applied to the paper portfolio |
| D8 | **[APPROVED 2026-12-07 as C1–C5, mandatory status and layers L1/L2/L3, with SCENARIO as part of L2 (17.6); no D18 value]** The C1–C5 specification, their mandatory status, and test layers L1, L2 and SCENARIO (specification only) |
| D10 refinement | Dual trigger on risk and reported equity; peaks per 19.2 |
| D11 rules | R1–R4, cumulative denominator, the 26-VOID meaning (18.3) | **[Including the R1–R3 floors and the 13-VOID warning: D11 rules, not D18 (28.2).]**
| D14 | RFC 3161 timestamps (the authority is chosen with the host) |
| D16 | Python 3.13.18 on the host; 3.12.3 as the tested alternative |
| D19 | Theoretical reference |
| D20 | No redistribution |
| D21 | Option (b), with the integrity override (17.7) |
| D22 | Stale valuation, risk equity, attribution, disclosure (18.4, 19.2) |
| D23 | Approval records and the amendment rules |
| D24 | Point-in-time membership |
| D25 | Classes, and the separation of counts and triggers (18.1, 19.1); not the BE item. **[Revision 17: APPROVED (core), 2026-12-08 (section 30). The BE item and the values X and Y are not approved]** |
| D27 | Fractional entitlements |
| D28 | Settlement ledger, reservations, calendar transition, fail-closed rules (18.2, 19.3) |

**B. Still pending:**
- D1 final confirmation at freeze.
- D9 classification methodology (effective date not verified). C1 stays inactive.
- D12 total-return index.
- D25 BE-series exits (B8). **[Revision 17: still pending; excluded from the D25 approval. Needs TB5 evidence and your separate approval.]**
- D28 settlement-calendar source.
- D23 whether you sign.
- Broker assumptions B1–B10: unverified, non-blocking.
- **D18: every threshold** (after the rehearsal). **[Revision 15: the list is in 28.2.]**
- D29-R conditions: the NSE field specification for `PricRg` and `BidIntrvl`, and V8 (26.3, 26.5).
- D2 start date (last).

**C. External infrastructure blockers:**
- **I1** persistent host, and with it I2 time sync, I3 Python environment, I5 `aura_forward` (D17), I6 warm-up data, I7 network allowlist, I11 monitoring and alerts, I12 crash recovery, I13 secrets.
- **I8** private anchor repository, deploy key and protections (your action); push-time evidence verified on the host.
- **I9** RFC 3161 authority.
- **I10** backup destination (D15).
- **T0:** your full model verification (`README_VERIFY.md` step 2) and a second persistent copy.
- **I4:** model verification on the host.
- The settlement-calendar source and the dividend-filing procedure (operator access to NSE filings).

**D. Tests and rehearsals required before the 500-session evaluation:**

| Stage | Required evidence |
|---|---|
| **L1 implementation tests** (CI, Python 3.12 and 3.13, clean clone, lint at baseline) | Forward engine (test-only settlement-off equivalence with `Engine.run`; fill evidence; no price substitution; carry-over and supersession); settlement ledger (all quantities, reservations, calendar transitions, holidays, missing calendar fails closed, B7); dividends (receivable, evidence, pending-forever, reversal); CA-X (every failure cause, held-through, late resolution); D25 classes and the four counts; D22 (stale entry and resumption, peaks never decrease, recorded maximum drawdown never decreases, attribution, dual trigger); C1–C5 matrix (normal, breach, stale, missing, restart, kill switch, interactions, restrict-only properties); records (hash chain, write-once, database trigger, anchors, RFC 3161, duplicate rejection, tamper detection); approval records and start guard (refuses missing, mismatched or non-PRODUCTION values); membership point-in-time; crash, duplicate-run and restart idempotence; **existing tests unchanged** (architecture test: only the gateway supplies prices; historical gateway; sealed-data guards). **CI alone is not readiness** |
| **Host verification** | `verify_bundle.py` ALL CHECKS PASSED on the host; environment hash recorded; database marker and append-only role checked; alerts fire for each condition; anchor push and push-time read; RFC 3161 token verifies |
| **L2 rehearsal** | 20 consecutive scheduled sessions on the REHEARSAL chain, with zero unexplained incidents (planned drills excluded). Every control exercised at least once (drill values or shadow logs); C4 fault injection; C5 drill with and without an approval record; D21 allowed and refused |
| **SCENARIO chain** | Synthetic-data runs for anything the market did not produce: drawdown, weekly loss, suspension ≥ 20 sessions, demerger pre-listing, settlement holiday, dividend without evidence, three gaps (VOID), five excused gaps (review) |
| **Drills** | Restore from backup with full chain verification; crash at each stage; duplicate run; clock-offset refusal; anchor-repository outage leading to VOID |
| **Gate review** | You review the rehearsal and drill report. Then: D18 thresholds approved → a PRODUCTION profile record → start date (D2) approved → official genesis. The evaluation starts only after all of these |

---

## 20. Consistency review before freeze (Revision 8)

A consistency-only review; resolved sections were not redesigned. Nothing is in effect, and every threshold is unapproved and inactive.

### 20.1 Findings

| # | Finding | Type | Resolution |
|---|---|---|---|
| F1 | C2 defined W^risk but not W^rep | Missing definition | W^rep = E^rep at the previous ISO week's last official close; in the genesis week, W^risk = W^rep = initial capital |
| F2 | **Recognition gains could mask losses in C2.** Some value is recognised without a market move: a pre-listing entitlement first valued at listing, a late CA resolution (CA-X), or a stale holding's return to risk equity. Each raises equity (in E^risk, E^rep or both) in the week it is recognised, and can offset genuine losses in that week. The dual trigger covers stale resumption (E^rep already held the stale value), but **not** entitlement and late-CA recognition, which raise both measures | **Genuine gap** (small) | **Proposed:** the C2 loss excludes recognition gains booked in the current week: L^x = 1 − (E^x_t − G^x_week) / W^x for x ∈ {risk, rep}, where G^x_week is the sum of recognition credits that week (already recorded by the 19.2 attribution). Restrict-only: losses can only look larger. C3 is unchanged: recognised value is real; it can raise a peak (stricter) and lower the current drawdown, but cannot lift a halt without a manual reset (D10) |
| F3 | The register's D10 row did not mention the pending dual-trigger refinement | Labelling | Row updated |
| F4 | D18's list omitted the R3 budget warning (13 VOIDs), and D11's 5% and 10% rates were not marked as parameters | Labelling | D18 lists every parameter. The D11 rates are evaluation-validity parameters, approved with D11's rules, not risk thresholds. **[Revision 15: by your decision, the R1–R3 rates with their minimum counts and the 13-VOID warning are all D11 validity and integrity rules, not D18. The D18 list is in 28.2.]** |
| F5 | The dependency note said D8 "cannot be fully approved before D21, D24, D25" | Wording | D8 can be approved together with or after them |
| F6 | **The start guard requires all five controls active, but C1 also needs the D9 methodology.** If D9 stays unresolved, no official start is possible | Dependency, not a design flaw | Stated explicitly: D9 must be approved (or you decide otherwise about C1's mandatory status) before D2 |
| F7 | D13's deadline evidence relies on the GitHub activity endpoint (**unverified**) **or** the RFC 3161 token (D14) | Dependency | If the endpoint proves unavailable, D14 becomes necessary. Approving D14 removes that dependency |
| F8 | Approvals given before the host exists cannot be chained yet | Procedure | They are recorded in this register with your verbatim text and date, then transcribed as D23 records (with document hashes) as the first act on the host, **before** any rehearsal. The transcription is checked against this register |

### 20.2 D10 and D22: can a loss revealed by stale holdings be overlooked?

**No.**
- **While stale:**
  - E^risk already counts the holding at zero, the maximum possible loss for a long position. The loss is booked in the week it goes stale (C2) and in the drawdown (C3).
  - E^rep holds it at the last valid close.
- **When it resumes lower:** E^rep falls by q·(P^last − P_new) in that week, so L^rep and DD^rep reveal the loss. E^risk rises by q·P_new, a recognition gain; under F2 it is excluded from L^risk.
- **When it is delisted or written off:** both measures fall to zero value on that date. E^risk is unchanged; E^rep reveals the loss.
- **Trigger and recovery:**
  - C2 triggers if **either** loss ≥ λ; C3 if **either** drawdown ≥ θ.
  - A C3 halt lifts only when **both** drawdowns are < θ_recover **and** a manual `risk_reset` with approval exists.
  - Peaks never decrease, and recorded values are never recomputed.

**How the two measures interact:**
- E^risk ≤ E^rep always.
- **Every control uses the more restrictive** of the two:
  - for losses and drawdown, the larger;
  - for C1 concentration, stale holdings in the numerator with E^risk as the denominator.
- No control ever selects the less restrictive value.
- Reports show both side by side, with the valuation interval [E^risk, E^rep]. The headline return series is E^rep, labelled so.

### 20.3 Confirmations

- **D25 thresholds.**
  - The VOID trigger (n_gap ≥ 3) and the review trigger (n_excused + n_prelist ≥ 5) are D18 parameters: **unapproved and inactive**.
  - Approving D25 approves the classes, the counts and the form of the triggers. **It does not approve the numbers 3 or 5.** **[Revision 17: D25 was approved on exactly this basis (2026-12-08). The numbers 3 and 5 remain unapproved and inactive.]**
  - Before approval, these exist only as test fixtures, rehearsal drills and SCENARIO runs.
- **D28 broker assumptions B1–B10.** All **UNVERIFIED** for any broker, and labelled so in every report. Approving D28 approves the conservative modelling choices, not any claim about broker behaviour.
- **D8 cannot activate a threshold.** Approving D8 approves the specification, the mandatory status and the test layering only.
  - Activation needs (1) a separate D18 approval record for each value and (2) a PRODUCTION profile matching those records.
  - The start guard and the OFFICIAL chain refuse anything else.
  - No PRODUCTION profile exists.

### 20.4 Technical issues that genuinely prevent design approval

**None.** F2 is a small, restrict-only correction that is ready to approve with D10/D22. F6 and F7 are dependencies for *starting*, not for approving the design.

The following do not block design approval:
- open items outside the design: D9, D12, the D28 calendar source, D25 BE exits;
- infrastructure provisioning;
- broker verification.

---

## 21. D3 and D6 clarification (Revision 9)

Nothing here is in effect. This section governs over sections 4.4 and 14 (E4) and the register's earlier D3 and D6 wording.

### 21.1 D6: Liquidity cap from the previous session's volume (replaces the T+1 volume rule)

**The problem (your finding, confirmed).**
- Sections 4.4 and 14 (E4) capped an **opening** fill at 1% of the **same session's full-day** traded quantity.
- That quantity is unknown at the open, so the rule used future information.
- It could only *reject* fills, never help them, so its bias was adverse. But it is still look-ahead, and it is removed.

**Proposed rule.** All inputs are published by the decision cut-off of session T, before the fill at the open of S = T+1:

```
cap_i,S = floor( p × V_i,T × r_i,S )      p = 1%  (D18 parameter, unapproved)
filled_i,S = min( order_qty_i,S , cap_i,S , cash-limited qty (D28) , held qty for sells )
```

| Symbol | Definition |
|---|---|
| V_i,T | The security's official total traded quantity on session T, from T's bhavcopy, in the same series (EQ), mapped by ISIN or `security_id` (D24, D25) |
| r_i,S | Corporate-action factor for a verified action with ex-date S: min(1, post-action shares ÷ pre-action shares). A split or bonus keeps the smaller, unadjusted cap (r = 1); a consolidation scales it down. Unverified actions take the CA-X path. Never scaled up |
| p | 1%, proposed; unapproved |

**Missing, zero or unusable volume.** If V_i,T is missing, zero, from a stale or invalid row, or T was not a trading session for that security (suspended, not yet listed):
- **cap = 0.**
- The order is unfilled, with reason `LIQUIDITY_NO_EVIDENCE` (or `LIQUIDITY_ZERO_VOLUME`).
- Cash and shares are unchanged.

**Consequence.** On the first session after a suspension or a listing, nothing fills. Fills become possible from the next session, using that first day's volume. Exits are therefore delayed by one session, which is conservative.

There is **no substitution**: no older session's volume, no average and no estimate.

**Partial fills: carried, not cancelled.**
- **Buys:** the filled shares are booked, and the remainder carries over under D5. The remaining value is the original target value minus the value filled. It is retried for up to 5 sessions, each time re-capped with the new previous-session volume, and can be superseded under D26.
- **Sells (trims and index exits):** the remainder carries over under D5.
- **CA exits:** retried until filled, exempt from the 5-session limit (CA-X).
- Each partial fill records cap_i,S, V_i,T, the source file hash and reason `LIQUIDITY_PARTIAL`.
- A carried remainder is cancelled only by supersession (D26), expiry (D5), a risk cancellation (C2, C5) or a VOID.

**Evidence that this is not binding at ₹1,00,000.**
- I ran a read-only count on accepted `aura_real` data for NIFTY 50 EQ rows in 2026. It computed no returns, and the sealed data was not used.
- Daily traded quantity: minimum 27,389 shares, 1st percentile 184,916, median 3,243,469. No zero-volume rows.
- At 1% the cap is ≥ 273 shares, far above any ₹1,200 position.
- The rule exists so that fills are defined from evidence, not because it binds.

**[Resolved: E3 withdrawn; D29-T accepted and D29-R conditionally approved (Revision 14, 26.2–26.3).]** **Related point, flagged only (not changed).** Section 14 (E3) rejects opening fills when T+1's band-hit file shows the band was hit **at any time during T+1**. That is also post-open information. It is restrict-only (adverse bias), like the old liquidity rule. If you want a strict rule that opening fills never use same-session information, this is a separate decision (**D29, PROPOSED**). For example: block a buy only when the official open equals the upper limit (or a sell when it equals the lower limit) computed from T's close and the band percentage known at T. For NIFTY 50 stocks under dynamic ("No Band") limits, there is no published fixed limit at T, so the open could not be tested against one, and an alternative would need defining. **Not resolved here.**

### 21.2 D3: What `band = 0.20` means (from the existing code)

`EqualWeight.on_close` (`src/aura/strategies/equal_weight.py`, unchanged) implements a **relative** band, ±20% of the target value. It is **not** ±20 percentage points.

At each rebalance decision (the first session, then the last session of each calendar month), at T's close:

```
target_T  = f × E_T / n_T                     f = 0.60, n_T = number of tradable members at T (D20: all tradable, none redistributed)
v_i,T     = shares_i × close_i,T              (holding value at T's close)

if i is not a member:            sell all                       (reason rebalance_not_member)
elif v_i,T > (1 + b) × target_T: sell fraction (v − target)/v    (rebalance_trim; shares = floor(held × fraction))
if v_i,T < (1 − b) × target_T:   buy value (target − v)           (rebalance_add; shares = floor(value / fill price))
otherwise:                       no trade
b = 0.20
```

**Notes:**
- Trades restore the holding to the target, not to the band edge.
- The share counts are computed at the fill price (the next open with slippage), so the realised value differs from the target.
- Between rebalances, no band check runs.
- **For the forward engine, E_T is reported equity (E^rep, 17.11):** this is a portfolio decision, not a risk control. Buys are still limited by buying power (D28), the liquidity cap (21.1) and the risk overlay.

**In weight terms**, with 50 tradable members: target weight = 0.60 / 50 = **1.20%**.

| Interpretation | Lower edge | Upper edge | Used? |
|---|---|---|---|
| **Relative ±20%** (the code) | 1.20% × 0.8 = **0.96%** | 1.20% × 1.2 = **1.44%** | **Yes** |
| Absolute ±20 percentage points | −18.8% (impossible) | 21.2% | No: it would almost never trade |

**Examples with E = ₹1,00,000 and n = 50:** target ₹1,200, add below ₹960, trim above ₹1,440.

| Holding at T's close | Relative to target | Action | Whole-share outcome |
|---|---|---|---|
| ₹0 | 0% | Buy ₹1,200 | At a ₹400 fill price: 3 shares. At ₹1,300: 0 shares → `BELOW_ONE_SHARE` |
| ₹1,000 | 83% | None (inside [960, 1,440]) | — |
| ₹900 | 75% | Buy ₹300 | At ₹150: 2 shares. At ₹450: 0 shares → `BELOW_ONE_SHARE` |
| ₹1,400 | 117% | None | — |
| ₹1,500 | 125% | Sell 20% of the holding | 10 shares at ₹150: sell 2. 3 shares at ₹500: floor(0.6) = 0 → `BELOW_ONE_SHARE`, no trade |
| Any, after removal from the index | — | Sell all | Subject to fill evidence |

**Consequence at ₹1,00,000:** whole-share rounding often makes a band breach produce no trade. Each case is recorded, and the realised weights spread widely around 1.2%. This is consistent with D1's "infrastructure test" label.

---

## 22. D3 approved, D6 final wording, D29 investigation (Revision 10)

### 22.1 D3: Approved wording (your decision of 2026-12-07)

> **D3 (APPROVED).** The paper portfolio is `EqualWeight(invested_fraction = 0.60, band b = 0.20)`, as implemented in `src/aura/strategies/equal_weight.py` (unchanged).
> - **Schedule:** at the close of the first session and of the last session of each calendar month, target_T = 0.60 × E_T / n_T, where n_T is the number of tradable index members at T. All tradable members are included; there is no redistribution (D20).
> - **Band (relative):** a holding valued above 1.2 × target_T is trimmed back to target_T; a holding below 0.8 × target_T is topped up to target_T; securities no longer members are sold in full.
> - **Execution and rounding exactly as the existing engine** (`Engine._buy` / `Engine._sell`):
>   - fills at the next session's open with adverse slippage;
>   - sells before buys;
>   - buy shares = floor(value ÷ fill price), reduced while cost exceeds cash;
>   - partial-sell shares = floor(held × fraction + 1e-9);
>   - a full exit sells the whole holding;
>   - under one share is rejected `below_one_share`;
>   - residual cash is held.
> - In the forward engine, E_T is reported equity (17.11). The forward feasibility layer (bands, liquidity, settlement, risk) can only reduce or reject what the engine would do; it never changes its arithmetic.

### 22.2 D6: Final wording (status superseded: DESIGN APPROVED in Revision 14, section 26.1)

> **D6 (CONDITIONALLY APPROVED; p unapproved, D18).**
>
> **Cap.** For a fill at the open of session S, with T the previous scheduled session:
> - cap_i,S = floor( p × V_i,T × min(1, r_i,S) )
> - filled = min(requested shares, cap_i,S, cash-limited shares (D28), shares held for a sell).
>
> **Volume V_i,T.** The security's official total traded quantity on T, from T's official bhavcopy, same series, mapped by ISIN or `security_id`. It must be published and validated by T's cut-off.
>
> **CA ratio r_i,S** = **post-action shares per pre-action share** for one share held:
> - 1:1 bonus → r = 2;
> - split from face value 10 to 2 → r = 5;
> - 10-to-1 consolidation → r = 0.1;
> - no action with ex-date S → r = 1.
>
> Because the cap uses min(1, r), a split or bonus never raises it, and a consolidation lowers it.
>
> **Verification of the action and its ex-date** (needed before r is used). By the decision cut-off of T, all of the following hold:
> 1. The action appears in NSE's corporate-action records (the Bc file and NSE's corporate-action listing) with its ex-date equal to S. Under T+1 settlement the ex-date equals the record date.
> 2. The ratio is stated in NSE's purpose text **and** agrees with the company's own exchange filing.
> 3. Both documents are stored with their hashes.
>
> After the event, the Phase 1 checks (`aura.data.event_verification`: price move and share capital) are run as **confirmation**. A disagreement raises an incident and a forward-only correction.
>
> If an action with ex-date S exists but is **not** verified by T's cut-off: **cap = 0** (`LIQUIDITY_CA_UNVERIFIED`). Fills resume from S+1, using V_i,S, which is already in post-action shares.
>
> **Carried orders.** At each later session S′ of a carried order (D5), the cap is recomputed from scratch with V_i,S′−1 and r_i,S′.
> - Unused capacity never accumulates.
> - A carried **buy** requests the remaining value (original target − value filled), converted to shares at S′'s fill price as the engine does.
> - A carried **sell** requests the remaining shares. If a verified action went ex in between, the remaining shares are floor(remaining × r).
>
> **Missing, zero or invalid V_i,T** (no row, zero, invalid row, suspended, or not listed on T): **cap = 0**. There is no substitute volume.
>
> **Records.** Every attempt writes a `fill_attempt` record: order id; S; requested shares; V_i,T with its file hash; r_i,S with the CA evidence ids; the profile reference for p; cap_i,S; filled shares; and one reason:
>
> | Reason | Condition |
> |---|---|
> | `FILLED` | filled = requested |
> | `LIQUIDITY_PARTIAL` | 0 < filled < requested because of the cap |
> | `LIQUIDITY_ZERO_CAP` | V > 0 but floor(p × V × min(1, r)) = 0 |
> | `LIQUIDITY_ZERO_VOLUME` | V = 0 |
> | `LIQUIDITY_NO_EVIDENCE` | V missing or invalid |
> | `LIQUIDITY_CA_UNVERIFIED` | An unverified action has ex-date S |
>
> A zero fill changes no cash or shares, creates no fill record, and leaves the order carried (its D5 session count increments; CA exits are exempt). A partial fill books the filled shares through the unchanged engine arithmetic and carries the remainder.
>
> **Before D18 approval**, p exists only as a test fixture or rehearsal drill value. The official start requires an approved p.

### 22.3 D29 investigation: price-band protection at the opening fill

**Existing code (inspected, read-only).**
- The historical engine (`src/aura/backtesting/engine.py`, `execution.py`, `orders.py`) has **no price-band check at all**.
- `_buy` and `_sell` reject only for: no price on the execution session (`not_tradable`), not a member, leaves the index, already held, not held, the position or exposure limit, insufficient cash, and below one share.
- `ExecutionModel` fills at the open with adverse slippage. It uses the session's **low** only for stop-losses, which the paper portfolio does not use (D7).
- No module ingests `sec_list`, band-change or band-hit files (`grep` over `src/aura`).
- **So no existing code introduces band look-ahead.** The band rule exists only in this design (section 4.2), and nothing is implemented.

**Data dependencies of the design's section 4.2 rules:**

| Rule | Fields used | Known before the open of S? |
|---|---|---|
| 1 Fixed band | `sec_list` band % (published by T's evening); NSE base price `PREV_CL_PR`; S's **open** | **Yes.** The band % and base price are set before the open. The open is the execution price itself (the pre-open auction result), not later information |
| 2 "No Band" (all 50 NIFTY members on 2026-12-03) | `bh<S>` `HIGH/LOW` flag: "securities which have hit their price bands **during the day**" (NSE readme) | **No: look-ahead.** The flag can come from any time in S |
| 3 Locked session | S's high, low and close, plus `bh<S>` | **No: look-ahead** |
| 4 Missing evidence | Availability of `bh<S>` | **No:** depends on a post-session file |

**Additional finding: the band-hit flag does not mean what rule 2 assumed for these stocks.** On 2026-12-04 (`bh04122026.csv` against `pd04122026.csv`, both official), four NIFTY 50 members were flagged:

| Symbol | Flag | Move from the previous close |
|---|---|---|
| HCLTECH | L (lower) | Never below the previous close (low +1.00%, high +4.53%) |
| AXISBANK | L | Low −0.53% |
| KOTAKBANK | L | Low −0.65% |
| MAXHEALTH | H (upper) | High +0.49% |

None of these moves is compatible with hitting a ±10% band. For dynamic-band securities, the flag's meaning is **unknown**: it may refer to the flexing of dynamic bands or some other event. It is one day's sample, so I verified nothing further. **Using it to reject fills is unjustified, as well as being look-ahead.**

**Superseded by section 23.2 (Revision 11). Controlling rule since Revision 14: D29-T (26.2) and D29-R (26.3); in particular, row a's "no buys committed" is replaced by "no opening fill on either side".** **Proposed point-in-time-safe rule (D29-R; PROPOSED, not approved).** Only information fixed before the open of S is used, plus S's official open (the execution price):

| Step | Rule |
|---|---|
| a. Band regime | The band category for S comes from `sec_list` (and the band-change file), published by T's cut-off. Missing, stale or invalid → no **buys** committed for S (C4). Sells are still committed, with limit checks set to the tightest known regime |
| b. Base price | B_i,S = NSE's base price for S (`PREV_CL_PR`). It is set before the open, though read from S's file. It is cross-checked against T's close adjusted by any verified action with ex-date S; a mismatch raises an incident and no fill |
| c. Fixed band b% | Upper limit U = B × (1 + b), lower limit L = B × (1 − b). **Buy unfilled if open ≥ U − one tick; sell unfilled if open ≤ L + one tick** (`BAND_AT_LIMIT_OPEN`). The tick margin stands in for NSE's unpublished rounding |
| d. Dynamic band ("No Band") | The same test with d, the **initial dynamic operating range**: U = B × (1 + d), L = B × (1 − d). d is a parameter. **Its official value is NOT VERIFIED** (10% is commonly cited; this must be sourced from an NSE circular before approval). If d is unverified at the official start, the start is blocked |
| e. Validity | The open must be valid (> 0). No other field of S (high, low, close, volume, `bh`) may be used for the fill decision. The open-within-[low, high] check is retained only as a data-integrity check on the file; it is not a feasibility signal |
| f. Band-hit file | `bh<S>` is ingested as **audit only**. Fills on days the security appears in it are counted and reported. It never accepts or rejects a fill |
| g. Special sessions | On listing, relisting or demerger-listing days (special pre-open), no fill (consistent with D6: no previous volume) |

**Limitations (stated in every report):**
1. An open strictly inside the limits does not prove that our order would have matched in the pre-open auction. This is the same assumption as the historical engine, labelled.
2. A session locked at the limit with an open more than one tick inside it cannot be detected without post-open information. Such a fill is accepted.
3. The dynamic band can flex during the day; only the opening range matters for an opening fill, and its value d is unverified.
4. Tick rounding of the limits is approximated by a one-tick margin.
5. Removing the `bh` rejection removes an adverse bias, so slightly **more** fills may be simulated than under the withdrawn rule. That bias came from look-ahead and uninterpretable flags, so it is not a defensible protection.
6. Fixed-band securities are mostly outside NIFTY 50. For current members, only the dynamic-band test applies, so **the protection depends on d**.

**Status.**
- Section 4.2 rules 2–4 stay in the document as **under review**. They are **not removed** until D29-R is approved.
- Rule 1 is unchanged and point-in-time-safe.
- E3 in section 14 is superseded on approval of D29-R.

---

## 23. D6 side-specific execution and D29 opening price limits (Revision 11)

Nothing here is in effect. Section 23.1 supersedes the generic fill formula in 22.2, and section 23.2 supersedes the D29-R proposal in 22.3. All thresholds remain unapproved (D18).

### 23.1 D6: Side-specific execution (Revision 14: DESIGN APPROVED as amended by 24.5; see 26.1)

> **D6 (CONDITIONALLY APPROVED; p UNAPPROVED, D18).** This supersedes the single formula in 22.2. Everything else in 22.2 stands: V, r, verification, the zero-volume rule and the reason codes.
>
> **Common inputs**, for a fill at the open of session S (T is the previous scheduled session):
> - cap_S = floor( p × V_T × min(1, r_S) ) shares;
> - p_fill = open_S × (1 + s) for buys and open_S × (1 − s) for sells (`ExecutionModel`, unchanged).
>
> **Buy** (state: remaining value RV, in rupees; it is created as the order's target value):
> - Buy fill = min( floor(RV' / p_fill), cap_S, A ). Here RV' = min(RV, the engine's room_position, the engine's room_invested), the engine's existing limit step. A is the affordable whole shares: the largest q with q × p_fill + cost(q × p_fill) ≤ ABP. This is the engine's own reduce-while-cost-exceeds-cash loop, with ABP (D28) as the cash.
> - **[Revision 12: this bullet and the previous one are superseded by section 24.5.]** **Preserving the engine arithmetic.** The feasibility layer hands `Engine._buy` an order with target value min(RV, cap_S × p_fill), and `Engine._buy` runs unchanged with ABP as cash. A required test asserts that the engine's resulting quantity equals the formula above, including at exact boundaries.
> - **Price changes on a carried buy.** RV is a **value**, never a share count, so a carried buy is re-sized at each session's own p_fill. A higher open gives fewer shares and a lower open more; the value intent is preserved.
> - **After a fill:** RV ← RV − q × p_fill, where q × p_fill is the engine's traded value excluding costs (costs come from cash, as now).
> - **A verified CA between sessions** needs no adjustment: the post-action price already reflects it.
> - **The order ends** when RV < p_fill at a session where nothing else binds (`below_one_share`, recorded; the order stays carried, because a lower later open may allow a share), at expiry (D5: 5 sessions), on supersession (D26), on a risk cancellation (C2/C5) or a VOID. The target is never re-derived from new equity (D5).
>
> **Sell** (state: remaining shares RS, an integer):
> - Sell fill = min( RS, cap_S, H_S ), where H_S is the whole shares held at the open of S that are settled and sellable (D28, B7).
> - **Preserving the engine arithmetic.**
>   - Full exits (`rebalance_not_member`, index exit, CA-X) go to `Engine._sell` with sell_fraction = 1, so all shares, *if* cap_S ≥ H_S. Otherwise they go as a partial sale of cap_S shares.
>   - A partial sale is passed as sell_fraction = n / H_S for the requested n. The engine's floor(H_S × fraction + 1e-9) returns n; a test asserts this.
> - **Creation.** A trim's RS = the engine's floor(H × fraction + 1e-9) at the decision. A full exit's RS = "all", re-read as H at each session.
> - **After a fill:** RS ← RS − filled.
> - **A verified CA** with ex-date in (creation session, S], with r = post-action shares per pre-action share:
>   - a trim's remaining shares become RS ← floor(RS × r), applied before the S attempt and recorded with the CA evidence id;
>   - for a full exit, "all" already includes the shares the verified action credited.
> - **An unverified CA going ex** while a trim is carried: the trim is cancelled (`CA_UNRESOLVED`). The position comes under CA-X, which issues a full exit. A carried full exit continues under CA-X.
> - **The order ends** when RS = 0, at expiry (D5; CA exits exempt), on supersession, or on a VOID.
>
> **Both sides:**
> - Sells execute before buys (engine order).
> - Buys never use same-batch sale proceeds (D28).
> - Every attempt writes a `fill_attempt` record (22.2) with the side-specific state before and after (RV or RS), the cap, A (buys) or H_S (sells), the binding constraint (`REQUESTED`, `LIQUIDITY`, `CASH`, `HOLDINGS`, `ENGINE_LIMIT`) and the reason code.

### 23.2 D29: Opening-fill price limits (revised proposal; superseded in part, final status in 26.3)

#### 23.2.1 Official evidence

Every document below was downloaded during this pass and hashed. It is stored in the scratchpad, not in Git.

| # | Source | Number and date | What it establishes | SHA-256 |
|---|---|---|---|---|
| S1 | SEBI Master Circular for Stock Exchanges and Clearing Corporations, Chapter 1 "Trading" (sebi.gov.in, July 2021 compilation) | Para 2.3.1; para 2.5 (footnotes: SEBI CIR/MRD/DP/34/2012 of 13 Dec 2012; amended by CIR/MRD/DP/25/2013 of 3 Sep 2013); para 18.1 (CIR/MRD/DP/21/2010 of 15 Jul 2010) | 2.3.1: scrip-wise **price bands** (up to 20%) apply to rolling-settlement scrips **except those with derivatives**. 2.5.1: for scrips excluded from price bands, **dynamic price bands** ("dummy filters" or "operating range") prevent acceptance of orders beyond the limits. 2.5.2: **set at 10% of the previous day's closing price** for (1) stocks with derivatives, (2) **stocks included in indices on which derivatives are available**, (3) index futures and (4) stock futures. 2.5.3: relaxed in a market trend. 18.1.3: pre-open call auction for all non-illiquid scrips from 1 Apr 2013. **18.1.8: from 1 Apr 2013, price bands in the pre-open session are as applicable in the normal market** | `6b72ebc9…7f6152` |
| S2 | NSE circular NSE/FAOP/62241 | 30 May 2024 (effective 3 Jun 2024) | Flexing criterion: ≥ 50 trades, ≥ 10 UCCs and ≥ 3 trading members on each side at ≥ 9.90% of the **base price** | `51d691bd…ce86d34` |
| S3 | NSE circular NSE/FAOP/63405 | 14 Aug 2024 (effective 19 Aug 2024) | Flex schedule: 5%, 5%, then 3%, 3%, then 2%, each after a **cooling-off of 15 minutes** (5 minutes in the last half hour). A flex on the cash scrip or the near-month future flexes both | `225cdb69…b5d4a448` |
| S4 | NSE circular NSE/FAOP/64627 | 18 Oct 2024 | Postponed the sliding band | `ad1f75a8…b17ab9f` |
| S5 | NSE circular NSE/FAOP/64995 (Circular Ref. 144/2024) | 8 Nov 2024 (effective 18 Nov 2024) | Sliding band: a flex in one direction moves the other limit by the same amount. Its illustration: "Price band applicable **on start of day**: 10%", base ₹100 → ₹90–₹110 | `874be3c8…a8651c3` |
| S6 | NSE circular NSE/CMTR/62174 (66/2024) | 24 May 2024 (effective trade date 10 Jun 2024) | Price-linked tick size in CM: ₹0.01 below ₹250, otherwise ₹0.05. Reviewed monthly on the last trading day's close. Unchanged on a split or bonus until the next review. "Price determined as per the band will be **aligned as per tick size**". The tick size of each security is in NSE's daily security file | `073c209b…507f1a0` |
| S7 | NSE circular NSE/CMTR/67133 (33/2025) | 13 Mar 2025 (effective trade date 15 Apr 2025) | Tick slabs: < ₹250: 0.01; ₹250–1,000: 0.05; > ₹1,000–5,000: 0.10; > ₹5,000–10,000: 0.50; > ₹10,000–20,000: 1.00; > ₹20,000: 5.00. Monthly review | `8b26e35e…b38589e` |
| S8 | NSE FAQ, Pre-Open Session in the Equity Derivatives segment (updated 3 Nov 2025) | — | The price band and tick size in the pre-open are "same as Normal Market". Opening price = equilibrium price (maximum executable volume, then minimum imbalance, then nearest to base). If no price is discovered, the first trade in the normal market is the open. *Derivatives segment; used as corroboration only* | `444b7b7a…ec3a5` |
| S9 | NSE `sec_list.csv` (fetched 2026-12-07) and the archived `eq_band_changes_DDMMYYYY.csv` files | Daily | The band category per security (a fixed % or "No Band") and the daily band changes | Per file, hashed |
| S10 | NSE bhavcopy (UDiFF) and the PR archive `Pd160625.csv` | 16 Jun 2025 | On the BAJFINANCE split plus bonus ex-date, `PREV_CL_PR` / `PrvsClsgPric` = **9,331.00 (unadjusted)**, with an open of 956.00 | `342dcb3c…559a49a` (PR160625.zip) |

**Not obtained:**
- The original SEBI circulars CIR/MRD/DP/34/2012 and CIR/MRD/DP/25/2013. Only their consolidation in S1 was read.
- NSE's CM-segment base-price methodology for corporate actions.
- A CM-specific pre-open FAQ stating the dynamic band.
- NSE circulars NSE/FAOP/44482 (27 May 2020) and NSE/FAOP/62199: the archive returned 404.
- NSE's daily security file (per-security tick and base price). It is distributed through the "all reports" page; I did not fetch it in this pass.

#### 23.2.2 Two different mechanisms, never to be confused

| | **Fixed daily price band** (`sec_list` band 2, 5, 10 or 20%) | **Dynamic price band / operating range** ("No Band" in `sec_list`) |
|---|---|---|
| Applies to | Rolling-settlement scrips **without** derivatives and not in an index with derivatives (S1 2.3.1) | Stocks with derivatives, and **stocks included in indices on which derivatives are available** (S1 2.5.2) |
| Width | Fixed for the day; changed only by a band-change notice | **10% of the previous day's close at the start of the day** (S1 2.5.2, S5) |
| During the day | Does not move | Relaxed or slid after trades at ≥ 9.90% of base, meeting S2's criteria, **after a cooling-off of 15 or 5 minutes** (S3, S5) |
| Effect on orders | Orders beyond the band are not accepted | Orders beyond the range are not accepted (S1 2.5.1) |
| Can it change before the open? | No (published by T's evening) | **No, as far as the evidence shows.** A flex needs executed trades plus a cooling-off of ≥ 5 minutes. The pre-open auction matches once (around 9:08–9:12), and continuous trading starts at 9:15, so no flex can take effect before the opening price is set. The range for the open is the **start-of-day 10%**, and S1 18.1.8 applies normal-market bands in the pre-open |

The value d = 10% is **not** a fixed price band. It is the start-of-day operating range of the dynamic mechanism, from SEBI's master circular (S1 2.5.2), which consolidates CIR/MRD/DP/34/2012 as amended by CIR/MRD/DP/25/2013 (3 Sep 2013). It is illustrated in NSE/FAOP/64995 (S5). Applicable category: S1 2.5.2.1–2.5.2.4.

#### 23.2.3 Regime of each NIFTY 50 constituent on each historical session (verified from dated official files)

**Method** (read-only; no returns computed; sealed data not used):
- **Anchor:** the official `sec_list.csv` fetched 2026-12-07 (all 50 current members "No Band").
- **Changes:** NSE's archived `eq_band_changes_DDMMYYYY.csv` for **every** accepted session 2023-01-02 → 2026-12-03, plus 2026-12-04 and 2026-12-07. That is 973 files; the SHA-256 list is stored (`bandch_SHA256SUMS`).
- **Reconstruction:** each member's regime on session D = the "From" value of its first change after D, otherwise the anchor.
  - Members are mapped by `security_id` with their symbol *as of that date* (`security_listings`), so renames (ZOMATO → ETERNAL, TATAMOTORS → TMPV) are handled.
  - Consistency check: the state implied by the previous change ("To") equals the reconstructed state. **0 inconsistencies.**
- **Missing evidence:** the 13 May 2024 change file returned HTTP 404 on two attempts. That session's state is inferred from the neighbouring files (No Band both before and after), which is **not direct evidence**.

**[Revision 12: this table is superseded by the corrected table in 24.2. HDFC is dynamic by SEBI category, not "unverified".]**

| Result (48,737 member-sessions over 972 sessions) | Member-sessions | Detail |
|---|---|---|
| **Dynamic ("No Band")** | 48,370 | Every member on every other session |
| **Fixed 5%**: special sessions | 100 | **All 50 members on Saturday 2 Mar 2024 and Saturday 18 May 2024** ("No Band → 5" in that day's file, "5 → No Band" on the next session). On both days member opens were within +1.40% / −1.91% and highs and lows within ±4.17%, consistent with a 5% band |
| **Fixed 5% then 20%**: newly listed securities while index members | 137 | JIOFIN (EQ series fixed until 2023-09-06), ITCHOTELS (to 2025-02-07), TMCV (to 2025-11-14), KWIL (to 2026-02-23). **Their pre-listing sessions are included only as an artefact of the backward reconstruction.** No trading occurred then (D25 PRE_LISTING) |
| **Unverified** | 130 | HDFC (2023-01-02 → 2023-07-12). It merged into HDFC Bank, has no current anchor, and had no change in any file. Its regime is **not verified** by this method |

**Conclusions:**
1. Index membership does **not** guarantee the dynamic regime. There were exchange-wide special sessions with fixed bands, and newly listed index members carried fixed bands.
2. The regime must therefore come from **dated pre-trade evidence for each session**: `sec_list` plus that session's band-change file. It must never be inferred from membership or from SEBI's category alone.

**Empirical check of the opening range** (read-only, accepted `aura_real`): **47,580** member-sessions excluding corporate-action ex-dates.
- The open relative to the official previous close is at most **+9.998%** and at least **−10.000%**.
- **8 opens sat exactly at a limit.** All 8 equal the 10% limits rounded **inward** to the tick:
  - upper limit = floor to tick of (base × 1.10), lower limit = ceil to tick of (base × 0.90);
  - examples: ADANIENT 2023-02-02 at 2,348.85; CIPLA 2024-10-31 at 1,560.05; INDUSINDBK 2025-03-11 at 810.45; TRENT 2025-04-07 at 5,006.60.
- A ninth, JSWSTEEL 2025-04-07 at −9.92%, opened inside its limit.
- **No open lay beyond ±10%.**

This supports, but does not prove: start-of-day d = 10%, base = previous close, and inward tick rounding. **The rounding direction is inferred from these 8 cases**; NSE's text says only "aligned as per tick size".

#### 23.2.4 Base price

**[Revision 14: the base and limit recomputation in 23.2.4–23.2.5 is a cross-check only. The limits come from the exchange's `PricRg` (26.3).]**

| Session type | Base B for the opening limits | Evidence |
|---|---|---|
| No corporate action with ex-date S | The official previous close of T (`PREV_CL_PR` / `PrvsClsgPric`). On every such member session it equals T's official close (0 differences > 0.1% in 2023–2026) | S1 2.5.2 ("previous day's closing price"); data |
| **Verified share-count action** (split, bonus, consolidation) with ex-date S | **Not published in the files obtained.** On BAJFINANCE's 16 Jun 2025 ex-date (split 2 → 1 plus bonus 4:1, r = 10), both the bhavcopy and the `pd` file show the *unadjusted* 9,331.00 against an open of 956.00 (S10). The exchange's adjusted base is presumably about 9,331.00 / 10 = 933.10 (the open would then be +2.45%), but its exact value and rounding are **NOT VERIFIED**. **Rule: use candidate bases** B ∈ {floor-to-tick(close_T / r), ceil-to-tick(close_T / r)} and the most restrictive limits across them (below) | S10; inference |
| Ordinary dividend ex-date | The official previous close. That NSE does not adjust the base for dividends is **NOT VERIFIED**. **Rule:** candidates {close_T, close_T − verified dividend per share}, using the most restrictive limits | Inference |
| Rights, demerger or other ex-dates; any **unverified** action | **No opening fill** (`BAND_BASE_UNVERIFIED`), consistent with D6 (cap 0). A demerger parent may also have a special pre-open on its ex-date | — |
| Listing, relisting or IPO day (special pre-open: no price bands, wide operating range) | **No opening fill** (D6: no previous volume) | Special pre-open FAQ (search result; not downloaded) |

**Most-restrictive rule for candidate bases:** U = min over candidates of U(B), L = max over candidates of L(B). The rule can only remove fills. **[Revision 12: defined precisely as an interval intersection, with an empty intersection rejected: section 24.4.]**

#### 23.2.5 Tick size and the exact boundary test

**Tick for security i on S:**
- **Primary:** NSE's daily security file (the tick field), from the file for S published before the open. This file has **not yet been obtained or validated** (blocker).
- **Fallback, for cross-checking only:** the slab table in force on S (S6 from 10 Jun 2024; S7 from 15 Apr 2025), applied to the official close on the last trading day of the previous month. Before 10 Jun 2024: ₹0.05.
- On a split or bonus, the tick is unchanged until the next monthly review (S6).
- If the primary and the fallback disagree, raise an incident and take the **larger** tick, which gives the wider no-fill margin.

**Exact test.** All arithmetic is exact decimal, in paise. Let τ be the tick and d the start-of-day range: 10% for dynamic, b% for fixed.

```
U(B) = floor_τ( B × (1 + d) )        L(B) = ceil_τ( B × (1 − d) )
U = min over candidate B of U(B)     L = max over candidate B of L(B)

BUY  is unfilled (BAND_AT_LIMIT_OPEN)  if  open_S ≥ U − τ
SELL is unfilled (BAND_AT_LIMIT_OPEN)  if  open_S ≤ L + τ
If open_S > U + τ or open_S < L − τ:   data or regime inconsistency → incident, no fill on either side
```

**The one-tick margin.** It blocks an open at the limit and one tick inside it. That covers uncertainty in the rounding direction and in the base by up to one tick. It is conservative: an open one tick inside the limit may really have been fillable.

**Example:** CIPLA 2024-10-31, B = 1,418.25, τ = 0.05. U = floor(1,560.075) = 1,560.05; open 1,560.05 ≥ U − τ = 1,560.00, so a **buy is unfilled**. L = ceil(1,276.425) = 1,276.45; the open is far above L + τ, so a **sell is fillable**.

#### 23.2.6 What the simulator can and cannot know about the opening match

**Can know** (before or at execution):
- the regime and the start-of-day range;
- the base price (except where noted);
- the tick;
- the official opening price. For pre-open-eligible securities this is the call-auction equilibrium (maximum executable volume, then minimum imbalance, then nearest to base; S8 corroborates). If no equilibrium is found, it is the first continuous-market trade;
- the previous session's traded quantity (D6).

**Cannot know:**
- the pre-open order book, its depth or its imbalance;
- whether a simulated order at the equilibrium price would have been matched or rationed;
- queue priority, or our own market impact;
- whether a flex or a halt occurred after the open;
- whether the opening price came from the auction or from the first continuous trade;
- the exchange's exact adjusted base on corporate-action ex-dates.

**Assumption, labelled in every report.** A simulated order is a small pre-open order that fills at the official open (with slippage), within the D6 cap, unless the open is within one tick of the opening limit.

#### 23.2.7 Revised D29 wording (superseded by 24.7)

> **D29-R (PROPOSED).** For each order to fill at the open of S:
> 1. **Regime** = the security's band category for S, from that day's `sec_list` plus its band-change file, both published before the open and hashed. **No Band** → dynamic, d = 10% (SEBI master circular ch. 1 para 2.5.2, consolidating CIR/MRD/DP/34/2012 as amended by CIR/MRD/DP/25/2013; categories 2.5.2.1–2.5.2.4; start-of-day value per NSE/FAOP/64995). A number → fixed band of that percentage. Missing, stale or invalid evidence → no buys committed (C4) and no opening fill for that security. The regime is never inferred from index membership.
> 2. **Base** B per 23.2.4, with candidate bases resolved most-restrictively. Corporate actions that are unverified, rights, demergers, listing days → no opening fill.
> 3. **Tick** τ from NSE's security file for S, cross-checked against the circular slab table; the larger is taken if they disagree.
> 4. **Test** per 23.2.5: a buy is unfilled if open ≥ U − τ; a sell is unfilled if open ≤ L + τ; an open outside [L − τ, U + τ] is an incident with no fill.
> 5. **Only pre-open facts and the official open are used.** The session's high, low, close, volume and `bh` flags are **never** used to accept or reject an opening fill. `bh` is ingested for **audit only**: fills on days the security appears in it are counted and reported.
> 6. **Intraday flexing or sliding** (NSE/FAOP/62241, 63405, 64995) cannot change the range before continuous trading starts, because it needs trades plus a cooling-off. It is recorded as context only.
>
> Unfilled orders follow D5 and CA-X. Every decision records the regime evidence, B and its candidates, τ and its source, U, L, the open and the outcome.

#### 23.2.8 Remaining limitations and verification items (superseded by 24.8)

| # | Item | Status |
|---|---|---|
| V1 | Inward tick rounding of the limits | Inferred from 8 of 8 historical at-limit opens. NSE text not obtained |
| V2 | The exchange's adjusted base on share-count ex-dates; whether dividends adjust the base | **NOT VERIFIED.** Handled by candidate bases (most restrictive) |
| V3 | That the dynamic 10% range applies in the **CM** pre-open | Supported by SEBI 18.1.8 (normal-market bands in pre-open), S8 (derivatives pre-open: same band as normal market) and the empirical ±10.000% bound. No CM-specific NSE statement obtained |
| V4 | NSE daily security file (tick and base) | Not yet obtained; needed before the start |
| V5 | 13 May 2024 band-change file | 404 at NSE's archive; that session's state is inferred |
| V6 | HDFC regime 2023-01-02 → 2023-07-12 | Unverified (no anchor). It matters only for rehearsal on history, not the forward evaluation |
| V7 | Original SEBI circulars of 2012 and 2013; NSE/FAOP/44482 and 62199 | Not obtained (404). The consolidated master circular was used |
| V8 | The open may be the first continuous trade rather than the auction price | Not distinguishable from the bhavcopy |
| V9 | Opens more than one tick inside a limit, on a session locked at that limit | Undetectable without post-open data; accepted |


## 24. Final D6 and D29 points before approval (Revision 12)

Nothing here is in effect. This section answers your six points on Revision 11:
- 24.1 file timing;
- 24.2 HDFC;
- 24.3 the two special sessions;
- 24.4 the corporate-action interval;
- 24.5 D6's RV versus RV′;
- 24.6 data coverage.

Section 24.7 gives the complete revised D29-R and 24.8 the remaining limitations. Where this section differs from 23.1 or 23.2, this section governs. All thresholds remain unapproved (D18).

**Evidence handling.** Every file was downloaded during this pass and hashed with SHA-256. Hashes appear in full in the decision register's D29 evidence register. Files are stored in the session scratchpad, not in Git. Only read-only database queries were run.

### 24.1 Official file timing and effective session

#### 24.1.1 What each file is, and which session it governs

| File | Content | Effective session | Evidence of the effective session |
|---|---|---|---|
| `eq_band_changes_DDMMYYYY.csv` (file date D) | Band revisions: Symbol, Series, From, To | **Session D itself**, not D+1 | **(a) Official, strongest:** NSE/MSD/60677 says the 5% bands apply to the special session of 2 Mar 2024 only and revert "from the next trade date". NSE/MSD/61893 says the same for 18 May 2024. The file dated 02032024 moves all 50 members No Band → 5, and the file dated 04032024 (the next trade date) moves them 5 → No Band. The pattern repeats for 18052024 and 21052024 (24.3). A file dated D therefore states the bands **in force on D**. **(b) Publication pattern:** 968 of 972 files were last modified on the evening of the session **before** D (24.1.2). **(c) Chain consistency:** in every file, "From" equals the state implied by the previous file's "To" (0 inconsistencies over 973 files, 23.2.3) |
| `sec_list.csv` (undated; one current version) | The full band list: Symbol, Series, Band | **The session after its publication.** A version published after T's close describes session S, the next session | It is republished together with each change file. On 4 Dec 2026, the earlier sec_list observation (section 1.11) has Last-Modified Fri 04 Dec 14:46 GMT, and bc_07122026 has 14:46:08 GMT. On 7 Dec 2026, sec_list has 12:48:12 GMT and bc_08122026 has 12:48:09 GMT. The anchor sec_list (fetched 7 Dec, 08:38 UTC, during session 7 Dec) equals the "To" of all 253 rows of bc_07122026, so it is the 7 Dec state. Tonight's sec_list (Last-Modified 7 Dec 12:48:12 GMT) differs from the anchor exactly as bc_08122026 says (below), so it is the 8 Dec state |

**Tonight's cross-check (7 Dec 2026, after the close).** bc_08122026.csv has 6 rows:

| Row | Change | In tonight's sec_list |
|---|---|---|
| SOMATEX EQ | 10 → 5 | Shown, matches |
| C2C SM | 20 → 10 | Shown, matches |
| DCCL SM | 20 → 10 | Shown, matches |
| DIGIKORE SM | 20 → 10 | Shown, matches |
| ENSER SM | 20 → 10 | Shown, matches |
| SALASAR BE | 20 → 5 | Matches. The "From 20" is the old **EQ** row: SALASAR moved from series EQ (20%, anchor) to series BE (5%, tonight). Because the key (Symbol, Series) changed, a plain row-wise difference did not pair them. This is not an inconsistency |

Tonight's list also has 14 rows removed and 6 added: listing changes, which the change file does not report. **Consequence:** sec_list is the source for "which (symbol, series) exists", and the change file is the source for "what changed". The two are cross-checked.

#### 24.1.2 Publication evidence (historical)

**Method.** An HTTP HEAD request was sent for every one of the 973 change files on 2026-12-07. The `Last-Modified` header was recorded (list hash `59431a56…cb9880`).

**What `Last-Modified` is.** It is the server's **current** modification time. It is the **best available** evidence of when the version now served was published, and it is **not proof** of original availability. A file re-uploaded later shows the later time.

| Result (972 files with a preceding session in the list) | Files |
|---|---|
| Last modified on the previous session's date, after its close (15:30 IST) and before D's 09:00 IST pre-open | **968** |
| After the previous close and before D's open, but not on the previous session's date: 27052024 (Sat 25 May 2024, 12:44 IST) | 1 |
| **After session D itself** (re-uploaded later): 05022024 (6 Feb 2024, 20:56 IST); 06022024 (6 Feb 2024, 21:20 IST); 30102026 (31 Oct 2026, 19:33 IST) | **3** |
| Earliest file, 02012023 (the previous session, 30 Dec 2022, is outside the list): 30 Dec 2022, 19:10 IST | 1 (not classified) |

- Time of day of the 968 files: minimum 16:35, 5th percentile 17:20, median 17:59, 95th percentile 19:45 and maximum 23:58 IST.
  - The 16:35 file is 21052024, published after the special session of 18 May 2024, which closed at 12:50.
- The three late files contain **no NIFTY 50 member rows**. They were checked against the members of their dates.
- For those three sessions, the version available before the open **cannot be established** from historical evidence.

**Spot values (UTC):**

| File | Last-Modified (UTC) |
|---|---|
| 01032024 | Thu 29 Feb 2024 12:40:36 |
| 02032024 | Fri 01 Mar 2024 14:46:28 |
| 04032024 | Sat 02 Mar 2024 12:50:06 |
| 17052024 | Thu 16 May 2024 12:20:37 |
| 18052024 | Fri 17 May 2024 14:00:31 |
| 21052024 | Sat 18 May 2024 11:05:06 |
| 02122026 | Tue 01 Dec 2026 12:05:09 |
| 03122026 | Wed 02 Dec 2026 12:27:07 |
| 04122026 | Thu 03 Dec 2026 12:35:08 |
| 07122026 | Fri 04 Dec 2026 14:46:08 |
| 08122026 | Mon 07 Dec 2026 12:48:09 |
| 13052024 | **HTTP 404** (no file) |

**Conclusion for history.** The historical regime table (23.2.3, corrected in 24.2) is a reconstruction from the files NSE serves **today**. It is **not** proof of what was available before each historical open. This matters only for any historical rehearsal. The forward rule below does not rely on `Last-Modified`.

#### 24.1.3 Rule (D29-T, part of D29-R): information available before the simulated open

> **[Revision 14: ACCEPTED, see 26.2.]** **D29-T (PROPOSED).** For the opening fills of session S (T = the previous session):
> 1. **Which files.** The change file dated S, and the sec_list version published after T's close. A file dated anything other than S is never used for S. The file-name date is used only to *select* the file, never as evidence that it was available.
> 2. **When.** Both are fetched by the forward run for T:
>    - after T's official close (15:30 IST, or a special session's announced close);
>    - before T's daily record is committed (S9, deadline 08:30 IST on S).
>
>    Their bytes, SHA-256, fetch time (UTC, from the clock checked by C4) and `Last-Modified` go into T's record. That record is anchored before 08:45 IST on S (S10), before the 09:00 pre-open.
>
>    The execution stage for S (S3, in the run for S) uses **only** the evidence anchored in T's record, plus S's official open. **The system's own anchored fetch time is the availability evidence.** `Last-Modified` is corroboration only.
> 3. **Validation** (any failure → that security's regime is UNKNOWN):
>    - `Last-Modified` of each file is after T's close and not after the fetch time;
>    - the header is exactly as observed, with band values in {2, 5, 10, 20, 40, No Band} and no duplicate (symbol, series);
>    - for each index member, the band in sec_list equals the state carried from S−1's evidence, updated by the S change file (the "From" must equal the carried state; the "To" gives the new state);
>    - a series change (as SALASAR's tonight) is resolved by `security_id`;
>    - an index member missing from sec_list is UNKNOWN;
>    - on a calendar special session (announced by circular), any member whose band in the files differs from the circular's announced band is UNKNOWN, and an incident is raised.
> 4. **Missing file.** If the change file dated S or a sec_list published after T's close is not available by the commit deadline:
>    - every member's regime for S is UNKNOWN, so there is **no opening fill on either side at S**;
>    - buys and trims are carried under D5, and CA-X exits are retried;
>    - the order is recorded `BAND_EVIDENCE_UNAVAILABLE`, and C4 applies.
>
>    sec_list is not accepted alone in place of a missing change file. This is the conservative choice.
> 5. **Several versions before the cut-off.** Every version fetched is stored. The **last version fetched before the commit** is used, and all versions are recorded.
> 6. **Corrections and replacements after the cut-off.** The run for S re-fetches the S change file and sec_list for audit.
>    - If either hash differs from the anchored version, an incident `BAND_FILE_REPLACED` is raised.
>    - The S execution is **never re-evaluated**: there is no retroactive change to fills, cash or positions.
>    - Both versions are stored. If the replacement would have changed a member's regime, the affected fills are flagged `REGIME_EVIDENCE_REVISED` in every report.
>    - A later official notice (a circular) about S's bands is handled the same way.
> 7. **Historical rehearsal** uses the reconstruction in 24.2. It is labelled "regime from currently served files; pre-open availability not established".

**Correction to section 4.3.** The staleness rule "`Last-Modified` is not older than the previous session" is replaced by item 3 above: after **T's close**, not merely on or after T−1.

### 24.2 HDFC's 130 member-sessions: reconciled with SEBI 2.5.2

**The rule** (SEBI Master Circular ch. 1, para 2.5.2; S1). The dynamic price band is set at 10% of the previous day's close for:
- 2.5.2.1 stocks on which derivatives products are available;
- **2.5.2.2 stocks included in indices on which derivatives products are available;**
- index and stock futures.

**HDFC (Housing Development Finance Corporation; symbol HDFC, series EQ), member 2023-01-02 → 2023-07-12:**

| Test | Evidence | Result |
|---|---|---|
| In an index with derivatives (2.5.2.2) | NIFTY 50 membership on all 130 sessions (official membership data, Phase 1); NIFTY 50 has index derivatives | **Satisfied** |
| Own stock derivatives (2.5.2.1) | NSE F&O bhavcopies `fo02JAN2023bhav.csv` (zip `39233653…9f7fc`) and `fo12JUL2023bhav.csv` (zip `c91c6d63…5675b`). On both, the **first and last** member sessions, FUTSTK HDFC rows (three expiries) and 320 and 308 OPTSTK HDFC rows | **Satisfied** at both ends. Sessions in between were not individually checked |
| Any contrary exchange evidence | **0** HDFC rows in all 246 change files dated in 2023 (a fixed band would have needed a change row to enter or leave it). No exchange-wide fixed-band special session between 2 Jan and 12 Jul 2023: the weekend sessions in the price data are 2023-11-12, 2024-01-20, 2024-03-02, 2024-05-18, 2025-02-01, 2026-02-01 and 2026-11-08, all after HDFC's last session. HDFC was not newly listed | **None found** |
| Direct dated band evidence | No archived sec_list exists for 2023. HDFC is absent from the 2026 anchor (it merged into HDFC Bank on 13 Jul 2023), so the backward reconstruction gives no state | **Missing.** This is the only gap |

**Conclusion.** HDFC's NIFTY 50 membership (2.5.2.2), and also its own derivatives (2.5.2.1), **does establish the dynamic regime** for those sessions under the SEBI rule.
- The only exceptions the evidence shows anywhere are exchange-wide special sessions with announced fixed bands, and newly listed securities. Neither applies to HDFC in this window.
- No change file contradicts the regime.
- What is missing is a dated exchange file **naming** HDFC's band. That is a missing **anchor**, not a missing **rule**.

The Revision 11 label "unverified" was therefore too weak and is withdrawn.

**Empirical observation (kept separate; not proof of the rule).** On 2023-05-05, HDFC opened −4.998% against its previous close and traded as low as −5.767%. That is inconsistent with a fixed 2% or 5% band that day. It does not exclude 10% or 20%.

**Corrected table (replaces the table in 23.2.3).** 48,737 member-sessions over 972 sessions:

| Regime | Member-sessions | Basis |
|---|---|---|
| **Dynamic (No Band), anchored**: dated files back to the 2026 anchor | 48,370 | Change files plus anchor (23.2.3 method) |
| **Dynamic (No Band), by SEBI category, unanchored**: HDFC 2023-01-02 → 2023-07-12 | 130 | 24.2: 2.5.2.1 and 2.5.2.2 satisfied, no contrary file. **No dated file names its band** |
| **Fixed 5%: special sessions** (all 50 members, 2 Mar and 18 May 2024) | 100 | 24.3: circulars plus files |
| **Fixed bands: newly listed demerged entities while index members** | 137 | JIOFIN 34 (including 3 EQ sessions at 20%, 2023-09-04 → 06), ITCHOTELS 26, TMCV 22, KWIL 55. Of these, **106 are pre-listing** (no price row; D25 PRE_LISTING) and **31 traded**: JIOFIN BE 10 and EQ 3, ITCHOTELS BE 9, KWIL BE 6, TMCV BE 3 |
| **Total** | **48,737** | |

All dynamic sessions: 48,500. "Unverified": **0**.

### 24.3 The two special sessions: 2 March and 18 May 2024

**Proof of the applicable rule** (official documents only):

| | 2 March 2024 (Saturday) | 18 May 2024 (Saturday) |
|---|---|---|
| Announcing circular | **NSE/MSD/60677**, Circular Ref. 08/2024, 14 Feb 2024, "Special Live trading session on Saturday, March 02, 2024 with intra day switch over to DR site" (SHA-256 `04b67f39…f6da91`) | **NSE/MSD/61893**, Circular Ref. 40/2024, 7 May 2024, the same title for May 18, 2024 (SHA-256 `2483f60d…e758c8`) |
| Text on bands (identical in both) | "All securities (including those on which derivative products are available) will have a maximum price band of 5%. Securities already in 2% or lower price band, shall continue to be available in the respective bands." "All futures contracts shall have daily operating range of 5%." "No flexing of securities or futures contracts shall be applicable on that day." "The price band … applicable at the start of the day at DC shall be applicable at DR too." "All the above changes would be applicable for the Special Session only. Securities and Futures contracts will revert back to the regular price band structure / DPR% / dummy bands & flexing mechanism from the next trade date." | Same |
| Change file for the session | `eq_band_changes_02032024.csv`: 1,893 rows; Last-Modified Fri 01 Mar 2024 14:46:28 UTC (20:16 IST, the previous session's evening); SHA-256 `a0ea80a3…a46a52`. **All 50 members: EQ "No Band → 5"** | `eq_band_changes_18052024.csv`: 1,937 rows; Last-Modified Fri 17 May 2024 14:00:31 UTC (19:30 IST); SHA-256 `e1e0a058…6ec5`. **All 50 members: EQ "No Band → 5"** |
| Revert file (next trade date) | `eq_band_changes_04032024.csv` (Mon 4 Mar): 1,887 rows; Last-Modified Sat 02 Mar 2024 12:50:06 UTC (18:20 IST); SHA-256 `4cacd071…190b`. **All 50 members: "5 → No Band"** | `eq_band_changes_21052024.csv` (Tue 21 May; 20 May was a holiday): 1,931 rows; Last-Modified Sat 18 May 2024 11:05:06 UTC (16:35 IST); SHA-256 `d546ef99…a592`. **All 50 members: "5 → No Band"** |

**Why all 50 members were under a fixed 5% band.**
- The circular overrides the dynamic mechanism for that session only.
- Every NIFTY 50 member was a "No Band" (dynamic) security, not a security "already in 2% or lower".
- So each received the 5% maximum band.
- Flexing was disabled.

The files confirm it member by member, with a publication time before the session. The two documents agree; neither depends on prices.

**Empirical observation (separate; consistent with, not proof of, the rule).** On both days every member opened within +1.40% / −1.91% of its previous close, and highs and lows stayed within ±4.17%.

**Other special session.** On 20 Jan 2024 (Saturday) there was a special session in the price data. Its change file (`eq_band_changes_20012024.csv`, 26 rows) has **no member rows**, so members remained dynamic. Its circular was not fetched. The regime result does not depend on it.

### 24.4 D29-R: candidate bases resolved by interval intersection

> **Definition (replaces "most restrictive limits apply" in 23.2.4, 23.2.5 and 23.2.7).**
> - For each candidate base B_k (k = 1…m; m = 1 when the base is unambiguous), the permitted opening interval is I_k = [L(B_k), U(B_k)].
> - The effective interval is the **intersection** of all I_k:
>   - **effective lower limit L\* = max_k L(B_k)**;
>   - **effective upper limit U\* = min_k U(B_k)**.
> - **If L\* > U\*, the intersection is empty: reject the fill on both sides** (`BAND_INTERVAL_EMPTY`; carried under D5, CA-X retried).
> - Otherwise the one-tick test applies to the effective interval:
>   - a buy is unfilled if open_S ≥ U\* − τ;
>   - a sell is unfilled if open_S ≤ L\* + τ;
>   - an open outside [L\* − τ, U\* + τ] is an incident with no fill on either side.
>
> The candidate set is only for an **ambiguous base** (share-count actions and dividends, 23.2.4). An ambiguous **regime** is never intersected: it is UNKNOWN, with no opening fill (24.1.3).

**Limit rounding (inferred simulator convention).**
- U(B) = floor_τ(B × (1 + d)) and L(B) = ceil_τ(B × (1 − d)), that is, inward to the tick.
- This is an **inferred simulator convention, not an NSE rule.** NSE/CMTR/62174 says only that the band price is "aligned as per tick size". No official source obtained states the direction.
- The 8 historical at-limit opens (23.2.3) are **consistent with** inward rounding. Eight examples are **not proof of a universal rule**, and Revision 11's wording is corrected accordingly.
- **The decision does not depend on the convention.** If NSE rounded outward instead, the true limit lies at most one tick beyond ours. An open at the true upper limit is then ≥ U\* − τ (buy blocked), and an open at the true lower limit is ≤ L\* + τ (sell blocked). Either convention blocks a genuinely at-limit open. The cost is that a few fillable opens near the limit are also blocked (conservative).

### 24.5 D6: RV versus RV′ reconciled (engine order of operations)

**The inconsistency.** In 23.1 the formula uses RV′ (after the engine's position and exposure limits), but the sentence handed the engine target min(RV, cap_S × p_fill).

**Resolution.**
- The engine still receives RV, not RV′. The limits are applied **inside the unchanged engine**, at its existing step.
- The cap is passed with a half-share margin, so floating-point error cannot remove a share.
- "Affordable" is defined as the engine's own cash loop, not a mathematical maximum.

> **D6, buy side (replaces the two "Buy fill" bullets in 23.1).** At the open of S, in this order. Each step is recorded in the `fill_attempt` record.
>
> **Feasibility layer (outside the engine; it can only reduce or reject):**
> - **F1.** D29-R band test (24.7) and corporate-action status. If either blocks, `Engine._buy` is **not called**, and the reason is recorded.
> - **F2.** cap_S = floor(p × V_T × min(1, r_S)). If cap_S = 0, `Engine._buy` is **not called** (`LIQUIDITY_ZERO_CAP`; RV unchanged; carried).
> - **F3.** The layer hands `Engine._buy` an order with:
>   - **target_value TV = min(RV, (cap_S + ½) × p_fill)**;
>   - allow_add = True, so that a carried remainder may add to a partly filled position. This is the same flag EqualWeight's `rebalance_add` uses;
>   - the engine's cash = ABP (D28).
>
>   The ½-share margin guarantees floor(TV / p_fill) = cap_S whenever the cap binds, even when cap_S × p_fill is not exactly representable in floating point. It can never add a share: floor(cap_S + ½) = cap_S.
>
> **Unchanged `Engine._buy`, in its code order** (src/aura/backtesting/engine.py, lines 280–308):
> - **E1.** No bar → `not_tradable`; not a member → `not_a_member`; last member session → `leaves_index`; held without allow_add → `already_held`.
> - **E2.** room_position = max_position_fraction × prev_equity − held value; room_invested = max_invested_fraction × prev_equity − invested value. If either is ≤ 0 → `position_limit` / `exposure_limit`. **This is where the existing position and exposure constraints are applied.**
> - **E3.** value = min(TV, room_position, room_invested) = min(RV′, (cap_S + ½) × p_fill), where **RV′ = min(RV, room_position, room_invested)**.
> - **E4.** price = p_fill = `ExecutionModel.buy_price(open_S)`.
> - **E5.** q₀ = floor(value / p_fill) = **min(floor(RV′ / p_fill), cap_S)**.
> - **E6.** Costs and the cash loop. cost = cost(q × p_fill), with the day's prior traded value for that security. While q > 0 and q × p_fill + cost > ABP: q ← min(q − 1, floor((ABP − cost(q)) / p_fill)), and the cost is recomputed.
> - **E7.** If q ≤ 0: `insufficient_cash` if q₀ > 0, otherwise `below_one_share`.
>
> **Resulting fill: q = CashLoop_ABP( min(floor(RV′ / p_fill), cap_S) ).**
> - This replaces "min(floor(RV′ / p_fill), cap_S, A)".
> - "A" is now defined as **the result of the engine's cash loop**, not the largest affordable quantity.
> - Costs are not linear (brokerage minimum and cap, statutory rounding). When the requested value far exceeds ABP, the loop can stop **below** the largest affordable quantity. Example: ABP ₹1,000, price ₹10, cost 10% of value, q₀ = 200 → the loop gives 80, while 90 is affordable.
> - The forward system keeps the engine's result unchanged, preserving the existing execution and rounding (D3). It records A_max (the largest q with q × p_fill + cost(q × p_fill) ≤ ABP) for audit only.
>
> **After the fill:** RV ← RV − q × p_fill, and cash ← ABP-basis cash − q × p_fill − cost(q × p_fill). The binding constraint is recorded as one of `REQUESTED` (RV), `LIQUIDITY` (cap_S), `ENGINE_LIMIT` (room_position or room_invested), `CASH` (the loop reduced q) or a rejection reason.
>
> **Several buys in one batch** run in the engine's order. Each sees the cash, invested value and positions left by the fills before it, exactly as in the backtest.
>
> The sell side is unchanged from 23.1.

**Required test T-D6-ORDER (synthetic data only; must pass before the start).** Every case asserts:
- the quantity;
- the rejection reason;
- the binding constraint;
- cash after = ABP − q × p_fill − cost;
- RV after;
- that the forward result equals a direct call of the unchanged `Engine._buy` with the same TV.

| Case | Set-up | Expected |
|---|---|---|
| a. RV binds | RV = ₹10,000, p_fill = ₹101, cap 500, ample cash and room | q = 99 (floor 99.0099); `REQUESTED` |
| b. Cap binds at an exact multiple | cap_S = 37, open ₹1,002.14, s = 10 bps (the engine default), so p_fill = 1,002.14 × 1.001. In IEEE double arithmetic floor(37 × p_fill / p_fill) = 36 (checked in this pass) | q = 37, not 36; `LIQUIDITY`. The same case with TV = cap × p_fill (no margin) documents the failure the margin prevents |
| c. Position limit binds | RV > room_position | q = floor(room_position / p_fill); `ENGINE_LIMIT`; engine note "reduced … by limits"; remainder carried |
| d. Exposure limit exhausted | room_invested ≤ 0 | `exposure_limit`; RV unchanged; carried |
| e. Cash with charges | ABP = q₀ × p_fill + cost(q₀ × p_fill) − ₹0.01 | q = q₀ − 1; `CASH`; charges recomputed on q |
| f. Cash-loop undershoot | Value ≫ ABP with proportional costs (the example above) | Engine's q (80) accepted; A_max (90) recorded; equality with the direct engine call |
| g. Brokerage minimum | One share affordable before charges, but not after | `insufficient_cash` (q₀ > 0) |
| h. Below one share | RV′ < p_fill | `below_one_share`; carried (23.1) |
| i. Zero cap | cap_S = 0 | Engine **not called**; `LIQUIDITY_ZERO_CAP`; RV unchanged |
| j. Band block | D29-R blocks | Engine **not called**; RV unchanged |
| k. Carried remainder on a held position | Partly filled earlier | allow_add = True is set by the layer. A negative control without it yields `already_held` |
| l. Two buys in one batch | The second buy's ABP and room_invested are reduced by the first | Matches the engine's sequential result |
| m. Property test | Randomised (RV, cap, p_fill, ABP, room, cost schedules) | q = CashLoop(min(floor(RV′ / p_fill), cap_S)) and equals the direct engine call in every draw |

### 24.6 Data coverage reconciled

| Quantity | Value | Derivation |
|---|---|---|
| Price sessions (Phase 1, `eod_prices_raw` in `aura_real`) | **972** distinct trade dates, **2023-01-02 → 2026-12-03** | Query: `count(distinct trade_date)` = 972. They include 7 weekend sessions: 2023-11-12, 2024-01-20, 2024-03-02, 2024-05-18, 2025-02-01, 2026-02-01, 2026-11-08 |
| Membership sessions | The **same 972 dates** (set equality checked) | `members_by_date.csv` (SHA-256 `f4132470…f59a`) |
| Member-sessions | **48,737** = 972 × 50 + **137** | 835 sessions with 50 members and **137 sessions with 51**. The 51st is a demerged entity carried in the index alongside its parent: JIOFIN (34 sessions, 2023-07-20 → 2023-09-06), ITCHOTELS (26, 2025-01-06 → 2025-02-07), TMCV (22, 2025-10-14 → 2025-11-14) and KWIL (55, 2025-12-05 → 2026-02-23) |
| Member-sessions with a price row | **48,631** (48,603 EQ + 28 BE) | The other **106** are pre-listing sessions of those four entities (no trading; D25 PRE_LISTING) |
| Band-change files | **973** = 972 price sessions − 1 (13 May 2024, HTTP 404) + 2 (4 and 7 Dec 2026) | 4 Dec 2026 and 7 Dec 2026 have **no price data** in `aura_real` (ingestion ends 2026-12-03). They are used only to carry the state from 3 Dec to the anchor, which is the 7 Dec state |

**Dates covered by each kind of evidence:**

| Date range | Price data | Band-change file | Regime evidence |
|---|---|---|---|
| 2023-01-02 → 2026-12-03, all 972 sessions except 2024-05-13 | Yes | Yes (971 files) | Dated files (HDFC by category, 24.2) |
| 2024-05-13 | Yes | **No (404)** | Inferred: No Band in both neighbouring files. Not direct evidence |
| 2026-12-04 and 2026-12-07 | **No** | Yes (2 files) | Bridge to the anchor only |
| 2026-12-08 | No (future) | Yes (published 7 Dec 2026, 18:18 IST) | Tonight's cross-check (24.1.1) only |

**Pre-open availability.** For 968 of the 972 price sessions the available evidence (current `Last-Modified`) is consistent with publication on the previous session's evening. It is **not established** for 05022024, 06022024 and 30102026 (re-uploaded after the session), and there is no file for 13052024. 02012023 is consistent but not classified (24.1.2).

### 24.7 Complete D29-R wording (Revision 12; replaces 23.2.7)

**[Revision 14: steps 3–5 superseded by 25.3. Consolidated rule and CONDITIONAL APPROVAL (paper-trading simulation design only) in 26.3.]**

> **D29-R (PROPOSED).** For each order to fill at the open of session S (T = the previous session):
> 1. **Evidence and timing (D29-T, 24.1.3).** The change file dated S and the sec_list published after T's close are fetched by T's run, validated, hashed and anchored in T's record before 08:45 IST on S. Only that evidence and S's official open are used. If either is missing or invalid, there is no opening fill at S (`BAND_EVIDENCE_UNAVAILABLE`). A replacement after the cut-off raises an incident and never changes the S execution retroactively.
> 2. **Regime.** For index members, No Band → dynamic, with the start-of-day range d = 10% of the base (SEBI Master Circular ch. 1 para 2.5.2, consolidating CIR/MRD/DP/34/2012 as amended by CIR/MRD/DP/25/2013; categories 2.5.2.1–2.5.2.4; start-of-day value illustrated in NSE/FAOP/64995). A number → fixed band of that percentage (this includes special sessions such as NSE/MSD/60677 and 61893). UNKNOWN → no opening fill. The regime is never inferred from index membership in the forward evaluation: membership is a cross-check only, and a member whose files show a band inconsistent with SEBI 2.5.2 without an announcing circular raises an incident.
> 3. **Base** B per 23.2.4. An ambiguous base is resolved by the **interval intersection** of 24.4 (L\* = max L, U\* = min U; empty → reject). Unverified corporate actions, rights, demergers and listing days → no opening fill.
> 4. **Tick** τ from NSE's security file for S, cross-checked against the circular slab table (NSE/CMTR/62174, 67133). If they disagree, the larger tick is taken.
> 5. **Limits** U(B) = floor_τ(B(1 + d)) and L(B) = ceil_τ(B(1 − d)). Inward rounding is an **inferred simulator convention**, not an NSE rule (24.4).
> 6. **Test:**
>    - a buy is unfilled if open ≥ U\* − τ;
>    - a sell is unfilled if open ≤ L\* + τ;
>    - an open outside [L\* − τ, U\* + τ] is an incident with no fill.
> 7. **Never used for the opening decision:** the session's high, low, close, volume and `bh`. `bh` is audit only.
> 8. **Intraday flexing or sliding** (NSE/FAOP/62241, 63405, 64995) is context only. It needs trades plus a cooling-off, so it cannot change the range before continuous trading starts.
>
> Unfilled orders follow D5 and CA-X. Every decision records:
> - the regime evidence ids and hashes, and the fetch and `Last-Modified` times;
> - each candidate B and its interval, L\*, U\*, τ and its source;
> - the open and the outcome.

### 24.8 Remaining limitations (replaces 23.2.8; superseded by 26.4)

| # | Item | Status |
|---|---|---|
| V1 | Direction of limit rounding | **Inferred simulator convention.** Not an NSE rule. The decision is insensitive to it because of the one-tick margin (24.4) |
| V2 | The exchange's adjusted base on share-count ex-dates; whether dividends adjust the base | **NOT VERIFIED.** Handled by candidate bases and interval intersection |
| V3 | That the dynamic 10% range applies in the **CM** pre-open | Supported by SEBI 18.1.8 and S8. No CM-specific NSE statement obtained |
| V4 | NSE daily security file (tick and base) | **Not obtained; needed before the start (blocker for D29-R step 4)** |
| V5 | 13 May 2024 band-change file | 404. The regime that session is inferred; affects history only |
| V6 | HDFC 2023-01-02 → 2023-07-12 | **Resolved by category** (SEBI 2.5.2.1 and 2.5.2.2; own F&O verified on its first and last sessions). Residual: no dated file names its band. History only |
| V7 | Original SEBI circulars of 2012 and 2013; NSE/FAOP/44482 and 62199 | Not obtained (404). The consolidated master circular was used |
| V8 | Whether the open is the auction price or the first continuous trade | Not distinguishable from the bhavcopy |
| V9 | Opens more than one tick inside a limit on a locked session | Undetectable without post-open data; accepted |
| V10 | Historical pre-open availability of band files | Only current `Last-Modified` exists: 968/972 consistent; 3 re-uploaded after their session (no member rows); 1 missing. Forward relies on the system's own anchored fetch time instead |
| V11 | Whether sec_list is republished with **every** change file | Observed together on 2 occasions (4 and 7 Dec 2026, 3 seconds apart). Not documented by NSE. D29-T requires both and fails closed otherwise |
| V12 | The 20 Jan 2024 special session's circular | Not fetched. The change file shows no member rows; history only |
| V13 | HDFC's own derivatives between 2 Jan and 12 Jul 2023 | Checked on the two end sessions only. Membership alone (2.5.2.2) establishes the category for every session |


## 25. D6 test results and V4 evidence (Revision 13)

Nothing here is in effect. This section responds to the review decision you relayed:
- approve D6's revised execution mechanics once the 13 D6 tests pass, with p = 1% still pending under D18;
- accept D29-T;
- keep D29-R pending until V4 is obtained and verified.

That decision is recorded in the register as **relayed and awaiting your confirmation**. No status has been changed on my own authority.

### 25.1 D6: execution results of T-D6-ORDER cases a–m

**What was run, and what it is not.**
- The forward feasibility layer does not exist; implementation is not authorised.
- The 13 cases were therefore run as a **throwaway design-validation harness in the scratchpad** (`v4scripts/d6_harness.py`, SHA-256 `e66ef8b8…be32ea`). It is not in the repository.
- It calls the **real, unchanged** `aura.backtesting.engine.Engine._buy` (Python 3.13.18) on synthetic data.
- Steps F1–F3 of 24.5 are represented by a 20-line reference function written exactly as the design states them.
- Cases a–e and h–m use the real `CostModel` (Indian delivery charges). Cases f and g use synthetic cost schedules (10% of value; a ₹20 minimum), passed through the engine's existing `costs` argument. The real Zerodha delivery schedule has no brokerage, so it cannot exhibit a minimum.
- No repository file was changed.

Every case asserts:
- the quantity, the rejection reason and the binding constraint;
- cash after = ABP − q × p_fill − cost, and RV after = RV − q × p_fill;
- equality with an independent restatement of q = CashLoop_ABP(min(floor(RV′ / p_fill), cap_S));
- equality with a direct engine call using the same TV.

| Case | Set-up | Result | Outcome |
|---|---|---|---|
| a. RV binds | RV ₹10,000, p_fill ₹101, cap 500 | q = 99; `REQUESTED`; RV after ₹1.00 | **PASS** |
| b. Cap binds, ½-share margin | cap 37, open ₹1,002.14, s = 10 bps (p_fill 1,003.14214) | q = 37; `LIQUIDITY` | **PASS** |
| b′. Control without the margin | TV = 37 × p_fill | Engine gives **36**: floor(37 × p / p) = 36 in IEEE doubles. This is the defect the margin prevents | **PASS** (defect reproduced) |
| c. Position limit binds | prev equity ₹1,00,000, 10% limit, RV ₹50,000, p ₹100 | q = 100; `ENGINE_LIMIT`; RV after ₹40,000 (carried) | **PASS** |
| d. Exposure limit exhausted | 60% already invested | `exposure_limit`; RV and cash unchanged | **PASS** |
| e. Cash binds with real charges | q₀ = 40 (the cap), p_fill ₹250.25, ABP = 40 × p + cost(40 × p) − ₹0.01 | q = 39; `CASH`; charges recomputed on 39 shares | **PASS** |
| e2. Real-charge cash-loop undershoot | Same ABP, but q₀ = 1,000 | Engine q = **38**, largest affordable A_max = **39**. Engine result kept, A_max recorded | **PASS** |
| f. Cash-loop undershoot, synthetic | ABP ₹1,000, p ₹10, cost 10%, RV ₹2,000 | q = 80; A_max = 90 recorded | **PASS** |
| g. Brokerage minimum | ₹20 minimum, ABP ₹110, p ₹100 | `insufficient_cash` | **PASS** |
| h. Below one share | RV′ ₹99 < p ₹100 | `below_one_share`; carried | **PASS** |
| i. Zero cap | cap_S = 0 | Engine **not called**; `LIQUIDITY_ZERO_CAP`; RV unchanged | **PASS** |
| j. Band block | D29-R blocks | Engine **not called**; RV unchanged | **PASS** |
| k. Carried remainder on a held position | 20 shares held, RV ₹3,000 | q = 30 with allow_add set by the layer. Control without it: `already_held` | **PASS** |
| l. Two buys in one batch | Equity ₹10,000; first buy 10 shares | Second buy sees cash ₹8,998.81 and ₹1,000 invested; q = 20, as expected | **PASS** |
| m. Property test | 3,000 random draws: open ₹5–30,000; slippage 0–25 bps; three cost schedules; random limits, ABP, RV and caps (30% forced to bind) | **0 mismatches** between the layer, the formula and the direct engine call; cash identity and non-negative cash hold in every draw | **PASS** |

**Totals: 13 of 13 cases pass, and 20 of 20 checks including the controls.** The output is in `v4scripts/d6_results.txt` (SHA-256 `70aadcbd…bdac7`).

**One correction found while running them.** My first version of case e failed, but the fault was the set-up, not the design: I had left the cap at 1,000, so q₀ was not 40. That failure exposed case e2: with the **real** Indian charge schedule, the engine's cash loop can stop one share below the largest affordable quantity. Section 24.5 had shown this only with a synthetic 10% schedule.

A separate sweep measured how often it happens. Real charges, 10 bps slippage, 3,776 draws where cash binds: the engine is below A_max in **2.0%** of draws, by at most **2 shares** (median ₹907, maximum ₹9,556 of value at prices of ₹50–10,000). The engine's result is kept (D3: preserve existing rounding), and A_max is recorded in every `fill_attempt` record.

**Limits of this evidence:**
- **Not the final suite.** This harness is not the T-D6-ORDER suite that must exist in the repository before the start. That suite is written during implementation, against the real feasibility layer, and must reproduce these results.
- **Partly by construction.** The property test's "independent restatement" re-implements the engine's cash loop as the design specifies it. So its equality with the engine confirms the design's description of the engine, not some independent ideal. The non-trivial part is the ½-share margin and the limit order, which the random caps and limits exercise.

### 25.2 V4: NSE daily security file obtained and verified

**The file.** `https://nsearchives.nseindia.com/content/cm/NSE_CM_security_DDMMYYYY.csv.gz`
- Public, gzip CSV with 120 columns and about 38,700 rows.
- Archived from **2024-02-05** onward. Every earlier session date tried, 1 Jan → 2 Feb 2024, returned 404.
- Fields used:
  - `TckrSymb`, `SctySrs`, `ISIN`;
  - **`BidIntrvl`**: the tick in paise, so 5 = ₹0.05;
  - **`PricRg`**: the exchange's price range, written `lower-upper`.
- `TickSz` is empty in every row. `PreOpnAllwdFlg` is empty.

**Coverage.** All **704** files from 2024-02-05 to 2026-12-07 were downloaded (704/704 HTTP 200; manifest SHA-256 `fb062b88…e689ea`). Each was hashed and reduced to member rows; the raw files were deleted for space.
- They cover **35,153** member-sessions for sessions 2024-02-06 → 2026-12-07.
- 85 have no row: pre-listing sessions of JIOFIN, ITCHOTELS, TMCV and KWIL.
- 20 have no close on D: listing days.
- **35,048** are testable against official closes.

**Which session a file applies to (different from the band-change file).** A security file dated D is **built from D's close and applies to the next session N**:
- its range is centred on D's official close, reproduced exactly in 33,885 cases (below);
- its `Last-Modified` falls on D's evening, after the close and before N's open, in **702 of 704** files (median 19:22 IST, 95th percentile 21:00, maximum 23:27).

The two exceptions are 05022024 and 06022024, both last modified on 7 Feb 2024 at 19:50 IST: re-uploaded, on the same dates as the re-uploaded band-change files.

So for session S: the band-change file is **dated S**, and the security file is **dated T**. Both are published on T's evening.

**Reproducing every range from D's official close** (base = D's close; d = 10%, or 5% on 2 Mar and 18 May 2024):

| Explanation | Member-sessions |
|---|---|
| Exact under the rule then in force (below) | **33,885** |
| Dividend ex-date: the base is the close **minus the dividend**, for example CIPLA 2024-08-02 at 1,546.20 − 13.00 = 1,533.20 | 224 |
| Bonus or split ex-date: the base is the close ÷ r, aligned to the tick. BAJFINANCE 2025-06-16: 9,331.00 ÷ 10 = 933.10, and the exchange used **933.50**, one of the two candidate bases in 23.2.4 | 11 |
| Rights ex-date: the base is adjusted (ADANIENT 2025-11-17, TATACONSUM 2024-07-26) | 2 |
| Demerger ex-date: a special wide range (ITC 2025-01-06 72.25–722.40; TATAMOTORS 2025-10-14; HINDUNILVR 2025-12-05) | 3 |
| Tick-review sessions (the first session of a month, and 15 Apr 2025 when the new slabs took effect) where the tick increased: the close is first **rounded up to the new tick**, then the range is applied | 39 |
| Unexplained | **0** |

**The exchange's rounding, observed.** Two conventions, with a clean switch:
- **Sessions up to 2025-12-08:** the limit is first truncated to whole paise, then aligned inward to the tick. Upper = floor_τ(floor_paise(B × 1.1)); lower = ceil_τ(floor_paise(B × 0.9)).
  - Example: TCS on 2025-01-02, base 4,112.45, tick 0.05: lower 3,701.20, not 3,701.25.
- **From session 2025-12-09** (file dated 2025-12-08): the limit is aligned inward directly. Upper = floor_τ(B × 1.1); lower = ceil_τ(B × 0.9).
  - Example: COALINDIA on 2026-01-02, base 400.45: lower 360.45.

No circular announcing the change was found. The two conventions give different limits in **3,307** member-sessions: 2,423 before the switch fit only the paise-truncation rule, and 884 after it fit only the direct rule. In each period, the rule then in force fits every case not explained by a corporate action or tick review. Revision 11's "inward rounding" was therefore right only since December 2025, and its eight examples could not have shown this. **This is the strongest reason not to recompute the limits.**

**Opens against the official range.** Of 35,050 member-session opens:
- **0** lay outside the official `PricRg`;
- **5** were exactly at a limit: CIPLA 2024-10-31, ADANIENT and ADANIPORTS 2024-11-21, INDUSINDBK 2025-03-11, TRENT 2025-04-07;
- **0** others were within one tick of a limit.

This is consistent with the published range governing the opening auction (V3), but it is empirical, not a written rule.

**Ticks.** `BidIntrvl` equals the circular slab (NSE/CMTR/62174 from 10 Jun 2024; 67133 from 15 Apr 2025) applied to the **previous month-end close** in **30,831 of 30,831** member-sessions checked. That is the slab rule's own monthly-review basis.

**Special sessions (corroborating 24.3).** The files dated 01032024 (`Last-Modified` 1 Mar 2024, 21:40 IST) and 17052024 (17 May 2024, 20:55 IST) give every member a **5%** range around the previous close, alongside the band-change files and the circulars.

### 25.3 Proposed D29-R amendment: use the exchange's own range

**[Revision 14: adopted within the CONDITIONALLY APPROVED D29-R, 26.3. The verification table below is superseded by 26.4.]**

> **D29-R step 3–5 (Revision 13, PROPOSED; replaces steps 3–5 of 24.7).**
> 1. **Source of limits.** For each order to fill at the open of S, the opening limits are **[L, U] = `PricRg`** of the security's row (matched by ISIN and resolved to `security_id`; series EQ or BE) in `NSE_CM_security_<T>.csv.gz`. This is the file dated **T**, published on T's evening.
>    - It is fetched, hashed and anchored under the same timing rule as D29-T: after T's close and before T's commit; anchored before 08:45 IST on S.
>    - Its `Last-Modified` must be after T's close.
> 2. **Tick.** τ = `BidIntrvl` ÷ 100 from the same row.
> 3. **Test** (unchanged): a buy is unfilled if open_S ≥ U − τ; a sell is unfilled if open_S ≤ L + τ; an open outside [L − τ, U + τ] is an incident with no fill.
> 4. **Cross-checks, never a substitute:**
>    - The band-change file and `sec_list` (D29-T) must agree with the file's width: 10% around the previous close for No Band, b% for fixed bands, allowing for the documented base adjustments.
>    - The recomputation (base, rounding, candidate bases) is retained **only** as a validation. A disagreement raises an incident and leaves that security with no opening fill at S. It never replaces `PricRg`.
>    - On corporate-action ex-dates the file's base is the exchange's adjusted base. Whether the order may trade at all is still governed by D6 and CA-X (unverified action → cap 0).
> 5. **Missing or invalid file** (absent, `Last-Modified` before T's close, bad header, no row for a member, unparsable `PricRg`, `BidIntrvl` ∉ {1, 5, 10, 50, 100, 500}: the slab values; member rows so far show 1, 5, 10, 50 and 100): **no opening fill** for the affected securities at S (`BAND_EVIDENCE_UNAVAILABLE`). The decision is never computed from an assumed range.
> 6. **Replacement after the cut-off:** as D29-T item 6. Incident, no retroactive change.

**Effect on the verification items:**

| # | Item | Status after Revision 13 |
|---|---|---|
| V1 | Rounding of limits | **Resolved for the forward design:** the exchange's own limits are used. Observed: two conventions, switching at 2025-12-09 |
| V2 | Adjusted base on ex-dates; dividends | **Resolved by evidence:** the file applies the adjustment (dividends: close − dividend; bonus or split: close ÷ r, aligned to the tick; rights adjusted; demerger special range) |
| V3 | That the published range governs the CM opening | Empirical support only: 0 of 35,050 opens outside. No CM-specific written statement |
| **V4** | **NSE daily security file** | **OBTAINED AND VERIFIED** (25.2). Remaining: the fields are not documented in an NSE publication I have obtained. `BidIntrvl` as tick in paise and `PricRg` as the operating range are **inferred** from 35,048 exact reproductions and 30,831 slab matches |
| V5, V7, V8, V9, V12, V13 | As 24.8 | Unchanged; history only, or accepted |
| V6 | HDFC | Resolved by category (24.2). Unchanged |
| V10 | Historical pre-open availability | Security files: 702/704 consistent; 2 re-uploaded. Forward relies on the system's own anchored fetch time |
| V11 | sec_list republication | Unchanged. The security file is now the primary source of limits, so V11 affects only the regime cross-check |
| V14 (new) | No NSE notice for the December 2025 rounding change | Not needed if `PricRg` is used. The recomputation cross-check must allow both conventions, by date |
| V15 (new) | Security files before 2024-02-05 | Not archived (404). Affects history only, 2023-01-02 → 2024-02-02 |

**What remains open for D29-R:** your decision on the 25.3 amendment. No data item now blocks it.


## 26. Recorded decisions on D6, D29-T and D29-R (Revision 14)

This section records your decisions of 2026-12-07 on Revision 13. It changes no design content.

Where an earlier section says "pending", "PROPOSED" or "awaiting your approval" for D6, D29-T or D29-R, this section governs. Superseded wording elsewhere is kept and marked.

**No approval is inferred for:**
- any D18 threshold or parameter (including p = 1% and d = 10%);
- D1 (still provisional), D2, D9, D12 or D23;
- any other decision not named in this section.

### 26.1 D6: Liquidity execution — DESIGN APPROVED

> **Status: DESIGN APPROVED — implementation and permanent repository test verification pending.**

**What is approved:**
- the revised execution formula, with RV handed to the engine and RV′ applied inside it: buy = CashLoop_ABP(min(floor(RV′ / p_fill), cap_S)), with TV = min(RV, (cap_S + ½) × p_fill);
- the documented order of operations F1–F3 and E1–E7 (24.5);
- the sell side (23.1).

**Conditions recorded with the approval:**
- The existing execution engine's behaviour is preserved: `Engine._buy` and `Engine._sell` are unchanged, including the cash loop's result, which can be below the largest affordable quantity (25.1).
- **Design-validation evidence (reported, scratchpad only):**
  - 13 cases a–m (20 checks including controls), all passing;
  - 3,000 random comparisons with 0 mismatches;
  - harness SHA-256 `e66ef8b8…be32ea`, output `70aadcbd…bdac7` (25.1).
- **This is not a permanent repository test.**
  - The harness lives outside the repository, uses a reference model of steps F1–F3, and partly restates the engine's own cash loop (25.1).
  - The permanent T-D6-ORDER suite, against the real feasibility layer, is a **prerequisite before implementation can be considered verified**. It does not exist.
- **p = 1% remains UNAPPROVED (D18).** The participation threshold is unchanged.
- **The liquidity layer is not implemented.**

**Superseded wording:**
- The D6 status lines "pending your approval" in 22.2 and 23.1 are superseded by this section.
- The two "Buy fill" bullets of 23.1 remain superseded by 24.5.

### 26.2 D29-T: File timing — ACCEPTED

> **Status: ACCEPTED** (24.1.3, unchanged).

**Retained explicitly:**
- **The file dated D governs session D.** The band-change file dated D governs session D, and the `sec_list` published after T's close describes S.
- **Anchored fetch before the cut-off.** The evidence for S is fetched by T's run after T's close, hashed, and anchored in T's record before 08:45 IST on S (commit deadline 08:30 IST). Only that evidence and S's official open are used.
- **Fail closed** for missing, invalid or late-replaced files:
  - missing or invalid → no opening fill on either side at S (`BAND_EVIDENCE_UNAVAILABLE`);
  - replaced after the cut-off → `BAND_FILE_REPLACED` incident, with no retroactive change.
- **Historical HTTP `Last-Modified` timestamps are not proof of original publication time.** They are the server's current modification time. Forward availability is proved only by the system's own anchored fetch time.

**The two security-file publication exceptions (Revision 13, 25.2).** The security file is used under D29-R (26.3), and the same timing discipline applies to it. A file dated D describes session N, the next session.

| File | Affected session | Publication evidence | Would the forward rule have rejected that session? |
|---|---|---|---|
| `NSE_CM_security_05022024.csv.gz` (SHA-256 `2cf7ff62…3b116a`) | **Tue 6 Feb 2024** | HTTP `Last-Modified` **Wed 07 Feb 2024 14:20:02 GMT (19:50:02 IST)**. That is after session 6 Feb closed, and a day after the 08:45 IST 6 Feb cut-off. No other evidence of an earlier publication was obtained | **Yes, if this timestamp is the first public availability:** no file would exist at the cut-off, so no opening fill on 6 Feb (`BAND_EVIDENCE_UNAVAILABLE`). **If an earlier version had been published and later replaced,** the run would have used that version and raised `BAND_FILE_REPLACED` with no retroactive change. **Which of the two happened cannot be determined** from historical evidence |
| `NSE_CM_security_06022024.csv.gz` (SHA-256 `3861f45b…13a3f2`) | **Wed 7 Feb 2024** | HTTP `Last-Modified` **Wed 07 Feb 2024 14:20:02 GMT (19:50:02 IST)**. That is after session 7 Feb closed (the 7 Feb cut-off was 08:45 IST that morning) | Same: **yes if first availability; replacement incident otherwise; undeterminable** |

**Context, as an observation only:**
- The file dated 07022024 (for session 8 Feb) carries the **identical** timestamp, 14:20:02 GMT. That is on time for its own session.
- 5 Feb 2024 is the first date the public archive serves; every earlier date returns 404.
- The three identical timestamps are consistent with a batch upload when the archive began. That is an inference, not evidence.
- The band-change files for the same sessions (05022024, 06022024) also carry timestamps after their own sessions (6 Feb 2024 20:56 and 21:20 IST; 24.1.2).

**Impact:** history only. These two sessions fall before any forward evaluation. Neither changes the forward rule. The other 702 security files have `Last-Modified` between D's close and N's open.

### 26.3 D29-R: Opening-fill price limits — CONDITIONALLY APPROVED

> **Status: CONDITIONALLY APPROVED for paper-trading simulation design only. NOT approved for live trading or broker execution.**

**The approved rule, consolidated** (24.7 steps 1, 2, 6, 7 and 8, with steps 3–5 replaced by 25.3):
1. **Evidence and timing (D29-T):**
   - the band-change file dated S and the `sec_list` published after T's close give the regime;
   - **`NSE_CM_security_<T>.csv.gz`** gives the limits.
   All are fetched after T's close, validated, hashed and anchored in T's record before 08:45 IST on S.
2. **Regime cross-check:** No Band → dynamic (SEBI master circular ch. 1 para 2.5.2); a number → fixed band; UNKNOWN → no opening fill. Never inferred from index membership.
3. **Limits [L, U] = `PricRg`** of the security's row (matched by ISIN, resolved to `security_id`, series EQ or BE). **Tick τ = `BidIntrvl` ÷ 100.**
4. **Test:**
   - a buy is unfilled if open_S ≥ U − τ;
   - a sell is unfilled if open_S ≤ L + τ;
   - an open outside [L − τ, U + τ] is an incident with no fill.
5. **Cross-checks only, never a substitute:**
   - the recomputation from the previous close (23.2.4–23.2.5, 24.4), allowing both observed rounding conventions by date (25.2);
   - the regime width;
   - the documented corporate-action base adjustments.
   A disagreement → incident and no opening fill for that security.
6. **Fail closed** if the security file is **missing, invalid, stale or inconsistent**: absent; `Last-Modified` before T's close; bad header; no row for a member; unparsable `PricRg`; `BidIntrvl` outside the slab values; or a failed cross-check. Then there is no opening fill for the affected securities at S, and an assumed range is never used. A replacement after the cut-off → incident, with no retroactive change.
7. **Never used for the opening decision:** the session's high, low, close, volume or `bh` (`bh` is audit only).
8. **Intraday flexing** is context only.
9. **Corporate actions:** whether an order may trade on an ex-date is still governed by D6 and CA-X (unverified action → cap 0).

**Conditions recorded with the approval:**
- **Field definitions not independently confirmed.**
  - The meanings of `PricRg` (the operating price range for the next session) and `BidIntrvl` (the tick in paise) are **inferred**, not taken from an NSE field specification. The inference rests on 35,048 member-sessions reproduced or explained and 30,831 slab matches (25.2).
  - **No NSE field specification for the security file has been obtained.**
- **Nature of the official opening price is uncertain.** It is not established whether the bhavcopy open of a given session is the pre-open call-auction equilibrium price or the first continuous-market trade (V8). The simulation assumes a fill at the official open with slippage. That is a modelling assumption, **not** a statement about NSE's opening-auction execution.
- **Fail-closed behaviour is retained** as in item 6.
- **All remaining limitations and evidence references are preserved** (26.4; register, D29 evidence register).
- **Not fully verified, and not an official confirmation.** The design is **not** described as fully verified. Nothing in it is an official confirmation of how NSE executes the opening auction.
- **Scope:** paper-trading simulation design only. **No live trading, no broker execution and no broker connection** is approved.
- **No D18 parameter is approved.** d = 10% is used only in the recomputation cross-check and stays unapproved.

**Superseded wording (kept, marked):**
- The `bh`-based rules 2–4 of 4.2 (Revision 10 marker).
- D29-R in 22.3, 23.2.7 and 24.7 steps 3–5.
- The "inward rounding" convention as a source of limits (23.2.5, 24.4), now a cross-check only.
- The V-lists of 23.2.8 and 24.8 (superseded by 25.3 and 26.4).

### 26.4 Remaining limitations (consolidated; supersedes the tables in 24.8 and 25.3)

| # | Item | Status |
|---|---|---|
| V1 | Exchange rounding of limits | Not needed for the forward rule (the exchange's `PricRg` is used). Observed: paise truncation then tick alignment up to session 2025-12-08; direct inward alignment from 2025-12-09. No NSE notice found (V14) |
| V2 | Adjusted base on ex-dates | Applied by the exchange in `PricRg` (dividends, bonus or split, rights, demerger special range). Observed, not documented |
| V3 | That `PricRg` governs the CM opening | Empirical only: 0 of 35,050 opens outside. No written CM statement |
| V4 | NSE security file | **Obtained and verified empirically**. **Field definitions unconfirmed by an NSE specification** (condition of 26.3) |
| V5 | 13 May 2024 band-change file | 404. History only |
| V6 | HDFC 2023 | Dynamic by SEBI category; no dated file names its band. History only |
| V7 | Original SEBI circulars of 2012 and 2013; NSE/FAOP/44482 and 62199 | Not obtained. The consolidated master circular was used |
| V8 | Opening price: auction result or first continuous trade | **Unresolved** (condition of 26.3) |
| V9 | Opens one tick or more inside a limit on a locked session | Undetectable; accepted |
| V10 | Historical pre-open availability | Band-change files: 968/972 consistent, 3 re-uploaded, 1 missing. Security files: 702/704 consistent, 2 exceptions (26.2). **`Last-Modified` is not proof**; forward relies on anchored fetch times |
| V11 | `sec_list` republished with every change file | Observed twice; not documented. Affects the regime cross-check only |
| V12 | 20 Jan 2024 circular | Not fetched. History only |
| V13 | HDFC derivatives between its end sessions | Not individually checked. History only |
| V14 | No notice for the December 2025 rounding change | The recomputation cross-check must allow both conventions |
| V15 | Security files before 2024-02-05 | Not archived. History only |

### 26.5 Outstanding dependencies for D6 and D29 (nothing here is approved by this section)

- **D6:** the permanent T-D6-ORDER suite (repository) must be written during implementation and pass; p (D18) must be approved separately; then implementation.
- **D29-R:** an NSE field specification for the security file, if one can be obtained (to confirm V4's inferred definitions); the V8 opening-price question; then implementation and its tests. Live or broker use would need a new decision.
- **Implementation** of Phase 8A as a whole is **not authorised**.


## 27. TB8: documentation consistency fix (Revision 14)

A documentation consistency fix only. **No decision, approval status, parameter or design rule changed.**

The controlling rules are:
- D29-T (24.1.3; accepted, 26.2);
- D29-R (26.3; conditionally approved for paper-trading simulation design only).

**Correction to 6.5 (C4).** The two band rows are replaced by four:
1. **Band regime evidence for execution at S:** `eq_band_changes_<S>` (dated S) and the `sec_list` published after T's close. Both must be validated, hashed and anchored in T's record before 08:45 IST on S. If either is missing, invalid or unavailable by the cut-off, there is no opening fill on either side at S.
2. **Opening-limit evidence:** `NSE_CM_security_<T>`. It fails closed the same way.
3. **Late replacement:** incident `BAND_FILE_REPLACED`. The execution decision at S is never re-evaluated.
4. **`bh<S>`:** audit only, never a prerequisite for execution.

The superseded rows are kept below the table, with the reasons.

**Consistency sweep.** The terms searched were `bh`, `eq_band_changes`, `sec_list`, C4, opening fill, price band and pre-trade evidence.

| Location | Conflict | Handling |
|---|---|---|
| 1 (data sources), note on NIFTY 50 | "dynamic bands … NSE does not publish as a daily file" | Marked: the security file publishes `PricRg` |
| 2, `bands.py` row | Post-session band status as an input | Marked: the files for S per D29-T and D29-R; `bh` audit only |
| 4.1 | `eq_band_changes_<T>` for T+1; post-session row | Marked: `eq_band_changes_<S>`; post-session row audit only |
| 4.2 | Rules 1–4 (`PREV_CL_PR` limit; `bh`-based rules) | Marked superseded by D29-R and D29-T. The Revision 10 marker is retained |
| 4.3 staleness | "`Last-Modified` before the close of T−1"; missing `bh` → unfilled | Marked: after T's close; anchored before 08:45 on S; `bh` has no effect |
| **6.5 (C4)** | `eq_band_changes_<T>`; buy-only block; `bh` as an execution prerequisite | **Corrected** (above) |
| 10, test plan "Price bands" and "Stale data" | `bh` tests; T−1 staleness | Marked, with the required replacement test content |
| 12, blocker B8 | "approximated from post-session `bh`" | Marked |
| 14, E1 | Inputs "dated ≤ T" | Note: the S-dated change file is published on T's evening and anchored before S's open |
| 14, E3 | The `bh<T+1>` band rule | Marked withdrawn |
| 21.1, flagged point | E3 look-ahead | Marked resolved |
| 22.3, row a | "no buys committed (C4)" | Marker updated to point to 26.2 and 26.3 |
| 22.3 analysis table, 23.2, 24.x, 25.x | Historical analysis or earlier proposals | Already marked superseded (Revisions 11–14); left unchanged |
| Register, CA-X failure causes | "`bh` L, or a locked session (section 4.2)" → `BAND_BLOCKED` | Marked superseded; replacement row added (D29-R) |
| Register, CA-X failure causes | "Band evidence missing or stale: section 4.3", code `UNFILLED_BAND_EVIDENCE_UNAVAILABLE` | Pointer updated to D29-T and D29-R; reason code aligned to `BAND_EVIDENCE_UNAVAILABLE` (the old code is noted) |
| Register, D8 control table, C4 | "Inputs dated T and published by 06:30 IST" | Note added on the S-dated execution evidence and the 08:45 anchor |

**Reason code.** The pre-TB8 code `UNFILLED_BAND_EVIDENCE_UNAVAILABLE` (4.2, 4.3, the old 6.5 rows) and D29-T's `BAND_EVIDENCE_UNAVAILABLE` name the same outcome. `BAND_EVIDENCE_UNAVAILABLE` is the controlling name. This is a naming alignment, not a rule change.

**Not changed:** statements that describe the files themselves (section 1's source table), historical evidence (23.2.3, 24.1–24.3, 25.2) and approved or recorded decision text.

## 28. Revision 15: D11, D18 and G4 classification, and final consistency audit corrections

Documentation only. No decision, approval status or value changed. No D18 value is approved.

### 28.1 Your classification decisions (Revision 15, 2026-12-07)

> **D11:** "Classify the following under D11: R1: Operational VOID threshold. R2: COMPROMISED threshold. R3: 13-VOID warning." They keep their exact definitions and values, remain unapproved pending your approval of D11 rules R1–R4, and are not activated. D11 retains its approval status.
>
> **D18:** "Classify these two proposed parameters under D18: 50% bhavcopy row-count test. 5-session classification-snapshot staleness." Both are proposed, unapproved and inactive. p = 1% and d = 10% stay in D18, unapproved.
>
> **G4:** "The 20-consecutive-session rehearsal belongs under G4, as a paper-trading entry criterion." The requirement of zero unexplained incidents is preserved.

The same classification was relayed earlier from an external review and applied in an uncommitted draft. That draft is folded into this revision; your decisions above are the controlling record. They classify items and approve no value.

### 28.2 Authoritative D11, D18 and G4 classification (controlling; supersedes every earlier enumeration)

**Authoritative D11, D18 and G4 classification (Revision 15).** This block is identical in the design document (section 28.2) and the decision register (Part 4). Every other list points here. No value is approved or activated, and no PRODUCTION profile exists or is created.

**D11: validity and integrity rules.** D11 itself keeps its status, APPROVED (500 valid / 525 scheduled). Rules R1–R4 are PENDING USER APPROVAL and inactive. Definitions and values are unchanged (design 18.3):
- cumulative denominator;
- R1, operational VOID threshold: R1 review (> 5% with ≥ 3 operational VOIDs, or 3 consecutive VOIDs);
- R2, COMPROMISED threshold: R2 COMPROMISED (> 10% with ≥ 10), irreversible;
- R3, 13-VOID warning: R3 warning at 13 VOIDs;
- R4 INCOMPLETE.

R1, R2 and R3 are **not** D18 parameters.

**D18: operational parameters and thresholds.** Every item is proposed, NOT APPROVED and INACTIVE.

| # | Area | Parameter |
|---|---|---|
| 1 | Liquidity cap (D6) | p = 1% liquidity participation |
| 2 | Opening limits (D29-R) | d = 10% dynamic range, used only as a cross-check (D29-R recomputation) |
| 3 | Classification-group cap (C1) | κ = 25% |
| 4 | Classification snapshot (C1) | 5-session classification-snapshot staleness: buys blocked when the snapshot is older than 5 sessions |
| 5 | Weekly loss (C2) | λ = 4% |
| 6 | Drawdown (C3) | θ = 15% |
| 7 | Drawdown recovery (C3) | θ_recover = θ − 5 pp |
| 8 | Run timing (C4) | 06:30 IST retry cut-off |
| 9 | Clock (C4) | 1 s clock offset |
| 10 | Bhavcopy completeness (C4) | 50% bhavcopy row-count test: row count < 50% of the trailing-20-session median → VOID |
| 11 | Price coverage (C4, D25) | X = 3 missing members → VOID |
| 12 | Price coverage (C4, D25) | Y = 5 explained gaps → review |
| 13 | Dividends | 30-day dividend alert |

Drill values are never proposals.

**G4: paper-trading entry criterion (not D18).** Rehearsal on the host for 20 consecutive scheduled sessions with zero unexplained incidents, plus restore, crash and duplicate drills. It is a prerequisite for paper trading, not a production trading threshold. The 20-session length is proposed and not approved.

**Outside D11, D18 and G4 (unchanged):** the 08:30 IST commit and 08:45 IST anchor deadlines (D29-T, D13); K = 5 carry-over sessions (D5); the D22 20-session review.

### 28.3 Corrections made

| # | Location | Change |
|---|---|---|
| A1 | 11, task T5 | The rows citing the section 4 rules and the "No Band" failure condition are marked [SUPERSEDED]; replacement rows cite D29-T, D29-R and D6 |
| A2 | 10 and 11 | Test row "Liquidity execution (D6)" with T-D6-ORDER (`test_forward_liquidity.py`) added; T5 covers the D6 layer and its tests |
| A3 | 19.4 | D3 and D6 rows marked as no longer awaiting approval; D29 status and D29-R conditions added; D11 and D18 pointers |
| A4 | 13 | D6 row: p = 1% is not approved, it is D18, and D6's current status is DESIGN APPROVED; D29 row added; D11 and D18 pointers |
| A1 (label) | 11, task T5 | The `bh`-era "approximation label on every decision" is superseded. The only label kept is D29-R's opening-price modelling assumption (26.3, V8) |
| A2 (TB1) | 10 and 11 | The permanent T-D6-ORDER suite (all 13 cases a–m and the property test) is TB1, a prerequisite. The scratchpad harness (25.1) is design-validation evidence only |
| A3 (D29) | 19.4 | An "already decided" list gives D3, D6, D29-T and D29-R their current statuses, with D29-R's exact scope |
| D11/D18/G4 | 18.5 item 5; 20 (F4); 15 (G4); 13; 19.4; register D11 and D18 rows, Part 4 and final classification item 4 | Pointers to the single authoritative block (28.2, identical to register Part 4) |

Historical wording was kept and marked, not deleted.

---

## 29. Revision 16: approved decisions recorded, D5/D24 clarification, corrections DC1–DC13

This section is documentation only, done under your authorisation of 2026-12-08. It records decisions you have already made, and it corrects the documents. **It makes no new decision on your behalf.**
- Dates are the dates (UTC) of your messages.
- No signature or approval-record identifier is created. D23 records are written later, on the host.
- Your verbatim texts are in the register under "Recorded user decisions".

### 29.1 Status of each decision you have approved

| ID | Status | Scope, conditions and dependencies |
|---|---|---|
| D3 | APPROVED (2026-12-07; unchanged) | `EqualWeight(0.60, b = 0.20)`, relative band, monthly, floor rounding, residual cash, no redistribution; existing execution and rounding preserved |
| D4 | **APPROVED** (2026-12-07) | Ex-date receivable; cash at the close of the evidenced payment date; pending indefinitely without evidence (17.1). **Outstanding:** D28 (pending; not approved by this) and the manual dividend-filing evidence procedure |
| D5 | **APPROVED** (2026-12-07), **K = 5** | Carry-over up to 5 sessions at the original target. **Clarification (2026-12-08):** CA exits and **index-leaver exits** are exempt from the expiry (29.2) |
| D26 | **APPROVED** (2026-12-07, with D5) | A new decision supersedes a carried order (`SUPERSEDED`); never two live orders for one security |
| D6 | DESIGN APPROVED (2026-12-07; unchanged) | Implementation and permanent repository tests (T-D6-ORDER, TB1) pending; **p = 1% UNAPPROVED (D18)** |
| D7 | **APPROVED** (2026-12-07) | ATR stop and 0.5% per-trade risk do not act on the paper portfolio |
| D8 | **APPROVED** (2026-12-07) | C1–C5 specifications, their mandatory status before the official start, and the L1/L2/L3 testing and activation layers (SCENARIO is part of L2; 17.6). **No D18 value approved or activated.** Dependencies restrict completion, not the approval: D21 (approved), D24 (approved), D25 (pending; **[Revision 17: core APPROVED 2026-12-08; BE-series exits pending]**), D9 methodology (pending), D10 refinement (pending) |
| D21 | **APPROVED, option (b) with the integrity override** (2026-12-08) | Four clarifications written in (17.7). The list of reason codes (D21-RC) is **pending**, with no entries. **CA-X is not approved** |
| D24 | **APPROVED** (2026-12-08) | T+1 universe as known at T's cut-off; missing constituent file → VOID; six clarifications; genesis seeding and verification; forward-only late discovery; leaver rules 1–4 (17.3) |
| D27 | **APPROVED** (2026-12-07) | Floor to whole shares; residue recorded as unrecognised fractional entitlement |
| D29-T | ACCEPTED (2026-12-07; unchanged) | 26.2 |
| D29-R | CONDITIONALLY APPROVED for paper-trading simulation design only; NOT live trading or broker execution (2026-12-07; unchanged) | Conditions in 26.3; d = 10% unapproved (cross-check only) |
| D1 | APPROVED provisionally (unchanged) | ₹1,00,000; final confirmation at freeze |
| D9 | Source APPROVED provisionally; methodology PROPOSED (unchanged) | C1 stays inactive until the methodology is approved (TB4) |
| D10 | APPROVED behaviour (unchanged) | Refinement and F2 PENDING |
| D11 | APPROVED (500 valid / 525 scheduled; unchanged) | R1–R4 PENDING |
| D13 / D17 | APPROVED (unchanged) | Execution BLOCKED (host) |

### 29.2 D5 and D24: index-leaver exits (consolidated)

| Situation | Rule |
|---|---|
| Removal known before the previous session's cut-off | Sell at the **open of the last member session** (rule 1). This is the same timing as the existing engine's `leaves_index`; the engine is unchanged |
| Announcement learned late, before the effective date | Sell at the **first feasible open after discovery** (rule 2) |
| Discovered after the effective date | `MEMBERSHIP_LATE`; earlier decisions stand; sell at the **first feasible open after discovery** (rule 3) |
| Exit fails: missing price, band limit, liquidity | Retried at every open under the applicable exit rules until feasible (rule 4). **Exempt from the K = 5 expiry** (D5 clarification). A partial fill's remainder is retried (D6) |
| CA exits | Keep their existing K = 5 exemption (CA-X; D5) |

**What the exemption does not change.** It removes only the expiry. All of the following still apply to every attempt:
- valid T+1 evidence: bhavcopy row, valid open, D29-T/D29-R band evidence with the one-tick test, file hashes;
- D25 commit rules: suspended or pre-listing members are recorded `NOT_TRADABLE` and retried (~~D25 pending~~ **[Revision 17: D25 core APPROVED 2026-12-08. `NOT_TRADABLE` defers a leaver exit and never discards it (18.1, D25-DC3)]**);
- the liquidity cap (D6; p unapproved);
- VOID sessions commit nothing (C4, D11);
- the kill switch: index-leaver exits are **not** covered by the D21 carve-out, so they are cancelled under any kill switch and re-committed by the first decision after release;
- the chain and accounting checks;
- no price substitution.

**Consistency check (D5 versus D24):**
- D24 rule 4 requires retry until feasible, and D5's exemption list now names index-leaver exits, so there is no conflict.
- Rule 1's timing is the D24 T+1 logic applied to a leaver. The decision at the previous session T already knows that T+1 is the last member session, and the sell is committed for that open.
- Rules 2 and 3 use the 17.3 late-discovery rule (forward only).
- Tests: G2-MEM-09 to G2-MEM-12 (section 10). G2-MEM-12 covers retries **past K = 5** and the no-bypass conditions.

**Open point (not decided).** Whether index-leaver exits should also get a kill-switch carve-out like D21's is **not decided**. Today they are cancelled (fail closed). Changing that would need your decision.

### 29.3 D21: consolidated rule

- **Option (b):** CA exits continue only under a **manual** kill switch whose reason code is on the closed non-integrity list (D21-RC; **entries pending, list currently empty**), and only in a **non-VOID** session.
- **Integrity triggers always override.** These are the automatic triggers of 6.6 (accounting, state reconstruction, chain verification, anchor history rewrite), any manual code not on the list, and a missing code. When one fires, committed CA exits are **cancelled** and none are committed.
- **One wording:** "chain, clock, data-validity or accounting integrity".
- **CA-X stays pending.**

### 29.4 Corrections DC1–DC13

| # | Correction | Where |
|---|---|---|
| DC1 | Approvals transcribed with scope, dependencies and verbatim text; earlier status kept in each row | Register: status table, "Recorded user decisions", Part 1, final classification; design 19.4, 29.1 |
| DC2 | D21's four clarifications; trigger lists reconciled; one integrity wording; committed CA exits cancelled | Design 6.6, 6.8, 17.7, 29.3; register D21, D8 C5 row, CA-X kill-switch row, D21-RC row |
| DC3 | D24: T+1 (7.1 corrected); anchored announcement proof; missing file → VOID; ISIN and merger cross-references; 17.4 → 18.1; genesis seeding; leaver rules 1–4 | Design 7.1, 17.3, 3.3, 10, 29.2; register D24 rows |
| DC4 | D22 register section marked superseded and pointed to the current proposal; nothing decided | Register D22 |
| DC5 | 18.1 item 3: `PREV_CL_PR` band reference replaced by the D29-T/D29-R evidence | Design 18.1 |
| DC6 | One mapping: L1, L2 (including SCENARIO), L3; testing never activates | Design 17.6, 18.5, 19.4; register D8 |
| DC7 | G1/G2 = T1–T11 + T13 documents; T12 in G3/G4; T0 operational | Design 11 (intro), T13, 15 (G2) |
| DC8 | TB2 recorded as PASSED by your report (values in T0); host verification not done; TB3 open | Design T0, 15 (I4), 17.8 |
| DC9 | T13 aligned with G2 (CI on 3.12 and 3.13); D16 stays pending | Design T13 |
| DC10 | CA-X register row, PENDING USER APPROVAL | Register status table, CA-X section |
| DC11 | I14 and I15 procedure drafts. I14's D23-dependent parts are marked PENDING, and no signing procedure is invented | `docs/phase8/I14_APPROVAL_RECORD_PROCEDURE.md`, `docs/phase8/I15_MEMBERSHIP_UPDATE_PROCEDURE.md`; design 15 |
| DC12 | Lint pin, baseline and CI-matrix **proposal** (29.5); no configuration changed | Design 29.5 |
| DC13 | §14 E16: `PREV_CL_PR` no longer an active limit rule; D29-T/D29-R evidence and cross-references | Design 14 |

### 29.5 Lint and CI proposal (DC12; documentation only, not applied)

None of the following has been changed. Each needs **G1** and inclusion in its permitted-file list.

**Lint**
- **Proposed pin:** add `ruff==0.16.9` to the `dev` extras in `pyproject.toml`. This is the version used for the baseline.
- **Baseline:** 59 findings in `src` and `tests` at `ef8d87d`. They are identical by file and rule to the earlier recorded baseline (evidence `G2-LINT-01` and `G2-LINT-01-compare`, RUN-20261208-01).
- **Rule:** no new finding in any new or changed file. The 59 pre-existing findings are not fixed as part of Phase 8A unless you authorise it.

**CI matrix**
- `python-version: ["3.12", "3.13"]`, with the existing PostgreSQL 16 service, the CPU torch wheel and `pip install -e ".[dev,dl]"`.
- A `ruff check src tests` step compared with the baseline.
- `AURA_SEALED_DATABASE_URL` never set in CI.

**D16 stays PENDING.** It governs the host interpreter pin (3.13.18 proposed). The CI matrix tests portability only.

### 29.6 Unchanged and still open

**Pending your decision:**
- ~~D25 (classes, counts, trigger forms);~~ **[Revision 17: D25 core APPROVED 2026-12-08 (section 30)]**
- D22;
- D28 (and the calendar source, TB6);
- D10 refinement and F2;
- D11 R1–R4;
- D20;
- D23 (including the signing choice);
- D14;
- D16;
- D19;
- CA-X;
- D21-RC entries;
- the leaver-exit kill-switch question (29.2).

**Waiting on evidence:**
- D9 methodology (TB4);
- D25-BE (TB5); **[Revision 17: still unapproved. Excluded from the D25 approval; needs TB5 evidence and your separate approval]**
- D12.

**Explicitly not approved:**
- all 13 D18 parameters (28.2);
- the G4 rehearsal length;
- D2.

**G0 is not complete.** Pending decisions, evidence-dependent items and the frozen design reference remain.

## 30. Revision 17: D25 core approval recorded; clarifications D25-DC1–DC6

This section is documentation only, done under your authorisation of 2026-12-08. It does two things:
- records your D25 decision;
- makes the six clarifications identified in the D25 decision review.

**It approves nothing else, activates no threshold and is not G1 approval.**
- The clarifications are numbered **D25-DC1 to D25-DC6**, so they are not confused with the Revision 16 corrections DC1–DC13.
- No approval record, signature or identifier is created (D23 pending).

### 30.1 The decision recorded

Your text: "D25 — APPROVE CORE D25 with the stated exclusions and clarifications." The full scope is quoted verbatim in the register, under "Recorded user decisions".

| # | Approved scope | Where it is written |
|---|---|---|
| 1 | Five classes: TRANSITION_RESOLVED, TRANSITION_UNRESOLVED, PRE_LISTING, SUSPENDED, MISSING_DATA | 18.1 |
| 2 | Mechanical, evidence-based classification from information published by T's cut-off; evidence hashed and stored; no retrospective reclassification to rescue a session | 18.1 (with D25-DC1, D25-DC5) |
| 3 | Four counts: n_gap, n_excused, n_prelist, n_stale | 19.1 |
| 4 | Trigger **forms**: n_gap ≥ X → VOID; n_excused + n_prelist ≥ Y → incident and validity review, never automatic VOID; n_stale has no session-validity effect | 18.1, 19.1 |
| 5 | X = 3 and Y = 5 stay **unapproved D18 parameters**, not activated and not shown as approved | 28.2 items 11 and 12 (unchanged); 18.1, 19.1, 20.3 annotations |
| 6 | EQ full-exit evidence process: commit without T's close; fill only on a valid T+1 official price, identifier mapping, opening-price and band evidence; no estimated, stale or substituted execution price | 18.1 "Full exit when T's close is unavailable" |
| 7 | BE-series exits **excluded**: proposed, needing TB5 evidence and your separate approval | 18.1 item 4 (D25-DC4); 19.4 B; 29.6; register D25-BE |
| 8 | D24 point-in-time membership and all approved leaver-exit rules preserved, including the K = 5 expiry exemption | 17.3, 29.2 (unchanged) |
| 9 | `NOT_TRADABLE` defers an outstanding D24 leaver exit; it does not discard it | 18.1 (D25-DC3); 29.2 annotation; I15 step 5 |
| 10 | D21 integrity override and all execution-evidence restrictions preserved; no kill-switch exception | 18.1 (D25-DC6); 17.7, 29.3 (unchanged) |

### 30.2 Clarifications D25-DC1–DC6

| # | Clarification | Where |
|---|---|---|
| D25-DC1 | Identifier mapping (by `security_id` and ISIN, from D24 records and circulars published by the cut-off) and a five-step evidence precedence, so each unpriced member gets exactly one class. A priced member has no class. Conflicting evidence fails closed to a class counted in n_gap, with an incident. **[Revision 18: the precedence order and conflict rule are approved by you (2026-12-08; section 31). The identifier mapping stays a Revision 17 clarification]** **[Revision 19: the conflict split (mapping → TRANSITION_UNRESOLVED; other → MISSING_DATA; both n_gap; both incident) is approved by you (2026-12-08; section 32)]** | 18.1 "Identifier mapping", "Evidence precedence"; 19.1 note; 17.3 item 4 annotation; I15 sources |
| D25-DC2 | SUSPENDED is excused only while valid official suspension evidence is in force at T. Resumed trading per the exchange's files, or evidence withdrawn or lapsed, with our row missing, gives MISSING_DATA | 18.1 SUSPENDED row and "Suspension evidence must be in force"; 19.1 "Evidence expiry" |
| D25-DC3 | `NOT_TRADABLE` defers and never discards an outstanding leaver exit. It is committed when tradable and retried under rule 4, exempt from K = 5. No invented fill and no bypass of evidence, liquidity, VOID or kill-switch rules | 18.1 effect table and commit rule; 29.2 annotation; I15 step 5 |
| D25-DC4 | EQ exits are within D25. BE-series exits are not approved (TB5 and your separate approval). An exit whose only row is BE is not filled and stays open. The D29 limit source reading series EQ or BE is evidence handling, not a BE approval | 18.1 item 4; 19.4 B; 29.6; register D25 and D25-BE rows, list 2; I15 step 5 |
| D25-DC5 | Classes, evidence hashes and all four counts are immutable after T's cut-off, in either direction. Later findings become new linked incident records. Session evidence is append-only | 18.1 "Immutability"; 19.1 counts rules |
| D25-DC6 | D25 cannot override D21 integrity restrictions, the D29 price and band evidence, the D5/D26 carry-over rules or the D24 leaver-exit constraints. Where they appear to conflict, the other rule governs | 18.1 "D25 overrides none of the following"; register D25 row |

### 30.3 Status after Revision 17

| ID | Status |
|---|---|
| D25 | **APPROVED (core), 2026-12-08**, with the exclusions above. *(Until Revision 16: PENDING USER APPROVAL.)* |
| D25-BE | **PROPOSED; not approved.** Needs TB5 evidence and your separate approval |
| X = 3, Y = 5 (D18 items 11, 12) | **UNAPPROVED and INACTIVE** (unchanged) |
| D24, D5 (K = 5) with D26, D21, D8, D27, D4, D7 | APPROVED (unchanged) |
| D29-T / D29-R | ACCEPTED / CONDITIONALLY APPROVED for paper-trading simulation design only (unchanged) |
| D6 | DESIGN APPROVED (unchanged) |
| D1, D9, D10, D11, D13, D17 | Unchanged (29.1) |
| D23, CA-X, D21-RC entries, D22, D28, D14, D16, D19, D20 | PENDING (unchanged) |

### 30.4 Cross-document check

| Reference | Result |
|---|---|
| D18 thresholds (28.2 items 11 and 12; register D18 table) | Unchanged. X and Y are unapproved and inactive. The D25 annotations say so in 18.1, 19.1 and 20.3 |
| D24 membership and leaver exits (10 G2-MEM-07/08, 17.3, 29.2, I15) | Rules unchanged. Annotations added for D25-DC1 and D25-DC3 |
| D5 and D26 carry-over (3.3, 29.2) | Unchanged. The K = 5 exemption for index-leaver exits is preserved and restated in D25-DC3 |
| D21 kill switch (17.7, 29.3) | Unchanged. D25 adds no carve-out (D25-DC6). Index-leaver exits are still cancelled under any kill switch |
| D29 execution evidence (26.2, 26.3, 18.1 item 3) | Unchanged. The stale line "D25 itself is still PENDING" is struck through |
| TB5 and BE (18.1 item 4, B8, 19.4 B, 20.4, 29.6; register Part 2, list 2) | BE-series exits are unapproved everywhere |
| D23 / I14 | D25 exists only as the register transcription. I14's examples of limited approvals now include D25. No record, signature or identifier is created |

**Open point found (not decided).** It is not settled whether a **BE-series close** counts as a valid close for D25 classification and valuation. The documents differ:
- 18.1 defines MISSING_DATA as "no valid row" without naming a series;
- V_i,T (21.1) uses series EQ;
- the data-coverage figures (24.6) count 28 BE member-sessions as price rows.

D25 does not decide this, and this revision chooses no rule. It belongs with D25-BE and TB5 and needs your decision.

### 30.5 Unchanged and still open

**Pending your decision:**
- D22;
- D28 (and the calendar source, TB6);
- D10 refinement and F2;
- D11 R1–R4;
- D20;
- D23 (including the signing choice);
- D14;
- D16;
- D19;
- CA-X;
- D21-RC entries;
- the leaver-exit kill-switch question (29.2);
- the BE-close point (30.4).

**Waiting on evidence:**
- D9 methodology (TB4);
- D25-BE (TB5);
- D12.

**Explicitly not approved:**
- all 13 D18 parameters, including X = 3 and Y = 5, which stay unapproved and inactive (28.2);
- the G4 rehearsal length;
- D2.

**G0 is not complete. G1 is not authorised.** No implementation, PRODUCTION profile, broker connection or paper trading is authorised by this revision.

## 31. Revision 18: D25-DC1 evidence precedence approved

This section is documentation only, under your authorisation of 2026-12-08. It records one approval and changes nothing else.

**Recorded approval.** Your text, verbatim, is in the register under "Recorded user decisions" (2026-12-08, D25-DC1 precedence):
- the five-step order, **exactly as written in 18.1**: 1 TRANSITION_RESOLVED, 2 PRE_LISTING, 3 SUSPENDED, 4 TRANSITION_UNRESOLVED, 5 MISSING_DATA;
- the first matching class wins;
- conflicting evidence goes to a class counted in n_gap and creates an incident.

**Where it is marked:** 18.1 ("Evidence precedence", "Conflicting evidence fails closed"), 19.1, 30.2, the test plan (6.8 C4 stale data, 10 G2-MEM-07), I15 sources, and the register (D25 status row, recorded decision).

**What it does not change:**
- The rest of D25-DC1 (identifier mapping) stays a Revision 17 clarification. D25-DC2 to D25-DC6 are unchanged.
- D25 core approval, exclusions and clarifications: unchanged.
- X = 3 and Y = 5: unapproved and inactive D18 parameters.
- BE-series exits: unapproved (D25-BE, TB5). The BE-close question (30.4): open.
- D21 integrity restrictions, D24 leaver-exit obligations, D5/D26 (K = 5) and D29 execution evidence: unchanged.
- **D23/I14: pending.** The approval is recorded in the register only. It has **not** been entered in any immutable I14 approval chain, and no record, signature or identifier exists.
- The test-plan notes are test design. No test, source, configuration or CI file was changed.

**G0 is not complete. G1 is not authorised.**

## 32. Revision 19: D25-DC1 conflict-classification split approved

This section is documentation only, under your authorisation of 2026-12-08. It records one approval and changes nothing else.

**Recorded approval.** Your text, verbatim, is in the register under "Recorded user decisions" (2026-12-08, D25-DC1 conflict split). The approved split, as already written in 18.1:

| Conflict | Class | n_gap | Incident |
|---|---|---|---|
| Mapping conflict (for example two candidate rows for one member, or one row mapped to two members) | TRANSITION_UNRESOLVED | Counted | Yes |
| Any other conflict | MISSING_DATA | Counted | Yes |

**Preserved:**
- **Conflicts are never silently resolved into an ordinary valid state.** A member with conflicting evidence is never priced, TRANSITION_RESOLVED or excused (SUSPENDED, PRE_LISTING).
- The five-step precedence order (TRANSITION_RESOLVED → PRE_LISTING → SUSPENDED → TRANSITION_UNRESOLVED → MISSING_DATA, first match wins; section 31) is unchanged.
- The rest of D25 is unchanged: core approval, exclusions, D25-DC2 to D25-DC6, and the identifier mapping (a Revision 17 clarification).
- X = 3 and Y = 5: unapproved and inactive D18 parameters.
- BE-series exits: unapproved (D25-BE, TB5). The BE-close question (30.4): open.
- D21 integrity restrictions, D24 leaver-exit obligations, D5/D26 (K = 5) and D29 execution evidence: unchanged.
- **D23/I14: pending.** The approval is recorded in the register only. It has **not** been entered in any immutable I14 approval chain, and no record, signature or identifier exists.

**Where it is marked:** 18.1, 19.1, 30.2, the test plan (6.8 C4 stale data, 10 G2-MEM-07), I15 (special cases), and the register (D25 status row, recorded decision). The test-plan notes are test design only.

**G0 is not complete. G1 is not authorised.**

---

**Confirmation.** In preparing this document:
- no implementation code was written, and no existing source, configuration or test file was changed;
- no model was run, and no backtest or prediction was produced;
- the sealed dataset was not accessed;
- no broker was connected;
- no risk threshold was activated;
- nothing was committed or pushed.

The only database read was a descriptive query of accepted 2026-12-03 closing prices for section 1.6. Revision 2 adds: read-only allocation arithmetic on accepted closes (2026-12-03, and 64 sessions from 2026-09-01) and a membership cross-check; loading the frozen checkpoint and predicting on **synthetic random inputs only**; and a fetch of the official NSE Indices constituent file. No returns, rankings or predictions on market data were produced.

Revision 14 and its TB8 fix are documentation only: no download, query or harness run.

Revision 15 is documentation only: no download, query, test or harness run.

Revision 16 is documentation only: no download, query or harness run, and no source, test, configuration, CI or model file was changed. The G0 audits were re-run read-only afterwards (evidence in `docs/phase8/evidence/G0/RUN-20261208-02/`).

Revision 13 adds: a scratchpad harness calling the unchanged `Engine._buy` on synthetic data only; 704 security-file downloads (reduced to member rows); read-only price and corporate-action queries.

Revision 12 adds:
- read-only queries of accepted `aura_real` prices (distinct sessions, member price-row coverage, HDFC open/previous-close ratios);
- HTTP HEAD requests for the 973 band-change files;
- downloads of two NSE circulars, two F&O bhavcopies and tonight's sec_list and change file.

No source, test, configuration or model file was changed.

**PHASE 8A PRE-IMPLEMENTATION DESIGN COMPLETE — NO CODE CHANGES.**

**Revision 2: PHASE 8A DESIGN REVISED — IMPLEMENTATION NOT STARTED.**

**Revision 3: MODEL PRESERVATION BUNDLE READY — PHASE 8A IMPLEMENTATION NOT STARTED.**

**Revision 4: FINAL DESIGN REVIEW COMPLETE — PHASE 8A IMPLEMENTATION NOT STARTED.**

**Revision 5: CLARIFICATION PASS COMPLETE — AWAITING YOUR DECISIONS — PHASE 8A IMPLEMENTATION NOT STARTED.**

**Revision 6: FINAL TECHNICAL CLARIFICATION COMPLETE — AWAITING YOUR DECISION — PHASE 8A IMPLEMENTATION NOT STARTED.**

**Revision 7: PRE-FREEZE CLARIFICATION COMPLETE — AWAITING YOUR EXPLICIT APPROVAL — PHASE 8A IMPLEMENTATION NOT STARTED.**

**Revision 8: CONSISTENCY REVIEW COMPLETE — READY FOR YOUR FORMAL APPROVAL DECISIONS — PHASE 8A IMPLEMENTATION NOT STARTED.**

**Revision 9: D3 AND D6 CLARIFIED — AWAITING YOUR DECISION — PHASE 8A IMPLEMENTATION NOT STARTED.**

**Revision 10: D3 APPROVED; D6 WORDING AND D29 INVESTIGATION AWAITING YOUR DECISION — PHASE 8A IMPLEMENTATION NOT STARTED.**

**Revision 11: D6 AND D29 REVISED WITH OFFICIAL EVIDENCE — AWAITING YOUR APPROVAL — PHASE 8A IMPLEMENTATION NOT STARTED.**

**Revision 12: D6 AND D29 FINAL POINTS RESOLVED — AWAITING YOUR APPROVAL — PHASE 8A IMPLEMENTATION NOT STARTED.**

**Revision 13: D6 HARNESS 13/13 PASS; V4 OBTAINED AND VERIFIED; D29-R AMENDMENT PROPOSED — AWAITING YOUR DECISION — PHASE 8A IMPLEMENTATION NOT STARTED.**

**Revision 14: D6 DESIGN APPROVED (IMPLEMENTATION AND REPOSITORY TESTS PENDING); D29-T ACCEPTED; D29-R CONDITIONALLY APPROVED FOR PAPER-TRADING SIMULATION DESIGN ONLY — PHASE 8A IMPLEMENTATION NOT STARTED.**

**Revision 14, TB8 DOCUMENTATION CONSISTENCY FIX APPLIED — DECISIONS UNCHANGED — PHASE 8A IMPLEMENTATION NOT STARTED.**

**REVISION 15: D11, D18 AND G4 CLASSIFIED; AUDIT FINDINGS A1–A4 CORRECTED — NO VALUE APPROVED OR ACTIVATED — PHASE 8A IMPLEMENTATION NOT STARTED.**

**REVISION 16: APPROVED DECISIONS RECORDED; D5/D24 LEAVER EXEMPTION RECORDED; CORRECTIONS DC1–DC13 APPLIED — PENDING DECISIONS UNCHANGED — NO VALUE APPROVED OR ACTIVATED — G0 NOT COMPLETE — PHASE 8A IMPLEMENTATION NOT STARTED.**

**REVISION 17: D25 CORE APPROVAL RECORDED (BE-SERIES EXITS EXCLUDED; X AND Y UNAPPROVED AND INACTIVE); CLARIFICATIONS D25-DC1–DC6 APPLIED — OTHER DECISIONS UNCHANGED — NO VALUE APPROVED OR ACTIVATED — G0 NOT COMPLETE — G1 NOT AUTHORISED — PHASE 8A IMPLEMENTATION NOT STARTED.**

**REVISION 18: D25-DC1 EVIDENCE PRECEDENCE AND CONFLICT RULE APPROVED (REGISTER ONLY; NOT YET IN AN I14 RECORD) — OTHER DECISIONS UNCHANGED — NO VALUE APPROVED OR ACTIVATED — G0 NOT COMPLETE — G1 NOT AUTHORISED — PHASE 8A IMPLEMENTATION NOT STARTED.**

**REVISION 19: D25-DC1 CONFLICT-CLASSIFICATION SPLIT APPROVED (REGISTER ONLY; NOT YET IN AN I14 RECORD) — OTHER DECISIONS UNCHANGED — NO VALUE APPROVED OR ACTIVATED — G0 NOT COMPLETE — G1 NOT AUTHORISED — PHASE 8A IMPLEMENTATION NOT STARTED.**
