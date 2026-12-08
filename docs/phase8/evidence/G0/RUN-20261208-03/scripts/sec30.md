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
| D25-DC1 | Identifier mapping (by `security_id` and ISIN, from D24 records and circulars published by the cut-off) and a five-step evidence precedence, so each unpriced member gets exactly one class. A priced member has no class. Conflicting evidence fails closed to a class counted in n_gap, with an incident | 18.1 "Identifier mapping", "Evidence precedence"; 19.1 note; 17.3 item 4 annotation; I15 sources |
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
