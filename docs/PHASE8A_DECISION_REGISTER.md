# Phase 8A: Decision Register (Revision 19: D25-DC1 conflict split approved. Revision 18: D25-DC1 evidence precedence approved. Revision 17: D25 core approval recorded; clarifications D25-DC1–DC6. Revision 16: approved decisions recorded; D5/D24 leaver exemption; corrections DC1–DC13)

**Status:**
- Design checkpoint. **Phase 8A implementation has not started.**
- No source, configuration, test or model file was changed. No model evaluation, backtest or prediction on market data was run.
- The sealed 2019–2022 dataset was not accessed. The 500-session evaluation has not started.
- This document and [PHASE8A_PREIMPLEMENTATION_DESIGN.md](PHASE8A_PREIMPLEMENTATION_DESIGN.md) are **uncommitted and unpushed**, as instructed.

**Status vocabulary (used strictly):**

| Status | Meaning |
|---|---|
| **APPROVED** | You decided it in writing (Revision 3 or earlier; later decisions from Revision 10 on, each recorded verbatim under "Recorded user decisions"). Includes "approved provisionally" where you said so |
| **DESIGN APPROVED** / **ACCEPTED** / **CONDITIONALLY APPROVED** | Your exact wording for D6, D29-T and D29-R, with the scope and conditions recorded. Never read as an unconditional approval |
| **PENDING USER APPROVAL** | A complete recommendation, ready for a yes or no. Not in effect |
| **PROPOSED** | Options or open questions remain; needs clarification before it can be approved. Not in effect |
| **BLOCKED** | Cannot be decided or executed until infrastructure exists |

None of my recommendations has been converted into an approved decision. Every risk threshold is **unapproved and inactive**.

**Revision 19 changes (documentation only; your authorisation of 2026-12-08):**
- Your approval of the **D25-DC1 conflict-classification split** is recorded verbatim under "Recorded user decisions": mapping conflict → TRANSITION_UNRESOLVED; any other conflict → MISSING_DATA; both counted in n_gap; both raise an incident.
- The D25 status row notes it; its earlier wording is unchanged. The precedence order is unchanged.
- Not yet entered in a D23/I14 approval record (D23 pending). No other decision or status changed.

**Revision 18 changes (documentation only; your authorisation of 2026-12-08):**
- Your approval of the **D25-DC1 evidence precedence** is recorded verbatim under "Recorded user decisions": the five-step order exactly as written in design 18.1, first match wins, and conflicting evidence to a class counted in n_gap with an incident.
- The D25 status row notes it; its earlier wording is unchanged. The identifier-mapping part of D25-DC1 stays a Revision 17 clarification.
- Not yet entered in a D23/I14 approval record (D23 pending). No other decision or status changed.

**Revision 17 changes (documentation only; your authorisation of 2026-12-08):**
- **D25 APPROVED (core)**, with your stated exclusions and clarifications. Your verbatim text and scope are under "Recorded user decisions"; the status row keeps the earlier status.
- **Not approved:**
  - X = 3 and Y = 5: D18 parameters, unapproved and inactive;
  - BE-series exits: D25-BE stays PROPOSED, needing TB5 evidence and your separate approval.
- Clarifications **D25-DC1–DC6** are written into design 18.1 and 19.1 (summary in design 30.2). They cover:
  - identifier mapping and evidence precedence;
  - suspension evidence in force;
  - `NOT_TRADABLE` defers leaver exits and never discards them;
  - the EQ/BE split;
  - immutability after the cut-off;
  - no override of D21, D29, D5 or D24.
- Cross-references annotated: D8, D24, the dependency note, the D23–D28 summary, Part 1, Part 2 and the final classification lists. No other decision or status changed.
- No approval-record identifier or signature was created; D23 is still pending.

**Revision 16 changes (documentation only; your authorisation of 2026-12-08):**
- Your approvals are recorded, with scope, conditions and dependencies:
  - D4 (D28 dependency and manual dividend-filing procedure outstanding);
  - D5 with K = 5, plus your new clarification that index-leaver exits are exempt from the K = 5 expiry;
  - D26;
  - D7;
  - D8 (C1–C5, mandatory status, L1/L2/L3; no D18 value);
  - D21 option (b) with the integrity override and its four clarifications;
  - D24 (T+1, missing file → VOID, six clarifications, genesis seeding, leaver rules 1–4);
  - D27.
- The earlier status of each is kept in its row ("until Revision 15: …"). Verbatim texts are under "Recorded user decisions". No approval date, signature or record identifier was invented; dates are the dates of your messages.
- New rows: **CA-X** (PENDING USER APPROVAL) and **D21-RC** (the closed list of non-integrity reason codes; entries PENDING).
- D22 section consolidated (marked superseded, pointing to the current proposal; nothing decided).
- D8 C5 trigger list aligned to design 6.6, with one integrity wording.
- Design corrections DC3–DC13 (design 29.4). I14 and I15 drafts in `docs/phase8/`.
- **Unchanged:**
  - D1 (provisional);
  - D9 (source provisional, methodology proposed);
  - D10 (behaviour approved, refinement pending);
  - D11 (approved; R1–R4 pending);
  - D13 and D17 (approved; execution blocked);
  - D3, D6, D29-T and D29-R as recorded;
  - every pending decision.
- **No D18 value approved or activated. No PRODUCTION profile.**

**Revision 15 changes (documentation only):**
- Your classification decisions: R1 (operational VOID threshold), R2 (COMPROMISED threshold) and R3 (13-VOID warning) are D11 validity and integrity rules, not D18; the 50% bhavcopy row-count test and the 5-session classification-snapshot staleness are D18 (proposed, unapproved, inactive); the 20-session rehearsal is a G4 paper-trading entry criterion, not D18.
- One authoritative D11, D18 and G4 block (Part 4), identical to design 28.2.
- Design corrections A1–A4: task T5, the D6 and T-D6-ORDER plan entries, 19.4, 13 (design 28.3).
- **No approval status changed. No value was approved, changed or activated.** The Revision 14 and TB8 notes below are unchanged.

**Revision 14, TB8 documentation consistency fix:**
- Design 6.5 (C4) is corrected to D29-T and D29-R:
  - `eq_band_changes_<S>` replaces `eq_band_changes_<T>`;
  - the files are validated, hashed and anchored before 08:45 IST on S;
  - it fails closed on both sides;
  - there is no retroactive effect of late replacements;
  - `bh` is audit only and never an execution prerequisite.
- Conflicting references are marked superseded in design sections 1, 2, 4.1–4.3, 10, 12, 14, 21 and 22.3, and in this register's CA-X failure causes and D8 C4 row (design 27).
- The reason code is aligned to `BAND_EVIDENCE_UNAVAILABLE`.
- **No decision, approval status or parameter changed.**

**Revision 14 changes (documentation only):**
- **D6: DESIGN APPROVED** — implementation and permanent repository test verification pending (your decision; design 26.1). p = 1% remains UNAPPROVED (D18).
- **D29-T: ACCEPTED** (design 26.2), with the two security-file publication exceptions recorded.
- **D29-R: CONDITIONALLY APPROVED for paper-trading simulation design only; NOT approved for live trading or broker execution** (design 26.3), with its conditions.
- The relayed review decision of Revision 13 is superseded by your decisions.
- No approval is inferred for D18 thresholds, D1 (still provisional), D2, D9, D12, D23 or any other unresolved decision.

**Revision 13 changes:**
- The review decision you relayed (D6 mechanics, D29-T, D29-R) is recorded as **relayed, awaiting your confirmation**. No status was changed on my authority.
- D6: the 13 T-D6-ORDER cases were run in a scratchpad harness against the unchanged `Engine._buy`: 13/13 pass (design 25.1).
- V4: NSE's daily security file was obtained and verified (design 25.2). A D29-R amendment to use the exchange's own `PricRg` and `BidIntrvl` is proposed (25.3).

**Revision 12 changes:**
- D6: RV versus RV′ reconciled with the unchanged engine's order of operations. The engine gets TV = min(RV, (cap_S + ½) × p_fill), and the limits apply inside `Engine._buy`. "Affordable" means the engine's cash loop. New required test T-D6-ORDER (design 24.5).
- D29: the file-timing rule D29-T (design 24.1); HDFC reconciled with SEBI 2.5.2 and reclassified dynamic by category (24.2); the special sessions proved by NSE/MSD/60677 and 61893 (24.3); candidate bases defined as an interval intersection, with an empty interval rejected; inward rounding labelled an inferred simulator convention (24.4); coverage reconciled (24.6); complete D29-R (24.7); limitations V1–V13 (24.8).
- D29 evidence register extended.

**Revision 11 changes:**
- D6 written separately for buys and sells (design 23.1).
- D29 evidence, the per-session regime verification and revised D29-R (design 23.2).
- D29 evidence register added.

**Revision 10 changes:**
- Your decisions on D3, D6 and D29 are recorded verbatim.
- D6 final wording drafted.
- D29 investigation and the D29-R proposal (design section 22).

**Revision 9 changes:**
- D6 uses previous-session volume, with no look-ahead; p = 1% moves to D18.
- D3's band is defined as relative ±20%.
- D29 is added as PROPOSED.

**Revision 8 changes:**
- Consistency review (design section 20).
- D8, D10 and D18 rows corrected.
- F2 gap fixed (proposed).
- Formal approval checklist added (below).
- No section redesigned.

**Revision 7 changes** (design section 19; nothing is in effect):
- The D25/D22 contradiction is resolved: stale is a valuation state, never a validity class.
- Four separate counts.
- D22 peak and resumption rules.
- D28 reservations and calendar transitions.
- Broker assumptions extended to B9 (funds blocked for open orders) and B10 (counterparty short delivery), both unverified.
- The frozen-design checklist is in design 19.4.

**Revision 6 changes** (design section 18; nothing is in effect):
- D25 missing-price classes.
- D28 split into market rules and broker policy, with exact ledger quantities.
- D11 precise counting and examples.
- D22 mathematical definitions and the dual trigger.
- D8/D18 testing confirmation.
- A correction: full upfront buy funds is broker practice, not regulation.
- A final decision classification (below).

**Revision 5 changes** (details in design section 17; nothing is in effect):
- D4, D21, D22, D23, D24, D25 and D28 are now fully specified and PENDING USER APPROVAL.
- D28 is **reversed**: no same-day reuse of sale proceeds.
- D11 has worked examples and proposed small-sample floors.
- D16 records Windows availability.
- D8/D18 layering is clarified: L1 implementation tests, L2 rehearsal drills, L3 production activation.

**Revision 4 changes:**
- Strict statuses.
- Dependencies and contradictions.
- The D8 specification (design section 6).
- D9 re-verified against the current (July 2023) NSE Indices structure.
- D21 and D22 written out.
- New items D23–D28.
- T0 updated with your Windows verification.
- D4 moved from "recommended" to PROPOSED, because the dividend-cash timing is unresolved.

**Evidence used:**
1. Read-only allocation arithmetic on accepted `aura_real` closes (2026-12-03, and 64 sessions from 2026-09-01). No returns were computed.
2. The frozen checkpoint, run on **synthetic random inputs only**.
3. The official NIFTY 50 constituent file `ind_nifty50list.csv` (fetched 2026-12-07, SHA-256 `f5ba4027…44b3`).
4. *NSE Indices Industry Classification Structure*:
   - March 2022: 34 pages, SHA-256 `4aa0e0e8…46a7`.
   - **July 2023**: 23 pages, PDF created 2023-07-03, server Last-Modified 21 Sep 2023, SHA-256 `8ae58cbd10d7dd5184d76cfec6486f91c019026c8de329432b69c54ff7235f8b`.
5. Your report of the local verification of the model bundle on Windows (2026-12-07).

---

## Status of every decision

| ID | Topic | Status | What is needed | Depends on |
|---|---|---|---|---|
| T0 | Model preservation | **PARTLY VERIFIED** (checksums, by you) | Your full load and prediction check (README step 2); a second persistent copy (D15) | D15 |
| D1 | Capital ₹1,00,000 | **APPROVED provisionally** | Final confirmation at freeze | — |
| D2 | Start date | **BLOCKED** | Gates G0–G5 (design section 15) | Everything |
| D3 | Paper portfolio `EqualWeight(0.60, b = 0.20)`, relative band, existing engine execution and rounding (design 22.1) | **APPROVED** (2026-12-07; your text recorded below) | — | D20 |
| D4 | Dividend accounting | **APPROVED** (2026-12-07; your text recorded below). Scope: ex-date receivable, cash at the close of the evidenced payment date, pending indefinitely without evidence (design 17.1). *(Until Revision 15: PENDING USER APPROVAL.)* | Outstanding before implementation can complete: **D28** (pending; not approved by this) and the **manual dividend-filing evidence procedure** | D28; manual filing procedure |
| D5 | Carry-over K = 5 sessions, original target, supersession (D26), CA exits exempt | **APPROVED** (2026-12-07, with D26), including **K = 5**. **Clarification (your decision, 2026-12-08):** the K = 5 expiry exemption covers CA exits (unchanged) **and index-leaver exits** (D24 rule 4). Exempt exits are retried under the applicable exit rules until feasible. No other safety, integrity, membership, price-evidence or execution constraint is bypassed. *(Until Revision 15: PENDING USER APPROVAL.)* | — | D26; CA-X (pending) for the CA-exit rules themselves; D24 |
| D6 | Liquidity cap, separate for each side. Buy = CashLoop_ABP(min(floor(RV′/p_fill), cap_S)), with RV′ applied by the unchanged engine (TV = min(RV, (cap_S + ½) × p_fill)); sell = min(RS, cap, held). Order of operations F1–F3, E1–E7; test T-D6-ORDER (design 23.1 as amended by 24.5) | **DESIGN APPROVED — implementation and permanent repository test verification pending** (2026-12-07; design 26.1). Evidence: 13 scratchpad cases and 3,000 random comparisons (design validation, **not** repository tests). The existing engine's behaviour is preserved. **p = 1% UNAPPROVED (D18).** Liquidity layer not implemented | Permanent T-D6-ORDER suite (at implementation); p under D18 | D5, D25, D28 |
| D7 | ATR stop and 0.5% per-trade risk do not act on the paper portfolio | **APPROVED** (2026-12-07). *(Until Revision 15: PENDING USER APPROVAL.)* | — | — |
| D8 | C1–C5 mandatory before start (design 6, 17.6, 18.5) | **APPROVED** (2026-12-07): the C1–C5 specifications, their mandatory status before the official start, and the L1/L2/L3 testing and activation layers, with SCENARIO as part of L2 (design 17.6). **Approval activates no threshold** (design 20.3). It does not approve or activate any D18 value. *(Until Revision 15: PENDING USER APPROVAL.)* | The dependencies limit completion of the dependent controls; they do not undo the approval | D21 (CA exits; approved), D24 (membership; approved), D25 (missing prices; pending; **[Revision 17: core approved 2026-12-08; BE-series exits pending]**), D9 methodology (C1; pending), D10 refinement (pending) |
| D9 | Classification | **Source APPROVED provisionally; methodology PROPOSED** | Approve the methodology (below); C1 stays inactive until then | — |
| D10 | Drawdown behaviour (halt buys, sells allowed, manual reset) | **APPROVED** (behaviour). Refinement (dual trigger on risk and reported equity; F2 for C2): PENDING USER APPROVAL | θ and θ_recover: D18 | D18, D22 |
| D11 | 500 valid / 525 scheduled | **APPROVED** | Rules R1–R4 (cumulative denominator, the floors, the 13-VOID budget warning, irreversible COMPROMISED): PENDING USER APPROVAL (design 18.3). **[Revision 15: the floors and the 13-VOID warning are D11 validity and integrity rules, not D18 (your decision).]** | — |
| D12 | Total-return index | PROPOSED | Investigation only; not used until verified | — |
| D13 | Separate private anchor repository | **APPROVED** | Execution **BLOCKED**: you create the repository and key; activity-endpoint check on the host | I1 |
| D14 | RFC 3161 timestamps | PENDING USER APPROVAL | Yes or no, plus choice of authority | I1 |
| D15 | Persistent backup destination | **BLOCKED** | A destination and credential | I1 |
| D16 | Python 3.13.18 pinned on the Linux host; 3.12.3 tested alternative; CI adds 3.13 | PENDING USER APPROVAL (17.8). Windows 3.13.18 build: **NOT VERIFIED** (NuGet lists up to 3.13.17) | Yes or no | — |
| D17 | `aura_forward` database | **APPROVED** | Execution **BLOCKED** (host) | I1 |
| D18 | All production thresholds and parameters (Revision 15; design 28.2): the 13 items of the authoritative list (Part 4; design 28.2): p = 1% liquidity participation; d = 10% dynamic range, used only as a cross-check; κ = 25%; 5-session classification-snapshot staleness; λ = 4%; θ = 15%; θ_recover = θ − 5 pp; 06:30 IST retry cut-off; 1 s clock offset; 50% bhavcopy row-count test; X = 3 missing members → VOID; Y = 5 explained gaps → review; 30-day dividend alert. Not D18: the D11 rules R1–R3 (pending under D11) and the 20-session rehearsal (a G4 entry criterion) | **NOT APPROVED; INACTIVE.** No PRODUCTION profile exists (design 18.5, 20.3) | Explicit, separate approval after the rehearsal | D8, D9 |
| D19 | Theoretical reference = 0.60 × NIFTY50 Equal Weight price index | PENDING USER APPROVAL | Yes or no | — |
| D20 | No redistribution | PENDING USER APPROVAL (it was your correction; confirm the wording in design 3.2 / 5.5) | Confirm | — |
| D21 | CA exits during the kill switch | **APPROVED: option (b) with the integrity override** (2026-12-08; design 17.7). The carve-out applies only under a manual kill switch with a reason code on the closed non-integrity list (D21-RC), and only in a non-VOID session. Integrity triggers always override, and committed CA exits are cancelled when one fires. The four documentation clarifications are written in (design 17.7, Revision 16). **Does not approve CA-X.** *(Until Revision 15: PENDING USER APPROVAL.)* | D21-RC list entries (pending) | D8 (C5); D21-RC |
| D21-RC | Closed list of manual non-integrity kill-switch reason codes | **PENDING USER APPROVAL.** No entries proposed or approved. Until approved the list is empty, so every manual kill switch is integrity class: no carve-out, fail closed | Your choice of entries | D21 |
| D22 | Stale valuation | PENDING USER APPROVAL: last valid close in reported equity; zero in risk equity; running-maximum peaks never reset; recorded maximum drawdown never decreases; resumption cannot lift a C3 halt; attribution of stale entries and resolutions; both equities reported side by side (design 18.4, 19.2) | Approve | C4 |
| D23 | Immutable approval records | PENDING USER APPROVAL (fully specified, 17.2). Your own signature is recommended | Approve; decide whether to sign | D14, I1 |
| D24 | Point-in-time membership, prospective only | **APPROVED** (2026-12-08; design 17.3 as clarified in Revision 16). Scope:
- universe at decision T = members effective at T+1 as known at T's cut-off;
- a missing constituent file → VOID;
- six clarifications: 9(a) T+1 and design 7.1 corrected; 9(b) anchored fetch time as proof of announcement; 9(c) missing file → VOID; 9(d) ISIN changes and 9(e) mergers cross-referenced; 9(f) reference to 18.1; 9(h) genesis seeding and verification;
- forward-only late discovery (`MEMBERSHIP_LATE`);
- **leaver-exit rules 1–4**, with the K = 5 exemption for index-leaver exits (see D5).

Does not approve D25, CA-X or any D18 value. **[Revision 17: D25 core was approved separately, on 2026-12-08.]** *(Until Revision 15: PENDING USER APPROVAL.)* | I15 procedure (draft) to be reviewed | C4; D25 (~~pending~~ core approved 2026-12-08, Revision 17) for the class names; CA-X (pending) for merger and demerger exits |
| D25 | Missing-price classes and counts | **APPROVED: core D25, with the stated exclusions and clarifications** (2026-12-08; design 18.1, 19.1, 30). **Approved:** the five classes (TRANSITION_RESOLVED, TRANSITION_UNRESOLVED, PRE_LISTING, SUSPENDED, MISSING_DATA); mechanical, evidence-based classification from evidence published by T's cut-off, hashed and stored, with no retrospective reclassification; the four counts n_gap, n_excused, n_prelist and n_stale; the trigger **forms** (n_gap ≥ X → VOID; n_excused + n_prelist ≥ Y → incident and validity review, never automatic VOID; n_stale has no session-validity effect); and the EQ full-exit evidence process (commit without T's close; fill only on valid T+1 official price, identifier mapping, opening-price and band evidence; no estimated, stale or substituted price). **Not approved:** X = 3 and Y = 5 (D18 parameters, unapproved and inactive); BE-series exits (D25-BE: PROPOSED; TB5 evidence and your separate approval needed). **Preserved:** D24 membership and leaver rules 1–4 with the K = 5 exemption (`NOT_TRADABLE` defers a leaver exit and never discards it); the D21 integrity override; all execution-evidence restrictions. D25 creates no kill-switch exception. Clarifications D25-DC1–DC6 are in design 18.1 and 19.1 (summary 30.2). **Revision 18:** the D25-DC1 evidence precedence order and conflict rule are approved by you (2026-12-08; design 31); register record only, not yet in a D23/I14 approval record. **Revision 19:** the conflict split (mapping conflict → TRANSITION_UNRESOLVED; any other conflict → MISSING_DATA; both counted in n_gap; both raise an incident) is approved by you (2026-12-08; design 32); register record only, not yet in a D23/I14 approval record. *(Until Revision 16: PENDING USER APPROVAL (design 18.1, 19.1): **n_gap ≥ 3 → VOID**; **n_excused + n_prelist ≥ 5 → review**; n_stale has no validity effect. BE-series exits: PROPOSED. The values 3 and 5 are D18 parameters.)* | X and Y (D18, separate approval records); D25-BE (TB5 and your approval); the BE-close classification point (design 30.4; not decided) | C4, D24; D18 (values); D21; D29 |
| D26 | Carried-order supersession | **APPROVED** (2026-12-07, with D5). *(Until Revision 15: PENDING USER APPROVAL.)* | — | D5 |
| D27 | Fractional CA entitlements floored | **APPROVED** (2026-12-07): floor to whole shares; the residue recorded as unrecognised fractional entitlement. *(Until Revision 15: PENDING USER APPROVAL.)* | — | — |
| D28 | Settlement-aware cash | PENDING USER APPROVAL (design 18.2, 19.3): settlement by the NSE Clearing calendar (fail closed); reservations reduce buying power **and withdrawable cash**; broker assumptions B1–B10 **UNVERIFIED** | Approve; calendar source to be identified | NSE Clearing calendar |
| CA-X | Corporate-action exit rules (section CA-X below): scheduling, failure causes, held through the ex-date, late resolution, accounting and audit integrity | **PENDING USER APPROVAL.** Separate from D21. Parts already covered elsewhere: the K = 5 exemption (D5, approved); band evidence (D29-T accepted, D29-R conditionally approved); liquidity (D6, design approved); VOID handling (C4/D8 approved; D11 approved); long suspension (D22, pending); fractional entitlements (D27, approved); the kill switch (D21, approved). Needing your separate decision: scheduling, failure causes not covered above, held through the ex-date, late resolution, accounting and audit integrity | Your decision | D5, D6, D21, D22, D27, D29 |
| D29 | Opening-fill price limits: per-session regime from the change file dated S plus the sec_list published after T's close, fetched and anchored before S's open (D29-T); dynamic d = 10% at the start of day (SEBI master circular 2.5.2) or fixed b%; candidate bases resolved by interval intersection (empty → reject); limits from the exchange's `PricRg` and tick from `BidIntrvl` (design 25.3, consolidated in 26.3); the recomputation (candidate bases, interval intersection, rounding) is a cross-check only; one-tick test; `bh` audit only | **D29-T: ACCEPTED** (design 26.2). **D29-R: CONDITIONALLY APPROVED for paper-trading simulation design only; NOT approved for live trading or broker execution** (design 26.3). Limits = `PricRg`, tick = `BidIntrvl`, from the security file dated T; fail closed. Conditions: field definitions not confirmed by an NSE specification; opening price (auction or first trade) uncertain; not fully verified; not an official confirmation of NSE opening-auction behaviour. d = 10% UNAPPROVED (cross-check only) | NSE field specification (if obtainable); V8; implementation and tests | Section 4, D6, D25 |

### Dependency notes
- **D8 goes with D21, D24 and D25.** C5's handling of CA exits is D21; C4's rules are D24 and D25. D8 can be approved together with them or after them. **[Revision 17: D8, D21, D24 and D25 (core) are now all approved. D25-BE (not approved), the D21-RC entries and every D18 value remain open.]**
- **The official start needs D9** (F6): C1 is mandatory and needs the D9 methodology.
- **D13's deadline evidence needs the activity endpoint (unverified) or D14** (F7).
- **C1 depends on D9.** It stays inactive even if 25% is approved, until the D9 methodology is approved.
- **D5 and D26 go together.** K = 5 assumes the supersession rule. **[Revision 16: both approved. The K = 5 expiry exempts CA exits and index-leaver exits (your clarification).]**
- **D5 and D24 are consistent** (Revision 16): D24 rule 4 (retry a failed leaver exit until feasible) is implemented by the D5 exemption. The exemption removes only the expiry.
- **D2 depends on every gate.** No start date can be set before the host exists.
- **D4 depends on a manual filing procedure** (the company's NSE filing as payment-date evidence). Without evidence the receivable stays pending, so the result is conservative, not blocking.
- **D28 and D4 change the forward ledger** (settlement states, receivables) and introduce risk equity (design 17.11). They should be approved together.

### Contradictions and ambiguities resolved
These are listed in design section 16 (X1–X15). The most consequential:
- **X1:** deciding on the eligible set silently redistributed weight.
- **X2:** one suspended member would have VOIDed every session.
- **X3:** the kill switch versus "sells are never dropped".
- **X12:** D4 had been marked ready although the timing was open.

---

## T0: Frozen model preservation

**Delivered** as a downloadable attachment, `aura_linear_frozen_bundle.tar` (81,920 bytes), archive SHA-256 `bbdc40fa24749037b6f2b895b71b98324421a978e75937870153fc35ffac7340`.

| File | Content | SHA-256 |
|---|---|---|
| `linear_seed0.pkl` | The frozen checkpoint (Ridge plus training-fitted RobustScaler) | `73c488c8…178a` |
| `manifest.json` | Phase 3 stage 1 training manifest | `a3b0dfab…718f` |
| `MODEL_METADATA.json` | Model facts, coefficient and prediction digests, environment, code hashes | `8ee75836…992d` |
| `requirements-model.txt` | numpy 2.5.3, scikit-learn 1.9.1, scipy 1.18.1, pandas 3.0.5 | `6eaae0ea…bc64` |
| `requirements-freeze-py313.txt` | Full environment (no credentials; only the repository URL) | `b0d8d674…63ae4` |
| `verify_bundle.py` | Independent verifier: checksums, hash before unpickling, code hashes, coefficients, synthetic predictions | `b98cd06c…c08d` |
| `verify_restore.py` | Original-versus-restored comparison | `5361f7f4…098` |
| `README_VERIFY.md` | Step-by-step verification on Linux, macOS and Windows | `9c05ff92…b292` |

**Verification in the container, after a fresh extraction of the final archive:**
- `verify_bundle.py` gives **ALL CHECKS PASSED** on Python 3.13.18 and on Python 3.12.3.
- The original checkpoint is unchanged (SHA-256 re-checked) and was not deleted, modified or retrained.

**Your local verification (reported 2026-12-07, Windows):**

| Check | Result |
|---|---|
| Archive SHA-256 = `bbdc40fa…7340` | **PASS** (reported by you) |
| All 8 files in `SHA256SUMS` | **PASS** (reported by you) |
| Checkpoint SHA-256 = `73c488c8…178a` | **PASS** (reported by you) |
| Full model load, code hashes, coefficients, synthetic-prediction digest `2a407bcc…01e0` (`verify_bundle.py`) | **NOT VERIFIED on your machine yet** |
| Second persistent copy (D15) | Not confirmed |

**T0 status: PARTLY VERIFIED.**
- Byte integrity of your copy is established.
- That it loads and predicts identically outside this container is **not** yet established.
- The checkpoint in this container is unchanged (`73c488c8…178a`) and has not been deleted or altered.
- It must not be deleted until your full verification passes, a second copy exists and you say so.

---

## D1: Capital (APPROVED provisionally: ₹1,00,000)

**Decision.**
- Simulated capital stays **₹1,00,000, provisionally.**
- The benchmark methodology is **unchanged**: `EqualWeight(0.60, band 0.20)`, monthly, whole shares, floor rounding, residual in cash.
- ₹32,00,000 is recorded as an analysed alternative, **not adopted**.

**Reporting rule (both every session, never merged):**

| Measure | Definition |
|---|---|
| Theoretical reference exposure | 60% by construction (D19: 0.60 × the official NIFTY50 Equal Weight index return) |
| Realised paper-portfolio exposure | Σ (whole shares × close) / equity, plus its breakdown: rounding cash (`BELOW_ONE_SHARE` and fractional residue), excluded-weight cash (D20), and the base 40% cash |

**Known consequences at ₹1,00,000** (2026-12-03 arithmetic; stated so that nobody misreads the results):
- Realised exposure is about **22%** (22.15%). **29 of 50** constituents get zero shares (every price above about ₹1,199).
- Each monthly rebalance will produce about 29 `BELOW_ONE_SHARE` rejections. These are expected, and recorded.
- Round-trip cost per ₹1,200 position is **1.47%**, against 0.26% at ₹38,400, because the flat DP charge dominates. Cost metrics are therefore not comparable with larger portfolios.
- Comparisons with the theoretical reference mainly measure under-investment and the cheap-stock subset. The report must say so.
- This is acceptable for the stated goal of testing the infrastructure. **It is not a test of equal-weight NIFTY 50 performance.**
- **Explicit statement:**
  - This configuration **tests the infrastructure**: data, decisions, fills, accounting, records, anchoring and operations.
  - It **does not reproduce a fully invested equal-weight portfolio.**
  - The theoretical 60% NIFTY 50 Equal Weight reference is preserved as a separate series.
  - Actual whole-share exposure is reported separately.
  - Excluded or unaffordable weight is **not** redistributed (D20).

The full arithmetic (thresholds, robustness, the formula) is retained in Appendix A.

---

## D9: Classification (source APPROVED provisionally; methodology PROPOSED)

**Question: industry or sector?** The constituent file's column is headed "Industry". Its labels are **at the Sector level** of the NSE Indices four-level structure (Macro-Economic Sector → Sector → Industry → Basic Industry).

Evidence from the official March 2022 structure document:

| Constituent-file label (count) | Sector-level name in the official structure? | Industry-level name? |
|---|---|---|
| Financial Services (12) | Yes (IN0501) | No (its industries: Finance, Banks, Capital Markets, Insurance, Financial Technology) |
| Healthcare (5) | Yes (IN0601) | No (Pharmaceuticals & Biotechnology; Healthcare Equipment & Supplies; Healthcare Services) |
| Automobile and Auto Components (5) | Yes (IN0201) | No (Automobiles; Auto Components) |
| Metals & Mining (4) | Yes (IN0103) | No (Ferrous; Non-Ferrous; Diversified Metals; Minerals & Mining; Trading) |
| Information Technology (4) | Yes (IN0801) | No (IT - Software / Services / Hardware) |
| Fast Moving Consumer Goods (4) | Yes (IN0401) | No |
| Oil Gas & Consumable Fuels (3) | Yes (IN0301, written "Oil, Gas & Consumable Fuels") | No |
| Services (2) | Yes (IN0901) | No |
| Consumer Services (2) | Yes (IN0206) | No (Leisure Services; Other Consumer Services; Retailing) |
| Construction Materials (2) | Yes (IN0102) | No |
| Telecommunication (1) | Yes (IN1001) | No (Telecom - Services; Telecom - Equipment & Accessories) |
| Capital Goods (1) | Yes (IN0702) | No |
| Power (2) | Yes (IN1101) | Also an industry name (IN110101) |
| Consumer Durables (2) | Yes (IN0202) | Also an industry name (IN020201) |
| Construction (1) | Yes (IN0701) | Also an industry name (IN070101) |

**Conclusion.**
- All 15 labels exist as Sector names. 12 exist **only** at Sector level, and none exists only at Industry level.
- So the labels are consistent with the **Sector level (22 sectors)**, despite the column heading.

**Revision 4: verified against the current structure.**
- The **July 2023** structure document (the latest found on NSE's site; hash above) has 12 Macro-Economic Sectors, 22 Sectors, 59 Industries and 197 Basic Industries, matching NSE's web page.
- All 15 constituent-file labels appear as Sector names in it.
- 12 appear only as Sectors. Power, Consumer Durables and Construction are also Industry names.
- None appears only as an Industry.
- **The conclusion holds on the current structure.**

**Terminology (used strictly from now on):**

| Term | Meaning |
|---|---|
| **Sector** | Level 2 of the NSE Indices structure (22 values) |
| **Industry** | Level 3 (59 values). **Not** what the constituent file's "Industry" column contains, despite its heading |
| **Basic Industry** | Level 4 (197 values) |
| **Classification group** | The label the C1 control groups by. Provisionally = the constituent-file label, read as a Sector. Used instead of "sector cap" until the methodology is approved |

**Not verified:**
- **Effective date.** The July 2023 PDF has no effective-date text. A search snippet suggested the March 2022 structure took effect on 31 March 2022, but I did not open the source behind it.
- NSE's page says the structure is reviewed annually and that a company is re-classified after its annual report or a corporate event. **A post-2023 revision cannot be ruled out.** "Latest found" is not the same as "current". The definitive confirmation is an NSE Indices statement or a newer document; one should be obtained and recorded before approval.
- There is no per-company effective date and no history in the constituent file.
- Which level the file reports is inferred from label matching; the file does not state it.

**Until you approve the classification methodology:**
- The control is the **"classification-group exposure limit (NSE Indices Sector level, provisional)"**.
- It is **inactive**, with no threshold. 25% remains unapproved (D18).

**Approval would need to cover:**
1. Using the constituent-file labels as Sector-level groups.
2. The structure document version: July 2023 (verified; hash above). Plus a confirmation from NSE that it is current, or a newer document.
3. A daily stored snapshot from before the start.
4. The unmapped rule: an unlisted constituent forms its own group "UNMAPPED", is not exempt, and raises an incident.
5. That a label change is applied from the snapshot date forward, never back-dated.

---

## D10: Drawdown (APPROVED behaviour; thresholds unapproved)

| Item | Decision |
|---|---|
| Equity | Paper-portfolio closing equity on the **official** chain: cash plus whole shares × official raw close, net of all simulated costs, including credited dividends. Warm-up and rehearsal records are excluded |
| Equity (Revisions 5–6, **proposed refinement, pending**) | **Dual trigger:** halt if drawdown on risk equity **or** on reported equity ≥ θ; recovery needs both < θ_recover (design 18.4). More restrictive only. Your approved behaviour (halt buys, sells allowed, manual reset) is unchanged |
| Peak | Running maximum of official closing equity from genesis (the initial capital). **Never reset** |
| Drawdown | DD_t = 1 − E_t / Peak_t, computed after the session's accounting check passes |
| Trigger | DD_t ≥ θ at a close. **θ unapproved** (proposed 15%); the control is disabled until approved |
| Effect | **All new buys blocked** (including rebalance top-ups) from the decision at that close. **Sells remain permitted**: trims, index exits, corporate-action exits (CA-X) |
| Existing positions | Held. No forced liquidation |
| Manual reset | A review note (cause; data, accounting and chain checks), then `aura forward risk-reset --control drawdown --approval-ref <ref>`, which writes a `risk_reset` record. It is refused if the kill switch is active, the chain is unverified, an accounting check failed, data is stale, or DD_t ≥ θ_recover |
| Recovery | Buying resumes only when **both** DD_t < θ_recover at a close **and** a valid `risk_reset` record exists. **θ_recover unapproved** (proposed θ − 5 pp) |
| Separation | It is an emergency restriction applied by the risk overlay. The benchmark methodology is unchanged, every blocked order is recorded as a deviation, and the theoretical reference is never affected |

---

## D11: Session counting (APPROVED)

| Term | Definition |
|---|---|
| Scheduled exchange session | A date on which NSE's capital-market segment trades, per the official calendar (the existing `trading_calendar` rule, including officially announced special sessions) |
| Valid evaluation session | A scheduled session T whose decision record: (a) passed the data and staleness checks; (b) passed the accounting check; (c) was hash-chained; and (d) was anchored with trusted push-time evidence before 08:45 IST on the next scheduled session. Kill-switch and halted sessions are valid when (a) to (d) hold |
| VOID, operational | Fails (b), (c) or (d) for a reason on our side. Its committed orders are cancelled. Fills of orders anchored the previous day are still recorded |
| VOID, data unavailable | Fails (a) because an official input was not published or was invalid by 06:30 IST. Counted separately |
| Missing data | No new decisions. Positions are valued at the last valid close and flagged. Shadow predictions are not produced, and the session is excluded from IC. The portfolio return series keeps the day |
| Operational failure rate | VOID(operational) / scheduled sessions. Target ≤ 2%. **Proposed (needs approval):** > 5% or 3 in a row triggers a validity review; > 10% makes the evaluation COMPROMISED |
| Length | Ends at the **500th valid session or the 525th scheduled session**, whichever comes first. If short, it is INCOMPLETE, is reported with its actual N, and is **never extended** |
| Labels | The 11 scheduled sessions after the end supply shadow labels only |
| Session-250 audit | At the 250th valid session or the 263rd scheduled session, whichever comes first. Integrity only |

---

## D13: Anchors (APPROVED: separate private repository; execution BLOCKED)

| Item | Design |
|---|---|
| Location | A new private repository (for example `aura-forward-anchors`) holding the `forward-ledger-anchors` branch. Reason: GitHub deploy keys are repository-scoped, so the host's write key can never reach `AURA_Trade_AI`. **The code repository's settings and protections are not changed** |
| Your actions | Create the repository; add the host's deploy key (write) to it only; protect `forward-ledger-anchors`: block force pushes and deletion, require linear history, optionally require signed commits |
| Content | One new file per session, `anchors/YYYY/YYYY-MM-DD.json` (hashes, sequence, IST time, clock offset). Corrections are new files. No prices, positions, record bodies or credentials |
| Duplicate rejection | The runner fetches first and refuses an existing session file. Each commit may only add one file. The verifier fails on any modification, deletion, duplicate, non-linear history or hash mismatch |
| Deadline evidence | GitHub's server-recorded push time (repository activity REST endpoint, stored in an `anchor_receipt`) plus the recommended RFC 3161 token (D14). Commit dates are not trusted. No trusted timestamp by 08:45 IST means VOID. **The endpoint's availability for the new repository must be verified on the host** |
| Recovery | Retry every 5 minutes until the deadline, then VOID and push marked late. Repository loss: the chain and backups keep the hashes; the RFC 3161 tokens keep independent time evidence. A detected history rewrite is an incident and triggers a validity review |

---

## D17: Forward database (APPROVED; execution BLOCKED)

| Item | Design |
|---|---|
| Separation | A new `aura_forward` database on the persistent host, with marker table `forward_dataset`. `aura_real` and the sealed database are not modified or extended. Forward code refuses unmarked databases, and the sealed guards stay in force |
| Warm-up data | 2026-06-01 to the day before genesis, **re-ingested from official sources**. The overlap with `aura_real` is cross-checked by row hashes, never edited |
| Permitted uses | Look-back history (the shadow model needs about 55 sessions); system testing and rehearsal |
| Prohibited uses | Tuning the model; choosing or changing benchmark parameters; setting thresholds; changing the protocol |
| Record separation | `chain_kind` is REHEARSAL or OFFICIAL. Rehearsal chains have their own genesis, storage and partition; they are never anchored officially and have no metric functions. The official genesis is written only by the start guard after approval. The final evaluator accepts OFFICIAL only |
| Note | Fold C's test range (2025-12-05 to 2026-12-03) overlaps the warm-up period, which is a further reason nothing in it is ever scored for performance |

---

## CA-X: When a required pre-ex-date exit cannot execute

**Status (Revision 16): PENDING USER APPROVAL** (status table row CA-X). D21's approval does not approve these rules. The parts already covered by other decisions are listed in the status row.

**Principle:** an exit is an **attempt**, never an assumed fill. Nothing changes cash or shares except evidenced simulated fills and verified corporate-action entries.

### Scheduling (replaces "exit two sessions before the ex-date")
1. At the **first** decision close at which a held security has a known UNRESOLVED event with ex-date E (section 5.2 of the design), a full sell is committed for the next open. Status `CA_EXIT_PENDING`, reason `ca_unresolved_exit`. Exiting at the first opportunity gives the most attempts before E.
2. Each scheduled session before E: if not filled, the order is re-committed. **CA exits are exempt from the K = 5 expiry (D5).**
3. Each attempt is recorded with its cause and evidence: file hashes, the band row, the price row or its absence.

### Failure causes (each recorded; no cash or share change)

| Cause | Detection | Handling |
|---|---|---|
| Market closed (unscheduled closure) | The session is absent from the official calendar or bhavcopy | No attempt. Next session. If the exchange moves E, the newly **verified** E applies. If no verified E is available, the event's ex-date is UNKNOWN and attempts continue |
| Security suspended or no price | No bhavcopy row for the security | `NOT_TRADABLE`. Retry |
| Opening price unavailable or invalid | Open missing, zero, or outside the session's high/low | **No fill at any other price** (no substitution by the close). `NO_VALID_OPEN`. Retry |
| Lower band hit or locked **[SUPERSEDED (TB8): `bh` is audit only; see the next row]** | `bh` L, or a locked session (section 4.2) | `BAND_BLOCKED`. Retry |
| Open at or within one tick of the lower limit (D29-R, design 26.3) | open_S ≤ L + τ, with L from `PricRg` and τ from `BidIntrvl` in `NSE_CM_security_<T>` | `BAND_AT_LIMIT_OPEN`. Retry |
| Band evidence missing, invalid, late or unanchored | D29-T (design 24.1.3, 26.2) and D29-R (26.3); C4 (6.5, corrected by TB8). Formerly "Section 4.3" | `BAND_EVIDENCE_UNAVAILABLE` (formerly `UNFILLED_BAND_EVIDENCE_UNAVAILABLE`; same outcome). Retry |
| Liquidity | Order above 1% of traded quantity | Partial fill; the remainder retries |
| Decision VOID | Section D11 | The previously anchored exit can still fill. The next valid decision re-commits |
| Kill switch active | `kill_switch` record | ~~**D21 (pending your approval; see section D21):** (a) absolute, or (b) a carve-out for CA exits, **except** when the trigger was chain, integrity, clock or data failure~~ **[Revision 16: D21 option (b) APPROVED.** The carve-out applies only under a manual kill switch with a listed non-integrity reason code (D21-RC; entries pending, so none yet) in a non-VOID session. Under a chain, clock, data-validity or accounting integrity trigger, committed CA exits are cancelled and none are committed (design 17.7).**]** |

### Held through the ex-date (all attempts failed)
- **State `HELD_THROUGH_UNRESOLVED_CA`.** Shares and cost basis are unchanged. No ratio is invented. Nothing is back-dated.
- **Valuation from E:** shares × the official **raw** close. The entitlement (bonus or split shares, rights, demerged shares, unverified dividend) is valued at **zero**. This **understates** equity, which is conservative.
- The raw price change on E is recorded as an informational `unrecognised_entitlement_flag` with the amount of the price move. It is not booked as an adjustment.
- **Exits continue** at each open after E (`ca_unresolved_exit_post_ex`) until filled. Proceeds at the raw price are real simulated cash and are fully reconciled.
- **Later resolution.** If the event is later resolved with a verified ratio or entitlement:
  - a `ca_resolution` record recognises it **from the resolution date forward**, booked as the separate line "late-recognised entitlement";
  - the earlier records are never modified;
  - demerged shares are credited only if the new entity lists and the ratio is verified, valued from listing, and sold at the next feasible open if not a NIFTY 50 member;
  - a dividend without a verified amount is credited only when it is verified.

### Long suspension
See section **D22** (pending your approval).

### Accounting and audit integrity
- Every attempt, failure, valuation flag and resolution is a hash-chained record.
- Reconciliation includes the corporate-action entries.
- Corrections are only ever new linked records.
- Corporate-action exit failures stay in the paper portfolio's results; no session or trade is excluded.
- Reported counts: corporate-action exit attempts, failures by cause, holdings carried through E, stale-valued exposure, late recognitions.

### Tests (synthetic)
- An exit fills on the first attempt.
- Each failure cause above gives the right reason code and no cash or share change.
- Retries continue past K = 5.
- Held through E: valued at the raw close, entitlement zero, no ratio applied.
- Post-ex exit fills.
- Late resolution is booked forward only; earlier records are byte-identical.
- Kill-switch behaviour under D21 (a) and (b).
- Long suspension under D22 (a) and (b).
- Reconciliation holds throughout.
- The historical gateway's tests are unchanged.

---

## D21: Corporate-action exits during the kill switch (APPROVED: option (b) with the integrity override, 2026-12-08)

*(Heading until Revision 15: "PENDING USER APPROVAL". The options table below is kept as written.)*

**Situation.**
- The kill switch (C5) is active.
- A held security has an unresolved corporate action whose ex-date E is approaching.
- The CA-X rule wants to sell it before E.

| Option | Behaviour | Consequences |
|---|---|---|
| **(a) Absolute kill switch** | All orders are cancelled (`CANCELLED_KILL`), including CA exits | Simplest and fully "stopped". The position may be **held through E**, which gives `HELD_THROUGH_UNRESOLVED_CA`, valuation at the raw close, entitlement zero, and later recognition. Equity is understated and the accounting is more complex. If the kill switch was raised *because of* data or chain doubt, no orders are made on doubtful evidence |
| **(b) CA-exit carve-out (recommended)** | CA exits keep being committed and attempted. Every other order is cancelled. Each CA exit during the kill switch is recorded with `kill_switch_exempt=ca_exit` | It only **reduces** exposure, so it never loosens risk. It avoids unadjustable holdings. **Condition:** the carve-out applies **only** when the kill switch's trigger is *not* chain, integrity, clock or data-validity failure. With a compromised chain or data, **no** order is committed (it falls back to (a)), because no evidence can be trusted. **[Revision 16, D21 clarification 3: the wording is aligned to "chain, clock, data-validity or accounting integrity" (design 17.7). The carve-out also needs a listed non-integrity reason code (D21-RC) and a non-VOID session.]** |

**Requirements under either option:**
- Fail closed.
- A conflict between the kill-switch flag and the chain state means active.
- Exits are attempts, never assumed fills.
- Tests for both options are in design section 6.8.

~~**Status: not in effect** until you choose.~~

**Revision 16: APPROVED, option (b), with the integrity override (design 17.7).** The four clarifications:
1. **Reason codes:** a closed list of manual non-integrity reason codes (row D21-RC). Its entries are **PENDING your approval**, and none are proposed. Any code outside the list, and a missing code, fails closed as integrity class.
2. **Triggers:** the automatic triggers are design 6.6's (accounting failure, chain-verification failure, state- or risk-state reconstruction mismatch, anchor-repository history rewrite). Clock and data failures VOID the session under C4, and repeated VOIDs go to D11 review. Neither is an automatic kill-switch trigger.
3. **Wording:** the integrity categories are "chain, clock, data-validity or accounting integrity" throughout.
4. **Committed CA exits:** they are cancelled (`CANCELLED_KILL`) when an integrity-class kill switch fires.

CA exits continue only under a qualifying manual non-integrity kill switch, in a session that is not VOID. **CA-X stays a separate pending decision.** Index-leaver exits are not covered by the carve-out.

---

## D22: Suspension of 20 or more sessions (PENDING USER APPROVAL)

**[Revision 16, DC4: this section is SUPERSEDED as the statement of the proposal. It shows the Revision 3 choice, kept below as history. The current proposal, still PENDING and not decided, is the one in the status table row D22 and in design 17.9, 18.4, 19.1, 19.2 and 20.2:]**
- last valid close in **reported equity**, and zero in **risk equity**;
- running-maximum peaks that never reset;
- a recorded maximum drawdown that never decreases;
- resumption cannot lift a C3 halt;
- attribution of stale entries and resolutions;
- both equities reported side by side;
- the 20-session review stays a record (outside D18; Revision 15).

Option (b) below (write down at 20 sessions) is kept as the alternative, not recommended. **Nothing about D22 is decided.**

**Provisional proposal (a): keep the last valid close, with explicit warnings.**

| Element | Rule |
|---|---|
| Valuation | Shares × the last valid official close. No price is invented, no write-down, no write-up |
| Flag | From the **first** missing session: `STALE_VALUATION` on the position, with a `stale_sessions` count |
| Reporting | Every session: "stale-valued exposure" (₹ and % of equity), the number of stale positions and the maximum stale age, shown separately from the realised exposure |
| At 20 consecutive missing sessions | Incident `LONG_SUSPENSION`, plus a **validity review**: the reason for the suspension (NSE circular), the expected resumption, the materiality (stale-valued exposure ÷ equity), and a recommendation. The review is a record; it does not change the valuation by itself |
| Any later change of method | Only by a new approved record, applied **forward**, never back-dated |
| Orders | Sells are attempted at each open (CA-X style); buys are blocked for that security (`NOT_TRADABLE`) |
| Resumption | The first valid close replaces the stale value. The jump is shown in that session's return, with the flag cleared |
| Delisting | The position is valued at zero from the delisting effective date unless a verified exit or settlement price exists, then recorded as a realised loss |

**Consequences of (a):**
- It **can overstate** equity if the security resumes lower.
- The stale-valued exposure metric makes this visible.
- At ₹1,00,000 a single position is about 1.2% of equity, so the materiality is small.

**Alternative (b): write down to zero at 20 sessions.**
- Conservative.
- The threshold is arbitrary, and any later resumption causes a large artificial gain.

**Status: not in effect** until you choose.

---

## D8: Mandatory risk controls (APPROVED 2026-12-07: C1–C5 specifications, mandatory status, L1/L2/L3 layers; no D18 value)

*(Heading until Revision 15: "PENDING USER APPROVAL".)* **Layer mapping (Revision 16, design 17.6):** L1 = CI tests on synthetic data; L2 = rehearsal drills on the REHEARSAL chain, **including the SCENARIO chain** as a sub-layer; L3 = production activation (a PRODUCTION profile matching APPROVED D23 records), which needs D18 approval and G5. Every threshold below stays UNAPPROVED and INACTIVE.

The full specification is in design section 6. This summary is not a substitute for it.

| Control | Formula and period | Trigger → effect | Reset | Threshold (all UNAPPROVED, INACTIVE) |
|---|---|---|---|---|
| C1 classification-group exposure | P_g = Σ_{i∈g} shares × close / equity at T's close; checked per buy at the decision | Blocks any buy that would make P_g > κ. Sells untouched | Per decision (stateless) | κ = 25% proposed; **also needs D9** |
| C2 weekly loss | L = 1 − E_t / W, on **risk equity** (design 17.11); W = last official close before the ISO week (IST); the genesis week uses W = capital | L ≥ λ → buys blocked for the rest of the week; carried buys cancelled | Automatic at the next week's first decision | λ = 4% proposed |
| C3 drawdown | DD = 1 − E / Peak on **risk equity**; the peak is never reset | DD ≥ θ → buys blocked | Manual `risk_reset` and DD < θ_recover (D10) | θ = 15%, θ_recover = θ − 5 pp proposed |
| C4 stale data | Inputs dated T and published by 06:30 IST; membership verified through T+1 (D24); per-security coverage (D25); clock offset ≤ 1 s. **TB8:** execution evidence for S is `eq_band_changes_<S>`, the `sec_list` published after T's close and `NSE_CM_security_<T>`, all anchored before 08:45 IST on S, failing closed (design 6.5); `bh` is audit only | VOID, or per-security `NO_PRICE` | Automatic, per session | 06:30, 3 members, 1 s: proposed |
| C5 kill switch | A manual or automatic trigger. ~~(chain, clock, accounting, repeated VOID)~~ **[Revision 16, aligned to design 6.6: automatic = accounting failure, chain-verification failure, state- or risk-state reconstruction mismatch, anchor-repository history rewrite. Clock and data failures VOID the session (C4); repeated VOIDs go to D11 review (R1, pending)]** | All orders cancelled, subject to D21 (approved, option b, integrity override; design 17.7) | Manual, with an approval record (D23, pending) | — |

**Invariant (restrict-only):**
- A control can only remove or cancel orders, or VOID a session.
- No control ever adds exposure, raises a limit, re-routes weight or loosens an existing restriction.
- Removed weight stays as cash.
- Failures (missing state, an unreadable threshold, a corrupt record) fail closed, which means the control acts.

An inactive control logs what it *would* have done (`shadow_trigger`) with no effect, so the rehearsal can show its behaviour without activating it.

**Test categories (design 6.8):** normal operation, each breach, stale data, missing data, restart in the middle of a state, kill switch, interactions, restrict-only property tests.

---

## D23–D28: New items (Revision 4)

| ID | Item | Proposal | Why it is needed |
|---|---|---|---|
| D23 | Approval records | Immutable, hash-chained `approval` records with decision ID, approved value, document SHA-256 or commit, approver, verbatim text, times, RFC 3161 token, optional approver signature, and a forward-only amendment rule (design 17.2) | Without it, "approved" is not machine-checkable |
| D24 | Membership updates | Point-in-time table keyed by security and ISIN; universe at T = members effective at T+1 as known at T; late discoveries are corrected forward only (design 17.3). **[APPROVED 2026-12-08, with its clarifications and leaver rules; see the status table]** | Survivorship bias and retroactive edits are otherwise possible |
| D25 | Price coverage | A missing member gets `NO_PRICE`; ≥ 3 → VOID. Evidence: at most 1 untradable member at a time in 972 accepted sessions (design 17.4) | Replaces "any missing → VOID" (X2). **[Revision 17: superseded by the D25 approval (status table; design 18.1, 19.1, 30): classes, with n_gap ≥ X → VOID. X = 3 is unapproved]** |
| D26 | Supersession | When a new decision targets a security with a carried order, the carried order is marked `SUPERSEDED` and the new order replaces it. Never two live orders for one security | X10 |
| D27 | Fractional entitlements | A verified bonus or split giving fractional shares: floor to whole shares; the residue is recorded as "unrecognised fractional entitlement" (no cash-in-lieu assumed) | X11 |
| D28 | Same-day proceeds | **Revision 5:** settlement-aware ledger (T+1); no same-day reuse; separate states for unsettled proceeds, buying power and withdrawable cash (design 17.5) | E7; realism takes priority over `Engine.run` equivalence |

---

---

## D29 evidence register (Revision 11)

| Source | Reference | SHA-256 |
|---|---|---|
| SEBI Master Circular, Chapter 1 Trading (July 2021) | Paras 2.3.1, 2.5.1–2.5.3, 18.1.3, 18.1.8 | `6b72ebc9704bb38fe8203964bfa7d9a4c329aec434da61367575bdd24f6f7152` |
| NSE/FAOP/62241 | 30 May 2024, effective 3 Jun 2024 | `51d691bd03a5621cc003b45783b9d38df8e35da5e22519b5b8a4f7288ce86d34` |
| NSE/FAOP/63405 | 14 Aug 2024, effective 19 Aug 2024 | `225cdb6944320edaab36aad74136b7b79029ee9d25b7c2c1f6415a17b5d4a448` |
| NSE/FAOP/64627 | 18 Oct 2024 | `ad1f75a8272a624bcd26095c4927b4119740a0c327a32bec4859697d5187ab9f` |
| NSE/FAOP/64995 (144/2024) | 8 Nov 2024, effective 18 Nov 2024 | `874be3c8758a3b8c87b7b43c23c75886dddbd01a8d3ea1e5ea3a46207a8651c3` |
| NSE/CMTR/62174 (66/2024) | 24 May 2024, effective 10 Jun 2024 | `073c209b8f9d181841afc15e77a053156fe1502f9ed012547e44dc639507f1a0` |
| NSE/CMTR/67133 (33/2025) | 13 Mar 2025, effective 15 Apr 2025 | `8b26e35e148ff1301a4fe12a16170f2af394156271a86ed7943548a96b38589e` |
| NSE F&O pre-open FAQ | Updated 3 Nov 2025 | `444b7b7a85967af57e8158a30db621db26b82d5044dd8c731e38c695466ec3a5` |
| `sec_list.csv` (anchor) | Fetched 2026-12-07 | `675f8491467a4efd5303d407c11d93b62e924a1f3d83078cfd33731bd12c222f` |
| 973 `eq_band_changes` files (2023-01-02 → 2026-12-07; 13 May 2024 is 404) | Hash list | `5cc426d1851d5ec57bd06676058e4b4dc97cc96843abcdcd5ca02aba95e2299c` |
| PR160625.zip (BAJFINANCE ex-date base) | 16 Jun 2025 | `342dcb3c97f3d5cbda4c64cec8288bc4fec79d31cfd9e2536c21f6254559a49a` |
| **Revision 12 additions** | | |
| NSE/MSD/60677 (Circular Ref. 08/2024) | 14 Feb 2024: special live session 2 Mar 2024, maximum 5% band for all securities, no flexing, revert from the next trade date | `04b67f39314bae95672d86497c28cbed6cea698ad6f029ba47ef74feb9f6da91` |
| NSE/MSD/61893 (Circular Ref. 40/2024) | 7 May 2024: the same for 18 May 2024 | `2483f60d67c34231d6fd25024cf5767c031b234196a7a475535d434cd4e758c8` |
| `eq_band_changes_02032024.csv` | All 50 members No Band → 5; Last-Modified 2024-03-01 14:46:28 UTC | `a0ea80a346c799ee2891e4aae997b4559766a0d5a0fa4d94014a047718a46a52` |
| `eq_band_changes_04032024.csv` | All 50 members 5 → No Band; Last-Modified 2024-03-02 12:50:06 UTC | `4cacd07193be62e55edf55d5d4d5fa1d55be4ffe377d8ed4e2e688793163190b` |
| `eq_band_changes_18052024.csv` | All 50 members No Band → 5; Last-Modified 2024-05-17 14:00:31 UTC | `e1e0a0583300ac21c32f98f47afb5fe9743a7229bfc9843f5c8aee74672f6ec5` |
| `eq_band_changes_21052024.csv` | All 50 members 5 → No Band; Last-Modified 2024-05-18 11:05:06 UTC | `d546ef997c2f1ab37aecbd1798d9463d425fe34b40a20982f7c168dfba35a592` |
| `eq_band_changes_07122026.csv` | 253 rows; Last-Modified 2026-12-04 14:46:08 UTC; its "To" values equal the anchor sec_list | `d95cd86856a48e2d489b77d7f59c47f4140fd1e26ebb8e9365c179cd9af5946e` |
| `eq_band_changes_08122026.csv` | 6 rows; Last-Modified 2026-12-07 12:48:09 UTC | `f5280e7adad2a29f6811bb5c1b646a600fe1e5db6d87a9e33bde7ab8d49c4859` |
| `sec_list.csv` (8 Dec state) | Last-Modified 2026-12-07 12:48:12 UTC; differs from the anchor exactly per the 08122026 file (SALASAR via series EQ → BE) plus 14 removals and 6 additions | `1d7de182cd1dc8ff6fd23c46f4ee2da7f78cc19a70269dd845b7061e5fcb519f` |
| Last-Modified of all 973 change files (sorted list) | HEAD requests on 2026-12-07; 968/972 on the previous session's evening; 3 re-uploaded after their session | `59431a569bfca4d87142f78d33f8a0e78881acf74fbb0f6e46e892c323cb9880` |
| `fo02JAN2023bhav.csv.zip` (F&O bhavcopy) | HDFC FUTSTK (3 expiries) and 320 OPTSTK rows | `39233653101651ffad816ba2fc04d71f5b3e457e053ef8b5a0d043c524e9f7fc` |
| `fo12JUL2023bhav.csv.zip` (F&O bhavcopy) | HDFC FUTSTK (3 expiries) and 308 OPTSTK rows | `c91c6d6359a476c320a9098966ba1f493885ee90f13f96a24dd28b02fe05675b` |
| `members_by_date.csv` | 48,737 member-sessions over 972 sessions (835 × 50 + 137 × 51) | `f41324703817e853ae55934109d17ee5212c40eb0835848aaf25c5396081f59a` |
| **Revision 13 additions** | | |
| `NSE_CM_security_<D>.csv.gz`: 704 files, 2024-02-05 → 2026-12-07 (manifest of per-file SHA-256 and Last-Modified) | `PricRg` and `BidIntrvl` for session N after D; 702/704 published between D's close and N's open | `fb062b883f076ca40f10fd06c71eeffd342e6ddd5684263bbfd2009f94e689ea` |
| `NSE_CM_security_03122026.csv.gz` | Example: CIPLA 1,317.60–1,610.40 around the 3 Dec close of 1,464.00; Last-Modified 2026-12-03 13:22:03 UTC | `1c565f40e98ab627ad61f6e03e2db412689599d13bb91418244b11326af496f1` |
| `NSE_CM_security_05022024.csv.gz` | **Exception 1:** for session Tue 6 Feb 2024; Last-Modified **2024-02-07 14:20:02 UTC (19:50:02 IST)**, after that session | `2cf7ff623a4f650aa9f1a4f3244602bfac43a34e02174e5f2dd40a157a3b116a` |
| `NSE_CM_security_06022024.csv.gz` | **Exception 2:** for session Wed 7 Feb 2024; Last-Modified **2024-02-07 14:20:02 UTC (19:50:02 IST)**, after that session | `3861f45b155b85e3ef895199765c3f9ab5cec7f6bbbed276d98c4116cb13a3f2` |
| `NSE_CM_security_07022024.csv.gz` | Context: for session 8 Feb 2024; the identical Last-Modified 2024-02-07 14:20:02 UTC (on time) | `ef5ffe3f9987d5f550dcfa993dfa3ccd008267427d14e28b52777d973693c804` |
| `NSE_CM_security_07122026.csv.gz` | Ranges for 8 Dec 2026; Last-Modified 2026-12-07 13:47:02 UTC | `5cf64000fc264188ef369524b3cba2fa62d9bb468e82868478c8cc22f1dc0f59` |
| D6 harness (scratchpad, not in the repository) | 13 cases a–m against the unchanged `Engine._buy` | `e66ef8b82977db5c448b13be519cdf5632445e3c1ef6c770bc4621f4e6be32ea` |
| D6 harness output | 20/20 checks pass | `70aadcbd38dcf09a74d242d81d070df8410aa1dd8549d95f1cdd2d40493dbac7` |
| V4 verification script | Reproduction of every member range | `ab8fe538c7860945098aab15ca4ae4a296a669a85ac60401a5c915aafb015596` |

The files are stored in the session scratchpad, not in Git. On the host they are re-fetched and their hashes compared.

---

## Recorded user decisions

| Date | ID | Decision | Your text (verbatim) |
|---|---|---|---|
| 2026-12-07 | D3 | **APPROVED** | "D3 — APPROVED: Approve EqualWeight(0.60, b = 0.20) with the relative ±20% target-value band, monthly rebalancing, whole-share floor rounding, residual cash, and no redistribution. Preserve the existing code's exact execution and rounding behaviour." |
| 2026-12-07 | D6 | **CONDITIONALLY APPROVED** | "D6 — CONDITIONALLY APPROVED: Approve the previous-session-volume liquidity-cap formula. Keep p = 1% unapproved under D18. Before finalising the wording, explicitly define: CA ratio as post-action shares per pre-action share. How the action and its effective ex-date are verified. How the cap is calculated for each carried order on subsequent sessions. How zero-share caps and partial fills are recorded." |
| 2026-12-07 | D6 | **DESIGN APPROVED — implementation and permanent repository test verification pending** | "D6 — Liquidity execution: DESIGN APPROVED. Record D6 as: Design approved — implementation and permanent repository test verification pending. Requirements: Accept the revised RV/RV′ execution formula and its documented operation order. Preserve the existing execution engine's behaviour. Record the 13 scratchpad cases and 3,000 random comparisons as reported design-validation evidence. Clearly distinguish scratchpad validation from permanent repository tests. Permanent repository test coverage remains a prerequisite before implementation can be considered verified. Do not change the liquidity participation threshold. `p = 1%` remains unapproved under D18. Do not implement the liquidity layer." |
| 2026-12-07 | D29-T | **ACCEPTED** | "D29-T — File timing: ACCEPTED. Record D29-T as accepted. Requirements: Retain the rule that the band-change file dated D governs session D. Retain the anchored-fetch requirement before the next session's cut-off. Retain the fail-closed behaviour for missing, invalid or late-replaced files. Explicitly identify the two security-file publication exceptions reported in Revision 13. For each exception, record its date, actual publication evidence, affected session and whether the proposed forward rule would have rejected that session. Do not treat historical HTTP Last-Modified timestamps as proof of original publication time." |
| 2026-12-07 | D29-R | **CONDITIONALLY APPROVED (paper-trading simulation design only; NOT live trading or broker execution)** | "D29-R — CONDITIONAL APPROVAL. Record D29-R as: Conditionally approved for paper-trading simulation design only. Not approved for live trading or broker execution. Conditions: Document that the authoritative definitions of `PricRg` and `BidIntrvl` have not yet been independently confirmed from an NSE field specification. Document the uncertainty over whether the official opening price represents the pre-open auction result or the first continuous-market trade. Retain the fail-closed rule whenever the NSE security file is missing, invalid, stale or inconsistent. Preserve all remaining limitations and evidence references. Do not describe the design as fully verified or as an official confirmation of NSE opening-auction execution behaviour. Do not expand the approval beyond paper-trading simulation." |
| 2026-12-07 | D6, D29-T, D29-R | **RELAYED REVIEW DECISION (Revision 13; superseded by your decisions above)** | "ChatGPT reviewed Revision 12 (D6 formula mechanics, D29-T file timing, D29-R). Its decision: approve D6's revised execution mechanics once the 13 D6 tests pass (p=1% stays pending separately), accept the new D29-T file-timing rule, and keep D29-R pending until V4 (the NSE daily security file giving each security's tick size) is obtained and verified. Next action requested: provide the actual execution results for all 13 D6 tests, and obtain the missing NSE tick-size evidence (V4). No implementation, commit, or push is authorised yet." |
| 2026-12-07 | D11, D18, G4 | **CLASSIFICATION DECIDED (Revision 15; no value approved or activated)** | "Classify the following under D11: R1: Operational VOID threshold. R2: COMPROMISED threshold. R3: 13-VOID warning." "Classify these two proposed parameters under D18: 50% bhavcopy row-count test. 5-session classification-snapshot staleness." "The 20-consecutive-session rehearsal belongs under G4, as a paper-trading entry criterion." |
| 2026-12-07 | D11, D18, G4 | **RELAYED CLASSIFICATION (external review; confirmed and superseded by your Revision 15 decision above)** | "Decision 1 (R1-R3 and the 13-VOID warning): classify under D11 - validity and integrity rules (not D18). Decision 2 (the three [P] parameters): the 50% bhavcopy row-count threshold and the 5-session classification-snapshot staleness go under D18; the 20-session rehearsal length is a G4 entry criterion, not D18." |
| 2026-12-07 | D4, D5, D26, D7, D27, D8 | **APPROVED** (Revision 16 records them; dated by your message) | "D4: APPROVED" "D5: APPROVED" "D26: APPROVED" "D7: APPROVED" "D27: APPROVED" "D8: APPROVED" "D5 and D26 must be recorded together. D4 is approved, but preserve the D28 dependency and the requirement for a manual dividend-filing evidence procedure. D8 approval covers the C1–C5 specifications, their mandatory status and the L1/L2/L3 testing layers only. It does NOT approve or activate any D18 production threshold." |
| 2026-12-07 | D5, D26, D8, D4 | **APPROVAL SCOPE CONFIRMED** (your corrections) | "D5 + D26 are already APPROVED by the user. D5 approval includes K = 5 sessions. Do not ask for confirmation again or mark this value pending." "D8 is already APPROVED by the user. Preserve the user's approval of: C1–C5 specifications; mandatory status before official paper-trading start; L1, L2 and L3 testing/activation layers." "D8's approval must remain recorded as APPROVED, with its dependencies explicitly documented: D21 for the CA-exit behaviour; D24 for point-in-time membership; D25 for missing-price behaviour; D9 methodology for C1. These dependencies restrict implementation/completion of the dependent controls. They do not erase the user's D8 approval." "D4 is APPROVED by the user. Preserve its D28 dependency. D28 itself remains pending and must not be marked approved." "CA-X must have a clear status in the decision register. Do not assume that approving D21 automatically approves every CA-X rule." |
| 2026-12-08 | D21 | **APPROVED: option (b), with the integrity override** | "D21: APPROVED by the user — option (b), with the integrity override." "D21 documentation gaps: four clarifications remain outstanding before implementation." "CA-X: remains a separate pending decision." |
| 2026-12-08 | D24 | **APPROVED** | "D24: Approved, T+1 membership, missing constituent file causes VOID, with six clarifications and additional leaver-exit and genesis-seeding conditions." |
| 2026-12-08 | D24 leaver exits | **APPROVED** (rules first given in your test-execution request; confirmed "ALREADY been approved by me"; wording as restated in your Revision 16 authorisation) | "1. Timely announcement: if removal is known before the previous session's cut-off, sell at the open of the last membership session. 2. Late announcement before the effective date: sell at the first feasible open after discovery. 3. Discovery after the effective date: record MEMBERSHIP_LATE and sell at the first feasible open after discovery. 4. Failed exit because of missing prices, band limits or liquidity: continue retrying under the applicable exit rules until feasible." |
| 2026-12-08 | D5 / D24 | **APPROVED CLARIFICATION** (D5 and D24 interaction; the original D5 and D24 records above are unchanged) | "I explicitly approve extending the existing D5 K = 5 carry-over expiry exemption to index-leaver exits." "Corporate-action exits retain their existing exemption from the K = 5 carry-over expiry. Index-leaver exits also receive an exemption from the K = 5 carry-over expiry. If an index-leaver exit cannot execute because of missing prices, band limits or liquidity, it must continue to be retried under the applicable exit rules until execution becomes feasible. This implements the already-approved D24 leaver-exit rule 4. Do not interpret this as permission to bypass other safety, integrity, membership, price-evidence or execution constraints." |
| 2026-12-08 | DC1–DC13 | **DOCUMENTATION AUTHORISED** (not a decision) | "I explicitly authorise you to record my previously approved decisions and perform the required Phase 8A documentation corrections. This authorisation covers documentation changes only. It does NOT authorise G1 implementation." |
| 2026-12-08 | D25 | **APPROVED: core D25, with the stated exclusions and clarifications** (BE-series exits excluded; X and Y not approved; Revision 17 records it, dated by your message) | "D25 — APPROVE CORE D25 with the stated exclusions and clarifications." Scope, as stated in your message (line breaks removed; bullets shown as •): "1. Five classes: • TRANSITION_RESOLVED • TRANSITION_UNRESOLVED • PRE_LISTING • SUSPENDED • MISSING_DATA 2. Mechanical, evidence-based classification using information published by T's cut-off. Evidence must be hashed and stored. No retrospective reclassification to rescue a session. 3. Four counts: • n_gap • n_excused • n_prelist • n_stale 4. Approved trigger forms: • n_gap ≥ X causes VOID. • n_excused + n_prelist ≥ Y causes an incident and validity review, not automatic VOID. • n_stale has no session-validity effect. 5. X=3 and Y=5 remain unapproved D18 parameters. Do not activate or represent them as approved. 6. EQ full-exit evidence process is approved. A full exit may be committed without T's close, but a fill requires valid T+1 official price, identifier mapping, opening-price and band evidence. No estimated, stale or substituted execution price. 7. BE-series exits remain excluded. They are proposed and require TB5 evidence and separate user approval. 8. Preserve D24 point-in-time membership and all approved D24 leaver-exit rules, including the K=5 expiry exemption. 9. NOT_TRADABLE defers an outstanding D24 leaver exit; it does not discard it. 10. Preserve D21 integrity override and all execution-evidence restrictions. D25 creates no kill-switch exception." |
| 2026-12-08 | D25-DC1–DC6 | **DOCUMENTATION AUTHORISED** (not a decision; not G1 approval) | "You are authorised to: • Record this exact approval in the Phase 8A decision register. • Update the pre-implementation design and relevant decision/evidence records to reflect the approved D25 decision. • Make the six D25 documentation clarifications identified in the D25 decision review. • Run read-only documentation consistency audits." "You are NOT authorised to: • Modify source code, tests, configuration, CI, models or datasets. • Implement any Phase 8 task. • Change or activate D18 thresholds. • Approve BE-series exits. • Create a PRODUCTION profile. • Start paper trading or connect a broker. • Commit, push, merge or delete files. • Treat this authorisation as G1 implementation approval." (bullets shown as •) "DC1. Define classification evidence precedence and identifier mapping so one member cannot receive conflicting classes. DC2. Explicitly state that SUSPENDED remains excused only while valid official suspension evidence remains in force. If exchange files show the security has resumed trading but our price row is missing, classify it as MISSING_DATA. DC3. Reconcile D25's NOT_TRADABLE handling with D24 leaver exits. Preserve outstanding exit obligations and retries. Do not discard exits because a security is suspended or pre-listing. Do not invent a fill or bypass the applicable execution constraints. DC4. Make the EQ/BE distinction explicit. EQ exits are within the approved D25 scope. BE-series exits remain unapproved and blocked by TB5 and separate approval. DC5. Confirm that classifications and all four counts are immutable after T's cut-off. Preserve append-only session evidence. DC6. State explicitly that D25 cannot override D21 integrity restrictions, D29 price/band evidence requirements, D5 carry-over rules or D24 leaver-exit constraints." |
| 2026-12-08 | D25-DC1 precedence | **APPROVED** (the order exactly as written in design 18.1, and the conflict rule; Revision 18 records it, dated by your message; not yet in a D23/I14 approval record) | "I explicitly approve Claude's proposed five-step D25 evidence precedence order exactly as written: 1. `TRANSITION_RESOLVED` 2. `PRE_LISTING` 3. `SUSPENDED` 4. `TRANSITION_UNRESOLVED` 5. `MISSING_DATA` The first matching class wins. Conflicting evidence must fall into a class counted in `n_gap` and must create an incident." (line breaks removed) |
| 2026-12-08 | D25-DC1 conflict split | **APPROVED** (the split as written in design 18.1; Revision 19 records it, dated by your message; not yet in a D23/I14 approval record) | "I explicitly approve the exact conflict-classification split proposed in Revision 18: * Mapping conflict → `TRANSITION_UNRESOLVED`. * Any other conflict → `MISSING_DATA`. * Both classifications are counted in `n_gap`. * Both classifications create an incident." (line breaks removed) |
| 2026-12-07 | D29 | **NOT APPROVED / REQUIRES INVESTIGATION** | "D29 — NOT APPROVED / REQUIRES INVESTIGATION: Read the actual price-band implementation and identify precisely which data fields are used to reject opening fills. Determine whether the current same-session band-hit file introduces look-ahead. Propose a point-in-time-safe opening-fill rule using only information available before execution. Do not remove price-band protection without a defensible replacement." |

These are recorded here, in register form, until the host exists. They will be transcribed as D23 records first on the host (F8). Implementation is **not authorised**.

---

## Formal approval checklist (Revision 8)

**How to use it.**
- For each ID, reply **APPROVE**, **REJECT** or **DEFER**, choosing an option where one is offered.
- Each approval becomes its own D23 record. Approvals given before the host exists are recorded here verbatim and transcribed on the host first (design 20.1, F8).
- **Approving an item never approves a D18 value.**

### Part 1: Proposed for approval now

| ID | Proposed value | Reference |
|---|---|---|
| D1 | Capital ₹1,00,000, now **final** (currently provisional); methodology unchanged; reported as an infrastructure test, not a fully invested equal-weight portfolio | Register D1 |
| D3 (**APPROVED 2026-12-07**) | Paper portfolio = whole-share `EqualWeight(0.60, b = 0.20)`; **b relative**: add below 0.8 × target, trim above 1.2 × target, trade back to target; target = 0.60 × E^rep ÷ n tradable members; monthly; floor rounding; residual cash | Design 21.2 |
| D4 (**APPROVED 2026-12-07**) | Dividend = receivable at the ex-date (gross); cash only at the close of the evidenced payment date; pending indefinitely without evidence; never spendable before then | 17.1 |
| D5 (**APPROVED 2026-12-07**, K = 5; leaver exits also exempt, 2026-12-08) | Unfilled orders carried for up to 5 sessions at the original target; CA exits exempt | 3.3, register D5 |
| D26 (**APPROVED 2026-12-07**) | A new decision supersedes a carried order (`SUPERSEDED`) | 3.3 |
| D6 (**DESIGN APPROVED 2026-12-07**; implementation and permanent repository tests pending; design 26.1) | Liquidity cap: floor(p × previous-session traded quantity × min(1, CA ratio)); missing or zero volume → cap 0 (no fill, no substitution); remainders carried per D5; CA exits retried. **p = 1% is a D18 value, not approved here** | Design 21.1 |
| D7 (**APPROVED 2026-12-07**) | ATR stop and 0.5% per-trade risk are not applied to the paper portfolio | Register |
| D8 (**APPROVED 2026-12-07**; SCENARIO is part of L2) | C1–C5 specification, mandatory before start, test layers L1/L2/SCENARIO. **Activates no threshold** | 6, 18.5, 20.3 |
| D10 refinement | Dual trigger on risk and reported equity (either breaches → halt; both below θ_recover plus manual reset → resume); peaks never reset | 18.4, 19.2, 20.2 |
| D11 rules | Cumulative denominator; R1 review (> 5% with ≥ 3 operational VOIDs, or 3 consecutive VOIDs); R2 COMPROMISED (> 10% with ≥ 10), irreversible; R3 warning at 13 VOIDs; R4 INCOMPLETE | 18.3 |
| D14 | RFC 3161 timestamps on anchors and approval records (authority chosen with the host) | 8, 20.1 F7 |
| D16 | Python 3.13.18 on the Linux host; 3.12.3 as the tested alternative; CI on both | 17.8 |
| D19 | Theoretical reference = 0.60 × the official NIFTY50 Equal Weight price index's daily return | 7.1 |
| D20 | No redistribution: the strategy sees all tradable members; excluded weight stays cash | 3.2, 5.5 |
| D21 (**APPROVED 2026-12-08**) | Option **(b)**: CA exits continue during the kill switch, **except** when the trigger is chain, clock, data or accounting integrity (or no reason code) | 17.7 |
| D22 | Stale holding: last valid close in reported equity, zero in risk equity; disclosure interval; 20-session review | 18.4, 19.2 |
| F2 (with D10/D22) | The C2 weekly loss excludes recognition gains booked that week | 20.1 |
| D23 | Immutable approval records (fields, chain, anchor, amendment rules). Signature: **your choice**, sign or don't sign | 17.2 |
| D24 (**APPROVED 2026-12-08**) | Point-in-time membership by security and ISIN; universe = members effective at T+1 as known at T; forward-only corrections | 17.3 |
| D25 (**APPROVED 2026-12-08**: core; BE-series exits excluded) | Classes (TRANSITION_RESOLVED or UNRESOLVED, PRE_LISTING, SUSPENDED, MISSING_DATA); counts n_gap, n_excused, n_prelist, n_stale; trigger **forms** (n_gap ≥ X → VOID; n_excused + n_prelist ≥ Y → review). **X and Y are not approved here** | 18.1, 19.1 |
| D27 (**APPROVED 2026-12-07**) | Fractional CA entitlements floored; the residue recorded as unrecognised | 14 E10 |
| D28 | Settlement ledger (SC, USP, UBO, TDC, ABP, WC, reservations); settlement by the NSE Clearing calendar, fail closed; no same-day reuse; B1–B10 conservative and **unverified** | 18.2, 19.3 |

### Part 2: Pending clarification (not for approval now)

| ID | Open point |
|---|---|
| D9 | Classification methodology. The effective date and currency of the July 2023 structure are **not verified**. **C1, and therefore the official start (F6), depends on it** |
| D12 | Total-return index: investigation only |
| D25-BE | Exits in the BE series (B8). **[Revision 17: still PROPOSED and unapproved. Excluded from the D25 approval; needs TB5 evidence and your separate approval]** |
| D29 | **Revision 14: D29-T ACCEPTED; D29-R CONDITIONALLY APPROVED for paper-trading simulation design only (design 26.3).** Open conditions: NSE field specification for `PricRg` and `BidIntrvl` not obtained; V8 (auction price or first trade) unresolved; limitations V1–V15 (26.4). ~~NOT APPROVED. Revised D29-R (design 24.7) proposed; V1–V13 listed (V4 blocks the start)~~ (superseded) |
| D28-cal | The settlement-calendar source (must exist before any rehearsal that settles trades) |
| B1–B10 | Broker assumptions: unverified; non-blocking because each is conservative |

### Part 3: Infrastructure blockers (they do not block design approval)

- The persistent host (I1), and everything on it: time sync, environment, the `aura_forward` database (D17), warm-up data, network allowlist, monitoring, crash recovery, secrets.
- The anchor repository and deploy key (D13, your action).
- The RFC 3161 authority.
- The backup destination (D15).
- T0: your full model verification and a second copy; host model verification.
- The dividend-filing procedure.
- D2, the start date, after every gate.

### Part 4: Explicitly NOT approved (production thresholds and parameters)

Every item here stays **inactive**, with approval sought separately after the rehearsal (D18).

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

*(Revision 15: this block replaces the earlier Part 4 list. The items are the same, with the two C1 and C4 parameters added; the D11 and G4 items are moved out.)*

---

## Final decision classification (Revision 6; updated in Revision 7: see design 19.4 for the frozen-design checklist)

**Revision 14 update to this classification:**
- D3: APPROVED.
- D6: DESIGN APPROVED (implementation and permanent repository tests pending; p unapproved).
- D29-T: ACCEPTED.
- D29-R: CONDITIONALLY APPROVED (paper-trading simulation design only).

The lists below are otherwise unchanged. Where they name D3 or D6 as "ready", that wording is superseded.

**Revision 16 update to this classification:**
- APPROVED: D4, D5 (K = 5, leaver exemption) with D26, D7, D8, D21 (option b with the integrity override), D24, D27.
- New pending items: CA-X and D21-RC.

Where list 1 below names them as "ready", that wording is superseded. Everything else in the lists is unchanged.

**1. Ready for your approval** (fully specified; none is in effect):
- ~~D3,~~ D4, D5 with D26, ~~D6,~~ D7. *(D3 and D6: superseded, see above.)*
- D8 (the specification and test layering only).
- D10 refinement (dual trigger on risk and reported equity).
- D11 rules R1–R4.
- D14, D16, D19, D20, D21 (option b with the integrity override), D22, D23, D24.
- ~~D25 (classes and rule; not the BE-series item).~~ **[Revision 17: D25 core APPROVED 2026-12-08.]**
- D27, D28.

**2. Still needing clarification:**
- **D9:** the effective date and current status of the classification structure (NOT VERIFIED). C1 stays inactive.
- **D12:** total-return index (investigation only).
- **D25:** BE-series exits. **[Revision 17: still open. Needs TB5 evidence and your separate approval.]**
- **D28:** the NSE Clearing settlement-calendar source.
- **D23:** whether you will sign approvals.
- **D1:** final confirmation at freeze.
- Broker assumptions **B1–B10**: they stay conservative regardless, but they are unverified.

**3. Blocked by external infrastructure:**
- D2 start date.
- D13 execution (the anchor repository is your action; the push-time endpoint can only be checked from the host).
- D14 authority provisioning.
- D15 backup destination.
- D17 execution.
- The persistent host (I1) and everything that depends on it.
- **T0:** your full model load-and-prediction check, and a second persistent copy.

**4. Explicitly NOT approved:**
- **All of D18** (Revision 15; design 28.2): the 13 items of the authoritative list (Part 4; design 28.2): p = 1% liquidity participation; d = 10% dynamic range, used only as a cross-check; κ = 25%; 5-session classification-snapshot staleness; λ = 4%; θ = 15%; θ_recover = θ − 5 pp; 06:30 IST retry cut-off; 1 s clock offset; 50% bhavcopy row-count test; X = 3 missing members → VOID; Y = 5 explained gaps → review; 30-day dividend alert.
- **D11 rules R1–R4**, including the floors and the 13-VOID warning (validity and integrity rules, not D18).
- The 20-session rehearsal length (a G4 entry criterion).
  *(Superseded wording of this item: "κ 25%, λ 4%, θ 15%, θ_recover, the 06:30 cut-off, 3 missing members, 5 explained gaps, the 1 s clock offset, the R1–R3 floors and the 30-day dividend alert".)*
- Activation of any control (C1 additionally needs D9).
- Every item marked PENDING or PROPOSED above.
- Any official genesis or start date.
- ₹1,00,000 as final; it is provisional only.

---

## Three concepts (unchanged from Revision 2)

| # | Concept | Exposure reported | Affected by paper-portfolio exclusions? |
|---|---|---|---|
| 1 | Theoretical reference: the official NIFTY50 Equal Weight price index × 0.60 (D19) | 60% by construction | No |
| 2 | Whole-share executable paper portfolio, ₹1,00,000 provisional, unchanged `EqualWeight` | Realised exposure, with its cash breakdown | It *is* the portfolio; exclusions are listed with reason codes, and there is no redistribution (D20) |
| 3 | Linear shadow predictions | n/a | **No.** Universe and scaling follow the training rule; only data-validity gaps apply |

---

## Appendix A: Capital arithmetic (analysis retained; ₹32 lakh not adopted)

| Capital | 0-share stocks | Realised exposure | Cash after | Min weight (target 1.2%) | Round trip per position |
|---|---|---|---|---|---|
| ₹1,00,000 | 29 | 22.15% | 77.8% | 0% | 1.47% |
| ₹5,00,000 | 5 | 47.54% | 52.4% | 0% | 0.48% |
| ₹10,00,000 | 2 | 52.65% | 47.3% | 0% | 0.35% |
| ₹11,33,633 | 0 | 55.93% | 44.0% | 0.72% | — |
| ₹25,00,000 | 0 | 57.43% | 42.5% | 0.81% | 0.27% |
| ₹32,00,000 | 0 | 58.02% | 41.9% | 0.85% | 0.26% |
| ₹50,00,000 | 0 | 58.51% | 41.4% | 0.98% | 0.25% |
| ₹1,00,00,000 | 0 | 59.19% | 40.7% | 1.09% | — |

**Thresholds on 2026-12-03 prices:**
- One share of every constituent: ₹11,33,633.
- Exposure always ≥ 55% above ₹13.64 lakh; ≥ 58% above ₹40.79 lakh; ≥ 59% above ₹68.02 lakh.

**Formula.** From about ₹20 lakh up, expected realised exposure ≈ 60% − Σ prices / (2C), with Σ prices = ₹1,25,710 (within about 0.5 pp).

**Robustness at ₹32 lakh** over 64 sessions: 57.5% / 58.2% / 58.6% (min / median / max).

**REVISION 11: D6 AND D29 REVISED WITH OFFICIAL EVIDENCE — AWAITING YOUR APPROVAL — PHASE 8A IMPLEMENTATION NOT STARTED.**

**REVISION 12: D6 AND D29 FINAL POINTS RESOLVED — AWAITING YOUR APPROVAL — PHASE 8A IMPLEMENTATION NOT STARTED.**

**REVISION 13: D6 HARNESS 13/13 PASS; V4 OBTAINED AND VERIFIED; D29-R AMENDMENT PROPOSED — AWAITING YOUR DECISION — PHASE 8A IMPLEMENTATION NOT STARTED.**

**REVISION 14: D6 DESIGN APPROVED (IMPLEMENTATION AND REPOSITORY TESTS PENDING); D29-T ACCEPTED; D29-R CONDITIONALLY APPROVED FOR PAPER-TRADING SIMULATION DESIGN ONLY — PHASE 8A IMPLEMENTATION NOT STARTED.**

**REVISION 14, TB8 DOCUMENTATION CONSISTENCY FIX APPLIED — DECISIONS UNCHANGED — PHASE 8A IMPLEMENTATION NOT STARTED.**

**REVISION 15: D11, D18 AND G4 CLASSIFIED; AUDIT FINDINGS A1–A4 CORRECTED — NO VALUE APPROVED OR ACTIVATED — PHASE 8A IMPLEMENTATION NOT STARTED.**

**REVISION 16: APPROVED DECISIONS RECORDED (D4, D5 + D26, D7, D8, D21, D24, D27); D5/D24 LEAVER EXEMPTION RECORDED; CA-X AND D21-RC ROWS ADDED — PENDING DECISIONS UNCHANGED — NO VALUE APPROVED OR ACTIVATED — G0 NOT COMPLETE — PHASE 8A IMPLEMENTATION NOT STARTED.**

**REVISION 17: D25 CORE APPROVAL RECORDED (BE-SERIES EXITS EXCLUDED; X AND Y UNAPPROVED AND INACTIVE); CLARIFICATIONS D25-DC1–DC6 — OTHER DECISIONS UNCHANGED — NO VALUE APPROVED OR ACTIVATED — G0 NOT COMPLETE — G1 NOT AUTHORISED — PHASE 8A IMPLEMENTATION NOT STARTED.**

**REVISION 18: D25-DC1 EVIDENCE PRECEDENCE AND CONFLICT RULE APPROVED (REGISTER ONLY; NOT YET IN AN I14 RECORD) — OTHER DECISIONS UNCHANGED — NO VALUE APPROVED OR ACTIVATED — G0 NOT COMPLETE — G1 NOT AUTHORISED — PHASE 8A IMPLEMENTATION NOT STARTED.**

**REVISION 19: D25-DC1 CONFLICT-CLASSIFICATION SPLIT APPROVED (REGISTER ONLY; NOT YET IN AN I14 RECORD) — OTHER DECISIONS UNCHANGED — NO VALUE APPROVED OR ACTIVATED — G0 NOT COMPLETE — G1 NOT AUTHORISED — PHASE 8A IMPLEMENTATION NOT STARTED.**
