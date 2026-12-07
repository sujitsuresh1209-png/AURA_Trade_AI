# Phase 8: Prospective Forward Paper Trading (Implementation Plan, Not Implemented)

**Status: planning only.**
- Nothing in this document has been implemented, scheduled or run.
- No broker is connected, no order of any kind is placed, and no forward data has been collected.
- The sealed 2019–2022 dataset was not accessed and plays no part in this plan (section 10).
- Implementation waits for separate approval of this document and its companions:
  - [PHASE8_MODEL_FREEZE_SPEC.md](PHASE8_MODEL_FREEZE_SPEC.md): inventory, selection, freeze;
  - [PHASE8_EVALUATION_METRICS.md](PHASE8_EVALUATION_METRICS.md): metrics, statistics, decision rules.

Labels: **[fact]** = true of the code at commit `5cda9e0`; **[proposal]** = a design choice for approval; **[gap]** = required by the brief but not present in the code today.

---

## 1. Objective and the honest scope of this round

**Objective (from the brief):** determine prospectively, on market data not yet observed, whether a frozen AURA strategy earns repeatable, positive risk-adjusted returns after realistic Indian costs. It is an evaluation, not model development.

**Recommendation (freeze spec, section 2): no AURA model strategy is credible enough to enter paper trading.** The plan therefore runs:
- **Track P (paper portfolio):** the equal-weight-60% strategy, simulated with full execution realism.
- **Track S (shadow signal):** the frozen linear control, scored daily and logged, with **no orders**. It is tested once, on rank IC.

The architecture is strategy-agnostic. If you choose option A1 (paper-trade the linear control's top-3 rule), only the frozen strategy entry changes.

## 2. Proposed architecture

```
                 NSE public files (bhavcopy, PR bundle, CA API, MCAP, ind_close_all,
                 holiday master, NSE Indices circulars)
                                     │  unchanged Phase 1 fetchers (raw files + URL + SHA-256)
                                     ▼
 ┌──────────────── forward store (separate DB `aura_forward`, marked; data/forward/) ─────────────┐
 │  Phase 1 ingest + per-session gate  →  data snapshot id (hash of the session's source files)    │
 └────────────────────────────────────────────────────────────────────────────────────────────────┘
          │ gated session T                               ▲ access boundary: research code and
          ▼                                               │ Phase 2/3 configs refuse forward dates
 ┌──────── freeze verifier ────────┐                      │ (same pattern as aura.sealed)
 │ manifest + code + model SHA-256 │── mismatch → incident, no signal
 └─────────────────────────────────┘
          ▼
 ┌──── signal generator ────┐   ┌──── strategy (frozen) ────┐   ┌──── risk overlay (new, restrictive) ────┐
 │ features at T (frozen)   │──▶│ EqualWeight60 (Track P)   │──▶│ stale-data, sector, weekly-loss,        │
 │ linear scores (Track S)  │   │ intended orders for T+1   │   │ drawdown, kill switch, idempotency      │
 └──────────────────────────┘   └───────────────────────────┘   └─────────────────────────────────────────┘
          │ all records                                                        │ approved intended orders
          ▼                                                                    ▼
 ┌──────── append-only ledger (hash chain) ────────┐        anchor: chain-head hash committed and pushed
 │ data/forward/ledger/*.jsonl  (never rewritten)  │──────▶ to a dedicated git branch BEFORE 09:00 IST T+1
 └─────────────────────────────────────────────────┘
          ▲ after T+1 data is ingested and gated
 ┌──── paper execution simulator ────┐
 │ UNCHANGED engine + cost model,    │  fills at T+1 official open; costs itemised;
 │ plus forward checks (suspension,  │  equity, benchmark, invariants
 │ price band, settlement, unfilled) │
 └───────────────────────────────────┘
          │ integrity-only monitor (no performance shown)      │ evaluator (runs ONCE at the end,
          ▼                                                     ▼ after approval)
```

**Components** (all new unless marked reused):

| Component | Responsibility | Reuse |
|---|---|---|
| Forward store | Separate database `aura_forward` and folder `data/forward/`, marked like the sealed store; gitignored | Reuses the Phase 1 schema, ingestion, gate and the `aura.sealed` access-boundary pattern **[fact: pattern exists]** |
| Forward access boundary | Ordinary research code, the accepted ranges and the Phase 2/3 config loaders refuse forward dates; only the forward runner (write) and the final evaluator (read, after approval) may use them | Same mechanism as `guard_price_access` / `guard_write` |
| Daily runner | Orchestrates the timeline in section 3; idempotent per session | New |
| Freeze verifier | Re-checks the freeze manifest on every run | New |
| Signal generator | Frozen features and model; Track S scores | Reuses `features`, `sequences.step_values`, the stored model **[fact]** |
| Strategy | Frozen `EqualWeight(0.60, 0.20)`; `PredictionStrategy` if A1 | Unchanged **[fact]** |
| Risk overlay | Pre-trade restrictive checks (section 6) | New: several controls are **[gap]** |
| Paper execution simulator | Next-open fills, costs, limits, accounting invariants, ledger | **Unchanged engine and cost model [fact]**, driven one session at a time, plus forward checks (section 5) |
| Ledger and anchoring | Append-only, hash-chained, externally timestamped (section 4) | New |
| Integrity monitor | Data, gate, ledger and anchor health only; never returns or P&L | New |
| Evaluator | One-time computation of the pre-registered metrics | New; reuses `models.evaluation` (rank IC, block bootstrap) and `backtesting.metrics` |

**Hosting [proposal, needs your decision].** This cloud container is ephemeral. The daily runner needs a persistent host with:
- a reliable clock;
- outbound access to the NSE hosts and GitHub;
- persistent disk, backed up off-host.

Options:
- your own machine;
- a small always-on VM;
- a scheduled cloud session, if one can keep a persistent store.

## 3. Daily timeline (IST) for session T

| Time | Step | Output |
|---|---|---|
| T 15:30 | Market closes | — |
| T 16:00–23:59 | Fetch and ingest T's files (bhavcopy, PR bundle, index file, CA API, MCAP). Same-day publication observed in Phase 1: median 16:41, latest 23:34 **[fact]**. Retries until 06:00 T+1 | Raw files and per-session gate result |
| After ingest | **Fill step for orders decided at T−1:** simulate fills at T's official open, apply stops on T's bar, value the portfolio and benchmark at T's close | `execution`, `portfolio_state`, `benchmark` records |
| After fill step | **Decision step for T:** freeze check → features → scores → strategy → risk overlay → intended orders for T+1 | `snapshot`, `features`, `scores`, `selection`, `risk_decisions`, `intended_orders` records |
| **Deadline 08:45 IST, T+1** | Write the session's records and push the anchor commit (chain-head hash) | `anchor` record and pushed commit |
| T+1 09:00–09:08 | NSE pre-open call auction; the open price is discovered | (not observed until T+1's bhavcopy) |

Committing before 09:00 guarantees the decision cannot depend on T+1 prices. **A session whose anchor is not pushed by the deadline is void:** its intended orders are cancelled and logged as `missed_deadline`. Nothing is back-filled.

## 4. Immutable daily records

### 4.1 Record format [proposal]

Each record is one line of canonical JSON (UTF-8, sorted keys, no floats, with decimals as strings), in `data/forward/ledger/YYYY/ledger-YYYY-MM.jsonl`.

| Field | Meaning |
|---|---|
| `seq` | Global sequence number (gap-free) |
| `ts_utc` | Wall-clock time the record was written (from an NTP-synchronised clock) |
| `session` | NSE session date it concerns |
| `type` | One of the record types below |
| `payload` | Type-specific content |
| `payload_sha256` | SHA-256 of the canonical payload |
| `prev_hash` | `record_hash` of the previous record (`"0"*64` for the genesis record) |
| `record_hash` | SHA-256 of the canonical JSON of all other fields |
| `freeze_id` | SHA-256 of the freeze manifest in force |
| `corrects` | (corrections only) the `record_hash` being corrected |

**Record types and the brief's required fields:**

| Type | Contents |
|---|---|
| `genesis` | Freeze manifest id, pre-registration commit, start session, planned length (500), extension rule |
| `snapshot` | **Session date; data snapshot id** (SHA-256 over the sorted (file, SHA-256) list of every source file used for T); gate result; data-quality summary |
| `model` | **Model version and checksum** (model file SHA-256, freeze id, code tree hash), verified at load |
| `features` | **Input feature snapshot**: per security, the 24 step values and the scaled window hash. The full window tensor is stored as a side file, referenced by SHA-256 |
| `scores` | **Prediction scores** for every scored member (Track S), plus members not scored and why |
| `selection` | **Selected securities and target allocations** (Track P: rebalance targets; A1: top 3) |
| `risk_decisions` | **Risk-engine decisions**: each overlay check, pass or block, the reason, kill-switch state, exposure and limit headroom |
| `intended_orders` | **Intended orders** for T+1: id, security, side, target ₹ or fraction, reason, idempotency key `(freeze_id, session, security_id, side)` |
| `anchor` | Chain-head `record_hash`, and the git commit and branch it was pushed to |
| `execution` | Per order: **simulated execution price** (reference open, slippage, fill price), quantity, or the unfilled reason; **transaction costs** itemised (brokerage, STT, NSE charge, IPFT, SEBI fee, stamp duty, DP, GST); `fill_kind = "SIMULATED"` |
| `market` | **Actual subsequent market prices**: T's official OHLCV and previous close for every member and held security, as ingested (raw and adjusted), with the snapshot id |
| `portfolio_state` | **Portfolio value**: cash, holdings (shares and units), invested value, realised and unrealised P&L, accounting-invariant result |
| `benchmark` | **Benchmark values**: the equal-weight-60% shadow benchmark equity (A1 only), the NIFTY 50 index level, and cash |
| `incident` | Data failure, model unavailable, deadline missed, freeze mismatch, kill switch, invariant failure |
| `correction` | A new record that supersedes the content of an earlier record (4.3) |
| `kill_switch` | Activation or release, with the actor and reason |

### 4.2 Immutability and verification [proposal]

- **Hash chain.** Each record embeds the previous record's hash, so altering or deleting any record breaks every later hash. `aura forward verify-ledger` re-computes the whole chain.
- **Append-only storage.**
  - Files are opened in append mode only.
  - A completed month's file is made read-only, with `chattr +a` or `+i` where the filesystem supports it.
  - The writer refuses to start if the last record's hash differs from the last anchored hash.
- **External anchoring.**
  - The chain head is committed to a dedicated branch `forward-ledger-anchors` and pushed **before 08:45 IST**. Only hashes go into git, never prices or holdings.
  - GitHub's push time is an independent timestamp.
  - Optionally, an RFC 3161 timestamp from a public time-stamping authority adds a second witness. That needs network approval for the TSA host.
- **Replicas.** The ledger is copied daily to an off-host backup (location for your decision), and verified after copy.
- **Replay check.** Weekly, the runner replays every session from the genesis record, using the stored snapshots and frozen code, and confirms that recomputed records equal the committed ones. A difference is logged as an `incident`; the committed records stay authoritative.

### 4.3 Corrections

No record is edited or deleted. A correction is a new `correction` record. It names the `record_hash` it supersedes and gives the reason, the evidence (e.g. a source file re-published by NSE, with its new SHA-256) and the corrected payload.

**Corrections may change evaluation inputs** (e.g. an execution price after an NSE re-upload). They **may never change a committed decision** (scores, selection, intended orders): a decision stands as it was made, with the data then available.

## 5. Paper execution methodology

All fills are **simulated**. Every execution record carries `fill_kind = "SIMULATED"`; the schema reserves `BROKER` but nothing writes it. **No real orders are placed, no broker API is called, and no broker credentials exist in the system.**

| Requirement | Treatment | Status |
|---|---|---|
| Next-session execution | Decided at T's close; filled at T+1's **official open** (bhavcopy OPEN, the pre-open auction price), never at T's close | **[fact]** engine |
| Opening gaps | Fill at the actual open, whatever the gap. Stops: open at or below the stop fills at the open; else the low touching the stop fills at the stop | **[fact]** engine |
| Slippage | Adverse 10 bp per side on every fill (25 bp sensitivity), reported separately from charges | **[fact]** |
| Brokerage, STT, exchange charge, IPFT, SEBI fee, GST, stamp duty, DP | Phase 2.1 itemised dated cost model: Decimal arithmetic, STT per scrip/side/day rounded to the rupee, DP once per scrip per sell day, GST base excluding STT and stamp duty | **[fact]**, verified against an independent implementation to the paisa |
| Statutory rate changes | A new row in the dated schedule on its effective date, sourced; logged as `incident` (type `rate_change`) | [proposal] |
| Whole-share quantities | Buys and partial sales in whole shares; `below_one_share` rejection | **[fact]** |
| Insufficient cash | Buy reduced to fit cash after costs, or rejected `insufficient_cash` | **[fact]** |
| Unfilled orders | Rejected with a reason and logged; **not carried forward** (the next decision re-evaluates) | **[fact]** rejections; [proposal] no carry |
| Suspended or non-traded securities | No open price on T+1 → `not_tradable`. A held position is valued at its last close; sells are rejected and retried at the next decision | **[fact]** |
| Price bands | NIFTY 50 stocks trade in F&O and have no fixed daily band, but dynamic price bands apply. Rule: a buy is unfilled if the official open equals the day's high and the stock closed locked at its upper band; a sell, symmetrically at the lower band. Needs NSE's daily price-band file, to be verified and ingested | **[gap]**: band source not yet ingested |
| Corporate actions | Through the gateway's total-adjusted prices; only verified adjustments. An unresolved restricted event for a member → security quarantine (section 8.3); never adjusted by assumption | **[fact]** gate; [proposal] quarantine |
| Dividends | Research convention: reinvested at the ex-date via total-adjusted prices, no TDS. A forward-only **cash-dividend shadow ledger** records the actual dividend cash due on the record date, for reporting only | **[fact]**; [proposal] shadow ledger |
| Settlement | T+1. The overlay enforces that buys never use proceeds of a BTST sale before settlement, and records same-day use of sale proceeds (`sessions_using_same_day_sale_proceeds`) | **[fact]** report; [proposal] BTST check |
| Index exits | Forced exit at the open of the last member session (engine rule) | **[fact]** |
| Taxes | Not modelled (capital gains, TDS): results are pre-tax | **[fact]** limitation |

**Simulated vs real fills.** Real fills would differ through:
- queue position in the pre-open auction;
- partial fills;
- market impact;
- broker-specific rounding.

At ₹1,00,000 capital, order sizes are tiny relative to NIFTY 50 auction volume, so impact is negligible; auction allocation is not modelled. Any comparison with real broker fills would need a separate, approved real-money or broker-simulator phase. That is out of scope and not requested.

## 6. Risk management

**Existing deterministic controls, reused unchanged [fact]:**
- max 10% of equity per stock;
- max 60% invested;
- 0.5% risk per trade;
- whole-share sizing;
- 2×ATR stop (A1 only);
- duplicate-order rejection (`duplicate_order`: same security and side already pending);
- no short selling;
- member-only buys;
- accounting invariants that raise `AccountingError` at every session.

**Controls the brief requires that do not exist in the code today [gap].** These are proposed as a **forward risk overlay**: restrictive-only, deterministic, unit-tested, and frozen in the manifest. Their values need your approval. They are not chosen from any backtest result.

| Control | Rule [proposal] | Effect on Track P |
|---|---|---|
| Sector concentration | Invested value per NSE industry (from the official constituent file's "Industry" column) ≤ 25% of equity; buys reduced or blocked | Non-binding in normal conditions: at 60% over 50 equal weights (1.2% each), a sector would need more than 20 members to reach 25% |
| Weekly loss limit | If equity falls ≥ 4% from the last close of the previous week, block **new buys** for the rest of that week. Exits and sells continue | Rarely binding |
| Drawdown control | If equity is ≥ 15% below its peak, block new buys until the drawdown recovers to < 10% | Crash-only |
| Stale-data protection | No decision unless: T's gate passed; T is the calendar session after the last decided session; every price used is dated T; the snapshot postdates T's close; and the data is under 18 hours old at decision time | Protective |
| Duplicate-order prevention | Engine rule **plus** a ledger idempotency key; a re-run for the same session cannot emit a second set of orders | Protective |
| Emergency kill switch | A `kill_switch` ledger record (manual) or an automatic trigger (freeze mismatch, invariant failure, three consecutive missed deadlines) halts all new orders; pending orders are voided; released only by a new signed record with a reason | Protective |

**No control may be loosened during the evaluation.** Every activation is logged and reported. Their effect is part of the strategy being evaluated, not something to explain away.

## 7. Evaluation protocol summary (full detail in the metrics document)

- **Length.** Minimum 250 actual trading sessions. **Pre-committed to 500 sessions** [proposal]: the extension decision is made now, in the pre-registration, and does not depend on any result.
- **Final analysis.** At session 500. At session 250, an **integrity-only** report (no performance metrics).
- **No early stopping** on performance, in either direction.
- **No changes** to parameters, model, features, rules, costs or limits after freeze. Any change ends the evaluation version (freeze spec, section 4).
- **No change of selected model** after seeing forward results.
- **Primary hypotheses and decision rules** are fixed in the metrics document.

## 8. Failure handling

| Situation | Handling [proposal] |
|---|---|
| **8.1 Model technically unavailable** (load failure, checksum mismatch, dependency error, host down) | No new signal: an `incident` record; Track P strategy continues (it needs no model); Track S records `no_score` for the session (never back-filled); A1: no new entries, but exits (time and stop) still execute because they need no model. Restore from the frozen image and lockfile. **If unavailable on more than 5% of sessions, the evaluation is reported as compromised.** A model that cannot be restored identically ends evaluation v1 |
| **8.2 Market data incomplete or late** | Retry until 06:00 T+1. If T is still not gated: no decision for T (logged `no_decision_data`); held positions are valued at the last gated close; stops and fills for orders already committed are simulated once T's data arrives (they need only T's bar, not new decisions). A session NSE never publishes is excluded and documented. **More than 5% of sessions without decisions marks the evaluation compromised** |
| **8.3 Unresolved corporate action on a member** (rights, partly paid, demerger) | Phase 1 policy: never adjusted by assumption. **Security quarantine:** once the event is recorded (announcement or Bc, before the ex-date), no new buys; a held position is **sold at the open before the ex-date** (logged reason `restricted_event_exit`). The security stays excluded until the event is verified, or permanently. Data access never spans the unverified event. This replaces the whole-range refusal used in research, which would otherwise halt the evaluation |
| **8.4 Data revised after a decision** (NSE re-upload, late corporate action) | `correction` records for evaluation inputs; committed decisions unchanged (4.3) |
| **8.5 Missed anchor deadline** | Session void (section 3). Three in a row triggers the kill switch |
| **8.6 Freeze-manifest mismatch** | Kill switch; incident; investigation. Resuming requires restoring the exact frozen state (verified by checksum), otherwise the version ends |
| **8.7 Accounting invariant failure** | Kill switch; no further fills until resolved by a `correction` with evidence |
| **8.8 Ledger corruption or chain break** | Writer halts; restore from the verified replica; the break and its cause are reported. Unrecoverable records invalidate the affected sessions |
| **8.9 Regulatory or market structure change** (settlement, tick size, STT) | Statutory schedule updated by rule; structure changes logged; no strategy change |
| **8.10 Market-wide halt or special session** (Muhurat, Budget Saturday) | Treated as calendar sessions exactly as in Phase 1 |

## 9. Acceptance criteria

### 9.1 Implementation acceptance (before the dry run)

1. All new components have synthetic tests, and the full suite passes. Required test areas:
   - ledger chain verification, tamper detection and correction semantics;
   - the anchor deadline;
   - idempotency;
   - each overlay control;
   - quarantine;
   - the price-band rule;
   - the BTST check;
   - missed and late data;
   - freeze-mismatch refusal;
   - forward access boundary refusals.
2. The architecture test still passes: the engine never reads raw price tables, and only the gateway supplies prices.
3. The forward store is refused by research code and Phase 2/3 configs. The sealed store stays refused by everything.
4. Strategy decisions in daily-incremental mode are **identical** to the existing batch engine on a synthetic range (equivalence test), so the forward runner is the frozen strategy, not a re-implementation.
5. Existing strategies, models, costs, limits and results are unchanged (checksums and git diff).

### 9.2 Dry-run acceptance (at least 10 sessions, excluded from evaluation)

1. Every session anchored before the deadline.
2. The replay reproduces every record.
3. `verify-ledger` passes.
4. No unexplained incident.
5. Only integrity outputs are viewed.

### 9.3 Evaluation validity (at the end)

1. At least 95% of sessions with committed decisions.
2. An intact ledger chain, with every anchor present.
3. No freeze change.
4. Every incident documented.

If any fails, the evaluation is reported as **compromised**, whatever its results. The strategy decision rules are in the metrics document.

## 10. Sealed 2019–2022 data: restrictions in this phase

The 2019–2022 dataset stays **sealed**. Phase 8 will not:
- run predictions on it;
- train on it;
- tune thresholds or risk parameters with it;
- run backtests against it;
- add it to forward training or validation.

The forward store, the evaluator and the risk overlay have no code path to it. The existing `aura.sealed` guards and `APPROVED_EVALUATION_PROTOCOLS = {}` remain unchanged. Any future use needs separate approval.

## 11. Implementation milestones (each needs approval to start)

| # | Milestone | Deliverable | Exit criterion |
|---|---|---|---|
| M0 | Approval of these three documents and all [proposal] values, including track R or A1, hosting and backup location | Signed-off plan | Your written approval |
| M1 | Forward store and access boundary | `aura_forward` DB marker, write and read guards, tests | 9.1 items 3 and 5 |
| M2 | Append-only ledger, anchoring and `verify-ledger` | Ledger library, anchor branch, tests | Tamper and correction tests pass |
| M3 | Daily runner: freeze verifier, signal generator, incremental engine driver | Runner, equivalence test | 9.1 item 4 |
| M4 | Forward checks and risk overlay: stale data, sector, weekly loss, drawdown, kill switch, idempotency, quarantine, price band, BTST | Overlay module, tests | 9.1 item 1 |
| M5 | Integrity monitor and the evaluator (evaluator code frozen, not run) | Monitor, evaluator, synthetic-only tests | The evaluator produces every metric on synthetic data |
| M6 | Deployment on the chosen host, dry run of ≥ 10 sessions | Dry-run integrity report | 9.2 |
| M7 | Freeze manifest and pre-registration commit | `forward-v1-prereg` tag | Your approval of the final manifest |
| M8 | Evaluation run, 500 sessions (about 2 years) | Daily ledger, integrity report at 250 | 9.3 |
| M9 | One-time evaluation and report | Phase 8 results report | Per the metrics document |

## 12. Approvals still required

1. These three planning documents.
2. Choice of R, A1 or A0.
3. Overlay parameter values.
4. Hosting and backup location.
5. Network access for NSE, GitHub and an optional time-stamping authority from the host.
6. Each milestone's start.

No broker connection is part of any milestone.

**No implementation or model evaluation was performed in preparing this document.**
