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
| D8 | **APPROVED** (2026-12-07) | C1–C5 specifications, their mandatory status before the official start, and the L1/L2/L3 testing and activation layers (SCENARIO is part of L2; 17.6). **No D18 value approved or activated.** Dependencies restrict completion, not the approval: D21 (approved), D24 (approved), D25 (pending), D9 methodology (pending), D10 refinement (pending) |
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
- D25 commit rules: suspended or pre-listing members are recorded `NOT_TRADABLE` and retried (D25 pending);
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
- D25 (classes, counts, trigger forms);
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
- D25-BE (TB5);
- D12.

**Explicitly not approved:**
- all 13 D18 parameters (28.2);
- the G4 rehearsal length;
- D2.

**G0 is not complete.** Pending decisions, evidence-dependent items and the frozen design reference remain.
