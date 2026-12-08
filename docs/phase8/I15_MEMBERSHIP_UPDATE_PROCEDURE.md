# I15: Membership-Update Procedure (DRAFT for your review)

**Status:** this is a draft (Revision 16; **Revision 17:** D25 references updated after your D25 core approval of 2026-12-08; **Revision 18:** the D25-DC1 precedence approval noted; **Revision 19:** the conflict-split approval noted), not in effect. It implements D24, which you approved on 2026-12-08 (design 17.3, 29.2). Items marked **[REVIEW]** are operational details for you to confirm. Items marked **[PENDING]** depend on decisions you haven't made yet. It needs the persistent host (I1) and network access (I7) before it can run.

## 1. Purpose

Make sure that every decision at T uses the NIFTY 50 members effective at T+1, as known at T's cut-off, and that this is proved by anchored evidence. Changes are applied forward only.

## 2. Sources

| Source | Use |
|---|---|
| NSE Indices constituent file (`ind_nifty50list.csv`, www.niftyindices.com) | Daily whole-universe check |
| NSE Indices index-change press releases | Announcement of additions and removals, with effective dates |
| NSE symbol-change and ISIN-change circulars | Renames and ISIN transitions (D25 classes, ~~**[PENDING]**~~ **approved 2026-12-08**; mapping and precedence in design 18.1, D25-DC1; **Revision 18:** the precedence order TRANSITION_RESOLVED → PRE_LISTING → SUSPENDED → TRANSITION_UNRESOLVED → MISSING_DATA, first match wins, and the conflict rule are approved by you, 2026-12-08) |
| NSE Indices demerger-inclusion notices | Pre-listing constituents (D25 PRE_LISTING ~~**[PENDING]**~~ **approved 2026-12-08**; CA-X **[PENDING]**) |

## 3. Daily steps (session T)

1. **Fetch** the constituent file and any new press release after T's close, before T's decision cut-off.
   - The cut-off is the C4 cut-off. Its 06:30 IST retry value is a D18 proposal and is **not approved**.
   - **[REVIEW]** The exact fetch schedule within that window.
2. **Hash and anchor.** Store each file with its URL, retrieval time and SHA-256, and include the hashes in the session's anchored record. The **anchored fetch time** is the only proof of when a change became known. HTTP `Last-Modified` is not proof (D24 9(b), as in D29-T).
3. **Record announced changes** in `forward_membership` as new records, with `announcement_ref`, `announcement_date`, `known_at_record` and the announcement hash. Keys are `security_id` and ISIN, never today's symbol.
4. **Whole-universe check.** The members effective at T+1 according to the table must equal the constituent file, matched by `security_id` and ISIN.
   - **Mismatch:** the session is **VOID** (C4). Go to step 6.
   - **File missing, invalid or unanchored:** the session is **VOID** (C4). There is no fallback to an earlier file (D24 9(c)).
5. **Leaver exits** for held securities. The forward engine applies D24 rules 1–4 (design 17.3, 29.2):
   - timely removal: sell at the open of the last member session;
   - late announcement before the effective date: sell at the first feasible open after discovery;
   - discovery after the effective date: `MEMBERSHIP_LATE`, and sell at the first feasible open after discovery;
   - failed exits are retried, exempt from K = 5, with no bypass of evidence or integrity rules;
   - **[Revision 17, D25-DC3]** a leaver exit for a SUSPENDED or PRE_LISTING security is recorded `NOT_TRADABLE`. That **defers** it; it is never discarded. It is committed by the first decision at which it is tradable, in series EQ only (BE-series exits are not approved; D25-DC4).
6. **Reconciliation** after a mismatch:
   - identify the cause (a missed announcement, a file error, an ISIN or rename transition);
   - record a correction as a new linked record, effective from the next decision;
   - write an impact note listing the affected sessions;
   - raise the `MEMBERSHIP_LATE` incident where a change was missed.

   Earlier records are never edited.
7. **Escalation:** an unresolved mismatch keeps every following session VOID. The operator alerts you through the I11 alert channel. **[REVIEW]** The channel and the response time are not yet chosen.

## 4. Roles

- **[REVIEW]** Which steps are automated and which are done manually by the operator. The design expects automatic daily fetching of the constituent file. Press-release ingestion may be manual, with hashed evidence. Neither choice is decided here.
- **[REVIEW]** Who the operator is.

## 5. Special cases

| Case | Handling |
|---|---|
| Rename with an unchanged ISIN | Same `security_id`; no membership change |
| ISIN change | Continues on the same `security_id` only if the change is verified (TRANSITION_RESOLVED); otherwise TRANSITION_UNRESOLVED (D25 classes, ~~**[PENDING]**~~ **approved 2026-12-08**). **Revision 19:** a mapping conflict (two candidate rows for one member, or one row for two members) is TRANSITION_UNRESOLVED, counted in n_gap, with an incident; any other conflict is MISSING_DATA, likewise (approved split, 2026-12-08) |
| Merger or demerger | Removal date, parent exit and entrant from the press release. The parent's exit follows the leaver rules. Entitlements follow CA-X (**[PENDING]**) and D27 |
| Pre-listing constituent | D25 PRE_LISTING (~~**[PENDING]**~~ **approved 2026-12-08**); entitlement unvalued until listing |

## 6. Genesis seeding (D24 9(h))

1. Seed `forward_membership` from the Phase 1 point-in-time membership build, for the intervals covering the genesis decision and its T+1, plus any change already announced (with its announcement hash).
2. Verify against the constituent file fetched and anchored on the genesis date, by `security_id` and ISIN.
3. A mismatch refuses genesis (start guard) until it is reconciled.

## 7. Evidence and tests

- **Evidence per session:** file hashes, fetch times and the anchor reference. Plus an impact note for any correction.
- **Tests:** G2-MEM-01 to G2-MEM-14 (design 10), including the leaver-exit tests G2-MEM-09 to G2-MEM-12.
- **Drill:** the L2 "stale membership file" drill (17.6).
