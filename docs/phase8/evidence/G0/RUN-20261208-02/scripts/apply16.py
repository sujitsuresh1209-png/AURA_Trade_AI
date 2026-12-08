#!/usr/bin/env python3
"""Revision 16 documentation edits. Each anchor must occur exactly once; nothing is written
unless every edit applies."""
import sys
from pathlib import Path

ROOT = Path("/home/user/AURA_Trade_AI/docs")
DES = ROOT / "PHASE8A_PREIMPLEMENTATION_DESIGN.md"
REG = ROOT / "PHASE8A_DECISION_REGISTER.md"
texts = {DES: DES.read_text(), REG: REG.read_text()}
EDITS = []


def E(f, old, new):
    EDITS.append((f, old, new))


# =====================================================================================
# DESIGN
# =====================================================================================

E(DES, "**Revision 14, TB8 documentation consistency fix (2026-12-07).**",
  """**Revision 16 (2026-12-08). Documentation only: your approvals recorded and corrections DC1–DC13 (section 29).**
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

**Revision 14, TB8 documentation consistency fix (2026-12-07).**""")

# 3.3 lifecycle (D5/D24 exemption)
E(DES, "CA exit (CA-X) ─▶ retried every open until FILLED (exempt from K)\n",
  "CA exit (CA-X) ─▶ retried every open until FILLED (exempt from K)\n"
  "Index-leaver exit (D24 rules 1–4) ─▶ retried every open until FILLED (exempt from K; D5/D24 clarification, Revision 16)\n")
E(DES, "**Revision 4 (D26, pending).** A carried order",
  "**Revision 16:** D5 (K = 5) and D26 are **APPROVED** (2026-12-07). The K = 5 expiry does not apply to two kinds of exit: corporate-action exits (CA-X) and index-leaver exits (D24 rule 4; your D5/D24 clarification of 2026-12-08). Both are retried at every open under the applicable exit rules until filled (29.2). The exemption removes only the expiry. Every evidence, integrity, VOID, kill-switch and execution rule still applies.\n\n"
  "**Revision 4 (D26, pending; approved 2026-12-07, see Revision 16 above).** A carried order")

# 6.6 C5 (D21 approved; trigger reconciliation)
E(DES, "| Triggers | Manual: `aura forward kill --reason`, which writes a `kill_switch` record plus a host flag file. Automatic: accounting failure; chain-verification failure; state- or risk-state reconstruction mismatch; anchor-repository history rewrite detected |",
  "| Triggers | Manual: `aura forward kill --reason`, which writes a `kill_switch` record plus a host flag file. Automatic: accounting failure; chain-verification failure; state- or risk-state reconstruction mismatch; anchor-repository history rewrite detected. **[Revision 16 (D21 clarification 2): this is the controlling trigger list, and the register's D8 C5 row is aligned to it. Each trigger maps to an integrity category in 17.7 (29.3). A clock offset over the limit and a data failure are C4 conditions that VOID the session; they are not automatic kill-switch triggers. Repeated VOIDs lead to a D11 validity review (R1, pending); they are not an automatic kill-switch trigger either. Making either of them an automatic trigger would be a new decision, which has not been made.]** |")
E(DES, "| Effect | Committed and carried orders are cancelled (`CANCELLED_KILL`); no new orders; positions held and valued daily; the shadow recorder continues (no orders). **Corporate-action exits: D21 (pending)**. Option (a): cancelled like everything else. Option (b), recommended: they continue, because they only reduce risk |",
  "| Effect | Committed and carried orders are cancelled (`CANCELLED_KILL`); no new orders; positions held and valued daily; the shadow recorder continues (no orders). **Corporate-action exits: D21 (pending)**. Option (a): cancelled like everything else. Option (b), recommended: they continue, because they only reduce risk. **[Revision 16: D21 option (b) APPROVED with the integrity override (2026-12-08). CA exits continue only under a manual kill switch whose reason code is on the closed non-integrity list, and only in a session that is not VOID. Under any integrity trigger, already-committed CA exits are cancelled (`CANCELLED_KILL`) and none are committed (17.7, 29.3). Index-leaver exits are not CA exits: D21 does not cover them, so a kill switch cancels them like any other order (29.2).]** |")

# 6.8 test matrix kill switch row
E(DES, "| Kill switch active | Not evaluated (frozen) | Not evaluated | Not evaluated | Still evaluated (for records) | D21 (a) versus (b) for corporate-action exits |",
  "| Kill switch active | Not evaluated (frozen) | Not evaluated | Not evaluated | Still evaluated (for records) | D21 (a) versus (b) for corporate-action exits **[Revision 16: D21 (b) approved. Tests: a carve-out under a listed non-integrity reason; no carve-out for an unlisted or missing reason code (fails closed); no carve-out under an integrity trigger; a committed CA exit is cancelled when an integrity kill switch fires; no orders in a VOID session; index-leaver exits cancelled under any kill switch]** |")

# 7.1 universe (D24 T+1)
E(DES, "| Universe | NIFTY 50 point-in-time members (existing membership build) on T with a price on T. Excluded constituents (section 5, bands, risk) stay in the universe and their orders are removed (D20). Index changes are announced in advance, and the existing `leaves_index` rule exits leavers at the open of their last member session |",
  "| Universe | **[Revision 16, D24 APPROVED: the universe for the decision at T is the NIFTY 50 members effective at T+1 (the fill session), as known at T's cut-off, keyed by `security_id` and ISIN (17.3). Index leavers exit under D24 rules 1–4 (17.3, 29.2). The test-only equivalence with `Engine.run` runs both engines on the same universe. The existing engine and strategy code is unchanged.]** ~~NIFTY 50 point-in-time members (existing membership build) on T with a price on T.~~ *(superseded, pre-D24 wording)* Excluded constituents (section 5, bands, risk) stay in the universe and their orders are removed (D20, pending). Index changes are normally announced in advance. Under D24 rule 1, a removal known before the previous session's cut-off exits at the open of the last member session, which is the same timing as the existing `leaves_index` rule |")

# 10 testing plan
E(DES, "| Session-by-session execution | `test_forward_session.py` | Orders decided at T fill only at T+1's open; nothing fills at T's close; sells before buys; whole shares; carry-over and expiry (D5); equivalence with `Engine.run` (section 3.7) |",
  "| Session-by-session execution | `test_forward_session.py` | Orders decided at T fill only at T+1's open; nothing fills at T's close; sells before buys; whole shares; carry-over and expiry (D5); equivalence with `Engine.run` (section 3.7) **[Revision 16: the expiry at K = 5 applies to ordinary carried orders only. CA exits and index-leaver exits are retried past K (D5/D24 clarification), and an exempt exit still never fills without valid evidence. The `Engine.run` equivalence uses the same universe for both engines (7.1)]** |\n"
  "| Point-in-time membership and leaver exits (D24) | `test_forward_membership.py` | **[Added, Revision 16]** G2-MEM-01 universe at T = members effective at T+1 as known at T's cut-off (add and remove boundaries); G2-MEM-02/03 announcement before or after the cut-off, with the anchored fetch time as proof; G2-MEM-04 missing constituent file → VOID; G2-MEM-05 file and table mismatch → VOID; G2-MEM-06 rename with the same ISIN keyed by `security_id`; G2-MEM-07 ISIN change verified or unverified (D25 classes, pending); G2-MEM-08 pre-listing constituent (D25 PRE_LISTING, pending; CA-X pending); **G2-MEM-09** rule 1: removal known before the previous session's cut-off → sell at the open of the last member session; **G2-MEM-10** rule 2: late announcement before the effective date → sell at the first feasible open after discovery; **G2-MEM-11** rule 3: discovery after the effective date → `MEMBERSHIP_LATE`, earlier decisions byte-identical, sell at the first feasible open after discovery; **G2-MEM-12** rule 4: an exit failing for a missing price, band limit (D29-R) or liquidity (D6) is retried each session **past K = 5** and **never expires**, while VOID sessions, an active kill switch and missing evidence still block it (no bypass); G2-MEM-13 the shadow model uses the same universe; G2-MEM-14 genesis seeding verified against the constituent file, with a mismatch refusing genesis |")

# 11 intro scope (DC7)
E(DES, "Each task lists its files, dependencies, acceptance criteria, unit tests, integration tests and failure conditions.\n",
  "Each task lists its files, dependencies, acceptance criteria, unit tests, integration tests and failure conditions.\n\n"
  "**[Revision 16, implementation scope (DC7)]:**\n"
  "- **G1 and G2** cover **T1–T11** (repository code and tests) plus **T13's documents** for that code.\n"
  "- **T12** (host readiness, systemd units, runbook, rehearsal) belongs to **G3 and G4**. It needs the persistent host and D15–D17.\n"
  "- **T0** is **operational** (model preservation). It is not repository implementation.\n")

# T0 acceptance (DC8)
E(DES, "full load and prediction verification is still pending; the persistent backup destination is D15 |",
  "full load and prediction verification is still pending; the persistent backup destination is D15. **[Revision 16 (DC8): TB2 PASSED by your report of 2026-12-07, on your local copy: \"RESULT: ALL CHECKS PASSED\", exit code 0, Python 3.13.17 64-bit, synthetic prediction digest `2a407bccb479b4d1613ac8489c8cb81547b2cc20d2aca271955b54d2ec2001e0`, original archive SHA-256 `bbdc40fa24749037b6f2b895b71b98324421a978e75937870153fc35ffac7340`. This is a user-reported local verification. **Host verification (I4, G3) is not done.** The second persistent copy (TB3) is open. The persistent backup destination is D15 (blocked).]** |")

# T13 (DC7, DC9)
E(DES, "| Dependencies | T1–T12 |\n| Acceptance | The full suite, lint at baseline, CI green on 3.12, a clean-clone test, and honest PASS / FAIL / NOT VERIFIED labels |",
  "| Dependencies | T1–T12 **[Revision 16 (DC7): T13's documents for the code depend on T1–T11 (G2). Its operational-readiness content depends on T12 (G3/G4) and is completed there]** |\n"
  "| Acceptance | The full suite, lint at baseline, CI green on 3.12, a clean-clone test, and honest PASS / FAIL / NOT VERIFIED labels **[Revision 16 (DC9): aligned with G2. CI green on **3.12 and 3.13**. The 3.13 CI job needs a workflow change within the G1 file scope. The host interpreter pin stays D16 (pending). The proposed CI matrix and lint pin are in 29.5]** |")

# 13 decisions table pointer
E(DES, "**Revision 2:** [PHASE8A_DECISION_REGISTER.md](PHASE8A_DECISION_REGISTER.md) is now the authoritative list.",
  "**[Revision 16: D4, D5 (K = 5), D7, D8, D21, D24, D26 and D27 are APPROVED (section 29). The proposal column below is the original Revision 1 text and is superseded where the register differs. Current statuses: the register.]**\n\n"
  "**Revision 2:** [PHASE8A_DECISION_REGISTER.md](PHASE8A_DECISION_REGISTER.md) is now the authoritative list.")

# 14 E16 (DC13)
E(DES, "| E16 | Fixed-band limits use NSE's `PREV_CL_PR` | Official | None (known by T's evening) | — |",
  "| E16 | ~~Fixed-band limits use NSE's `PREV_CL_PR`~~ **[SUPERSEDED (Revision 16, DC13).]** Opening-fill limits for every member come from the exchange's own `PricRg`, with tick = `BidIntrvl` ÷ 100, in `NSE_CM_security_<T>`. The file is selected under D29-T: `eq_band_changes_<S>` and the `sec_list` published after T's close, fetched and anchored before 08:45 IST on S. The one-tick test applies, and the rule fails closed. `PREV_CL_PR` survives only as a base-price input to the recomputation cross-check (D29-R, 26.3; 23.2.4). It never sets a limit. `bh` is audit only | Official (D29-R conditions apply: field definitions not confirmed by an NSE specification; V8) | None: the files are published on T's evening and anchored before S's open | 26.2, 26.3 |")

# 15 infra table (I4, I14, I15, G2)
E(DES, "| I4 | Frozen model on the host | T0 | **Your copies: checksums verified. Full load and prediction verification pending.** Host copy not provisioned |",
  "| I4 | Frozen model on the host | T0 | **Your copies: checksums verified. Full load and prediction verification pending.** Host copy not provisioned. **[Revision 16: TB2 PASSED by your report (local copy; 11, T0). The host copy is still not provisioned or verified]** |")
E(DES, "| I14 | Approval-record procedure (how your approvals become chain records) | **D23 proposed** | — | Start guard rejects a missing or unmatched approval |",
  "| I14 | Approval-record procedure (how your approvals become chain records) | **D23 proposed** **[Revision 16: a draft is in `docs/phase8/I14_APPROVAL_RECORD_PROCEDURE.md`. Its D23-dependent elements are marked PENDING]** | — | Start guard rejects a missing or unmatched approval |")
E(DES, "| I15 | Membership-update procedure (who ingests NIFTY changes, by when) | **D24 proposed** | — | C4 VOIDs when membership is not verified through T+1 |",
  "| I15 | Membership-update procedure (who ingests NIFTY changes, by when) | **D24 proposed** **[Revision 16: D24 APPROVED. A draft is in `docs/phase8/I15_MEMBERSHIP_UPDATE_PROCEDURE.md`; operator details are marked for your review]** | — | C4 VOIDs when membership is not verified through T+1 |")
E(DES, "3. **G2:** T1–T11 implemented, full test suite and CI (3.12 and 3.13) green, lint at baseline, clean clone. **CI alone is not readiness.**",
  "3. **G2:** T1–T11 implemented, full test suite and CI (3.12 and 3.13) green, lint at baseline, clean clone. **CI alone is not readiness.** **[Revision 16: plus T13's documents for that code. T12 belongs to G3/G4, and T0 is operational (11, DC7).]**")

# 17.3 D24 (DC3)
E(DES, "- **Demerger pre-listing constituents** (NSE keeps the spun-off company in the index before it lists): a member with no price. It is handled as `NO_PRICE` (17.4) and receives entitlement via CA-X/D27 rules.",
  "- **Demerger pre-listing constituents** (NSE keeps the spun-off company in the index before it lists): a member with no price. ~~It is handled as `NO_PRICE` (17.4)~~ **[Revision 16, DC3 / 9(f): section 18 governs. It is the D25 class PRE_LISTING (18.1, D25 pending), which doesn't count toward the VOID count, with its entitlement unvalued until listing.]** It receives entitlement via CA-X (pending) and D27 (approved).")
E(DES, "- **Rehearsal:** replays use membership known later, which is look-ahead. Acceptable only because rehearsal has no metrics (E13).\n",
  "- **Rehearsal:** replays use membership known later, which is look-ahead. Acceptable only because rehearsal has no metrics (E13).\n\n"
  "**[Revision 16: D24 APPROVED (2026-12-08). The approved clarifications and conditions follow (DC3). They govern over any conflicting earlier wording in this document.]**\n"
  "1. **Timing (9(a)):** the universe at decision T is the members effective at **T+1**, as known at T's cut-off. Design 7.1 is corrected to match.\n"
  "2. **Proof of announcement (9(b)):** a change counts as known only from the system's own **anchored fetch time** of the press release or constituent file, the same principle as D29-T. HTTP `Last-Modified` is not proof. A change first fetched after T's cut-off is a **late discovery**: decision T stands, and the change applies from the next decision.\n"
  "3. **Missing constituent file (9(c)):** if the constituent file for the decision is missing, invalid or unanchored, the session is **VOID** (C4). There is no fallback to an earlier file and no new parameter.\n"
  "4. **ISIN changes (9(d)):** membership continues on the same `security_id` only when the ISIN change is verified (D25 class TRANSITION_RESOLVED). Otherwise the member is TRANSITION_UNRESOLVED. These class names are D25's, and D25 is **PENDING**.\n"
  "5. **Mergers and demergers (9(e)):** the index removal date, the parent's exit and the entrant's first date come from the NSE Indices change press release. The parent's exit follows the leaver rules below. Any corporate-action exit or entitlement follows CA-X (**PENDING**) and D27 (approved). The entrant is eligible from its effective date.\n"
  "6. **Section reference (9(f)):** pre-listing constituents point to 18.1 (corrected above).\n"
  "7. **Genesis seeding and verification (9(h)):**\n"
  "   - At genesis, `forward_membership` is seeded from the Phase 1 point-in-time membership build, for the intervals covering the genesis decision and its T+1, plus any change already announced, recorded with its announcement hash.\n"
  "   - The seed is verified against the NSE Indices constituent file fetched and anchored on the genesis date, by `security_id` and ISIN.\n"
  "   - A mismatch **refuses genesis** (start guard) until it is reconciled.\n"
  "8. **Leaver exits (your rules 1–4, approved 2026-12-08), for a held security leaving the index:**\n"
  "   1. **Timely announcement:** if the removal is known before the previous session's cut-off, sell at the **open of the last member session**. This is the existing `leaves_index` timing.\n"
  "   2. **Late announcement before the effective date:** sell at the **first feasible open after discovery**.\n"
  "   3. **Discovery after the effective date:** record `MEMBERSHIP_LATE` and sell at the **first feasible open after discovery**. Earlier decisions stand (late-discovery rule above, forward only).\n"
  "   4. **Failed exit** because of a missing price, a band limit or liquidity: keep retrying under the applicable exit rules until execution is feasible. **The exit is exempt from the K = 5 expiry** (your D5/D24 clarification, 2026-12-08). It still never bypasses the evidence, integrity, VOID, kill-switch, membership or execution rules (29.2).\n\n"
  "   \"First feasible open after discovery\" means the open following the first non-VOID decision at whose cut-off the change is known, filled only on valid evidence. The I15 procedure (draft) describes ingestion.\n")

# 17.6 L mapping (DC6)
E(DES, "**Passing drills does not approve any threshold.** Drill values are never proposals.\n\n### 17.7",
  "**Passing drills does not approve any threshold.** Drill values are never proposals.\n\n"
  "**[Revision 16, controlling layer mapping (DC6; your D8 approval of 2026-12-07 covers L1, L2 and L3):]**\n"
  "- **L1** = implementation tests in CI on synthetic data. Thresholds are test fixtures.\n"
  "- **L2** = rehearsal drills on the host's REHEARSAL chain. This **includes the SCENARIO chain** (synthetic files labelled `SYNTHETIC`), a sub-layer of L2 used when a market condition doesn't occur naturally. Values are drill or shadow values only.\n"
  "- **L3** = the production activation mechanism: a PRODUCTION profile whose every value matches an APPROVED D23 record.\n\n"
  "Wherever this document or the register says \"L1/L2/SCENARIO\", SCENARIO means the L2 sub-layer. Testing (L1, L2) never activates anything. **Activating any value under L3 still needs your separate D18 approval and G5.** None has been given, and no PRODUCTION profile exists.\n\n"
  "### 17.7")

# 17.7 D21 (DC2)
E(DES, "4. Every CA exit fill still needs valid T+1 evidence: open price, band evidence, file hashes.\n",
  "4. Every CA exit fill still needs valid T+1 evidence: open price, band evidence, file hashes.\n\n"
  "**[Revision 16: D21 option (b) APPROVED with this integrity override (2026-12-08). The four approved documentation clarifications (DC2):]**\n"
  "1. **Closed list of manual non-integrity reason codes.**\n"
  "   - A manual kill switch qualifies for the CA-exit carve-out only if its reason code is on a closed list of permitted non-integrity codes.\n"
  "   - Any code not on the list, and a missing code, is treated as an integrity trigger (fails closed).\n"
  "   - **The entries of the list are PENDING your approval. None are proposed or approved in this revision.** Until you approve entries, the list is empty, so every manual kill switch is treated as integrity class and there is no carve-out.\n"
  "2. **Trigger lists reconciled.**\n"
  "   - Section 6.6's automatic triggers are the controlling list. The register's D8 C5 row is aligned to it.\n"
  "   - Mapping: accounting failure → accounting integrity; state- or risk-state reconstruction mismatch → accounting integrity; chain-verification failure → chain integrity; anchor-repository history rewrite → chain integrity.\n"
  "   - Clock and data failures are C4 conditions (the session is VOID, so item 3 above applies). Repeated VOIDs lead to a D11 review (R1, pending). Neither is an automatic kill-switch trigger, and making one so would be a new decision.\n"
  "3. **One wording for the integrity categories:** \"chain, clock, data-validity or accounting integrity\" (this section) is used throughout. The register's earlier \"chain, integrity, clock or data failure\" is aligned to it.\n"
  "4. **Already-committed CA exits:** when an integrity-class kill switch fires (automatic, or manual with an unlisted or missing code), every committed or carried CA exit is **cancelled** (`CANCELLED_KILL`), and none are committed while it is active.\n\n"
  "Under a qualifying non-integrity manual kill switch, CA exits are committed and attempted only in **non-VOID** sessions, recorded `kill_switch_exempt=ca_exit`. **D21 does not approve CA-X** (still pending), and it does not cover index-leaver exits, which are cancelled under any kill switch (29.2).\n")

# 17.8 TB2 note
E(DES, "**Your Windows installation is not yet fully verified:** checksums PASS, but load and prediction verification is pending.",
  "**Your Windows installation is not yet fully verified:** checksums PASS, but load and prediction verification is pending. **[Revision 16: superseded by your TB2 report of 2026-12-07: ALL CHECKS PASSED on Python 3.13.17 64-bit, exit code 0 (11, T0). D16 stays PENDING.]**")

# 18.1 item 3 (DC5)
E(DES, "  3. Band evidence (section 4) using the row's official `PREV_CL_PR`.",
  "  3. ~~Band evidence (section 4) using the row's official `PREV_CL_PR`.~~ **[SUPERSEDED (Revision 16, DC5).]** The opening-fill evidence is that of D29-T and D29-R:\n"
  "     - `eq_band_changes_<S>` and the `sec_list` published after T's close, plus `NSE_CM_security_<T>`, fetched and anchored before 08:45 IST on S;\n"
  "     - limits from `PricRg`, tick = `BidIntrvl` ÷ 100;\n"
  "     - the one-tick test;\n"
  "     - fail closed when any file is missing, invalid, late or unanchored;\n"
  "     - `bh` audit only (26.2, 26.3).\n\n"
  "     D25 itself is still **PENDING**.")

# 18.5 table header note
E(DES, "| Control | L1 implementation tests (CI, synthetic) | L2 rehearsal (REHEARSAL chain; drill or shadow values) | SCENARIO chain (synthetic files) if not triggered naturally |",
  "**[Revision 16: the SCENARIO column is the L2 sub-layer (17.6 mapping). L3 is production activation and needs D18 approval.]**\n\n"
  "| Control | L1 implementation tests (CI, synthetic) | L2 rehearsal (REHEARSAL chain; drill or shadow values) | SCENARIO chain (synthetic files) if not triggered naturally |")

# 19.4 already decided
E(DES, "- **D29-R:** CONDITIONALLY APPROVED for paper-trading simulation design only; NOT approved for live trading or broker execution (26.3).\n\n**A. Ready for your explicit approval**",
  "- **D29-R:** CONDITIONALLY APPROVED for paper-trading simulation design only; NOT approved for live trading or broker execution (26.3).\n"
  "- **[Revision 16, approved by you (29.1); the rows below are kept and marked]:**\n"
  "  - D4 APPROVED (the D28 dependency and the manual dividend-filing procedure are outstanding);\n"
  "  - D5 APPROVED with K = 5, plus the index-leaver exemption;\n"
  "  - D26 APPROVED;\n"
  "  - D7 APPROVED;\n"
  "  - D8 APPROVED (C1–C5, mandatory status, L1/L2/L3; no D18 value);\n"
  "  - D21 APPROVED, option (b) with the integrity override (reason-code list entries pending);\n"
  "  - D24 APPROVED (T+1, missing file → VOID, six clarifications, genesis seeding, leaver rules 1–4);\n"
  "  - D27 APPROVED.\n\n"
  "**A. Ready for your explicit approval**")
E(DES, "| D8 | The C1–C5 specification, their mandatory status, and test layers L1, L2 and SCENARIO (specification only) |",
  "| D8 | **[APPROVED 2026-12-07 as C1–C5, mandatory status and layers L1/L2/L3, with SCENARIO as part of L2 (17.6); no D18 value]** The C1–C5 specification, their mandatory status, and test layers L1, L2 and SCENARIO (specification only) |")

# section 29 before the confirmation block
E(DES, "Historical wording was kept and marked, not deleted.\n\n---\n\n**Confirmation.**",
  "Historical wording was kept and marked, not deleted.\n\n---\n\n"
  + Path("/tmp/claude-0/-home-user-AURA-Trade-AI/2c45578f-b65c-5585-b449-fa3d36ef69bc/scratchpad/r16/sec29.md").read_text()
  + "\n---\n\n**Confirmation.**")
E(DES, "Revision 15 is documentation only: no download, query, test or harness run.\n",
  "Revision 15 is documentation only: no download, query, test or harness run.\n\n"
  "Revision 16 is documentation only: no download, query or harness run, and no source, test, configuration, CI or model file was changed. The G0 audits were re-run read-only afterwards (evidence in `docs/phase8/evidence/G0/RUN-20261208-02/`).\n")
E(DES, "**REVISION 15: D11, D18 AND G4 CLASSIFIED; AUDIT FINDINGS A1–A4 CORRECTED — NO VALUE APPROVED OR ACTIVATED — PHASE 8A IMPLEMENTATION NOT STARTED.**",
  "**REVISION 15: D11, D18 AND G4 CLASSIFIED; AUDIT FINDINGS A1–A4 CORRECTED — NO VALUE APPROVED OR ACTIVATED — PHASE 8A IMPLEMENTATION NOT STARTED.**\n\n"
  "**REVISION 16: APPROVED DECISIONS RECORDED; D5/D24 LEAVER EXEMPTION RECORDED; CORRECTIONS DC1–DC13 APPLIED — PENDING DECISIONS UNCHANGED — NO VALUE APPROVED OR ACTIVATED — G0 NOT COMPLETE — PHASE 8A IMPLEMENTATION NOT STARTED.**")

# =====================================================================================
# REGISTER
# =====================================================================================
E(REG, "# Phase 8A: Decision Register (Revision 15: D11, D18 and G4 classified; D6 design approved; D29-T accepted; D29-R conditionally approved)",
  "# Phase 8A: Decision Register (Revision 16: approved decisions recorded; D5/D24 leaver exemption; corrections DC1–DC13)")
E(REG, "| **APPROVED** | You decided it in writing (Revision 3 or earlier). Includes \"approved provisionally\" where you said so |",
  "| **APPROVED** | You decided it in writing (Revision 3 or earlier; later decisions from Revision 10 on, each recorded verbatim under \"Recorded user decisions\"). Includes \"approved provisionally\" where you said so |\n"
  "| **DESIGN APPROVED** / **ACCEPTED** / **CONDITIONALLY APPROVED** | Your exact wording for D6, D29-T and D29-R, with the scope and conditions recorded. Never read as an unconditional approval |")
E(REG, "**Revision 15 changes (documentation only):**",
  """**Revision 16 changes (documentation only; your authorisation of 2026-12-08):**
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

**Revision 15 changes (documentation only):**""")

# status table rows
E(REG, "| D4 | Dividend accounting | PENDING USER APPROVAL (Revision 5: ex-date receivable, cash at the evidenced payment date, pending indefinitely without evidence; design 17.1) | Yes or no | Manual filing procedure |",
  "| D4 | Dividend accounting | **APPROVED** (2026-12-07; your text recorded below). Scope: ex-date receivable, cash at the close of the evidenced payment date, pending indefinitely without evidence (design 17.1). *(Until Revision 15: PENDING USER APPROVAL.)* | Outstanding before implementation can complete: **D28** (pending; not approved by this) and the **manual dividend-filing evidence procedure** | D28; manual filing procedure |")
E(REG, "| D5 | Carry-over K = 5 sessions, original target, supersession (D26), CA exits exempt | PENDING USER APPROVAL | Yes or no | D26, CA-X |",
  "| D5 | Carry-over K = 5 sessions, original target, supersession (D26), CA exits exempt | **APPROVED** (2026-12-07, with D26), including **K = 5**. **Clarification (your decision, 2026-12-08):** the K = 5 expiry exemption covers CA exits (unchanged) **and index-leaver exits** (D24 rule 4). Exempt exits are retried under the applicable exit rules until feasible. No other safety, integrity, membership, price-evidence or execution constraint is bypassed. *(Until Revision 15: PENDING USER APPROVAL.)* | — | D26; CA-X (pending) for the CA-exit rules themselves; D24 |")
E(REG, "| D7 | ATR stop and 0.5% per-trade risk do not act on the paper portfolio | PENDING USER APPROVAL | Acknowledgement | — |",
  "| D7 | ATR stop and 0.5% per-trade risk do not act on the paper portfolio | **APPROVED** (2026-12-07). *(Until Revision 15: PENDING USER APPROVAL.)* | — | — |")
E(REG, "| D8 | C1–C5 mandatory before start (design 6, 17.6, 18.5) | PENDING USER APPROVAL. **Approval activates no threshold** (design 20.3) | Approve the specification, mandatory status and test layering | D9 (C1), D10, D21, D24, D25 |",
  "| D8 | C1–C5 mandatory before start (design 6, 17.6, 18.5) | **APPROVED** (2026-12-07): the C1–C5 specifications, their mandatory status before the official start, and the L1/L2/L3 testing and activation layers, with SCENARIO as part of L2 (design 17.6). **Approval activates no threshold** (design 20.3). It does not approve or activate any D18 value. *(Until Revision 15: PENDING USER APPROVAL.)* | The dependencies limit completion of the dependent controls; they do not undo the approval | D21 (CA exits; approved), D24 (membership; approved), D25 (missing prices; pending), D9 methodology (C1; pending), D10 refinement (pending) |")
E(REG, "| D21 | CA exits during the kill switch | PENDING USER APPROVAL (recommendation b; **integrity failures always override**, 17.7) | Choose a or b | D8 (C5) |",
  "| D21 | CA exits during the kill switch | **APPROVED: option (b) with the integrity override** (2026-12-08; design 17.7). The carve-out applies only under a manual kill switch with a reason code on the closed non-integrity list (D21-RC), and only in a non-VOID session. Integrity triggers always override, and committed CA exits are cancelled when one fires. The four documentation clarifications are written in (design 17.7, Revision 16). **Does not approve CA-X.** *(Until Revision 15: PENDING USER APPROVAL.)* | D21-RC list entries (pending) | D8 (C5); D21-RC |\n"
  "| D21-RC | Closed list of manual non-integrity kill-switch reason codes | **PENDING USER APPROVAL.** No entries proposed or approved. Until approved the list is empty, so every manual kill switch is integrity class: no carve-out, fail closed | Your choice of entries | D21 |")
E(REG, "| D24 | Point-in-time membership, prospective only | PENDING USER APPROVAL (17.3) | Approve | C4 |",
  "| D24 | Point-in-time membership, prospective only | **APPROVED** (2026-12-08; design 17.3 as clarified in Revision 16). Scope:\n"
  "- universe at decision T = members effective at T+1 as known at T's cut-off;\n"
  "- a missing constituent file → VOID;\n"
  "- six clarifications: 9(a) T+1 and design 7.1 corrected; 9(b) anchored fetch time as proof of announcement; 9(c) missing file → VOID; 9(d) ISIN changes and 9(e) mergers cross-referenced; 9(f) reference to 18.1; 9(h) genesis seeding and verification;\n"
  "- forward-only late discovery (`MEMBERSHIP_LATE`);\n"
  "- **leaver-exit rules 1–4**, with the K = 5 exemption for index-leaver exits (see D5).\n\n"
  "Does not approve D25, CA-X or any D18 value. *(Until Revision 15: PENDING USER APPROVAL.)* | I15 procedure (draft) to be reviewed | C4; D25 (pending) for the class names; CA-X (pending) for merger and demerger exits |")
E(REG, "| D26 | Carried-order supersession | PENDING USER APPROVAL | Yes or no | D5 |",
  "| D26 | Carried-order supersession | **APPROVED** (2026-12-07, with D5). *(Until Revision 15: PENDING USER APPROVAL.)* | — | D5 |")
E(REG, "| D27 | Fractional CA entitlements floored | PENDING USER APPROVAL | Yes or no | — |",
  "| D27 | Fractional CA entitlements floored | **APPROVED** (2026-12-07): floor to whole shares; the residue recorded as unrecognised fractional entitlement. *(Until Revision 15: PENDING USER APPROVAL.)* | — | — |")
E(REG, "| D29 | Opening-fill price limits:",
  "| CA-X | Corporate-action exit rules (section CA-X below): scheduling, failure causes, held through the ex-date, late resolution, accounting and audit integrity | **PENDING USER APPROVAL.** Separate from D21. Parts already covered elsewhere: the K = 5 exemption (D5, approved); band evidence (D29-T accepted, D29-R conditionally approved); liquidity (D6, design approved); VOID handling (C4/D8 approved; D11 approved); long suspension (D22, pending); fractional entitlements (D27, approved); the kill switch (D21, approved). Needing your separate decision: scheduling, failure causes not covered above, held through the ex-date, late resolution, accounting and audit integrity | Your decision | D5, D6, D21, D22, D27, D29 |\n"
  "| D29 | Opening-fill price limits:")

E(REG, "- **D5 and D26 go together.** K = 5 assumes the supersession rule.",
  "- **D5 and D26 go together.** K = 5 assumes the supersession rule. **[Revision 16: both approved. The K = 5 expiry exempts CA exits and index-leaver exits (your clarification).]**\n"
  "- **D5 and D24 are consistent** (Revision 16): D24 rule 4 (retry a failed leaver exit until feasible) is implemented by the D5 exemption. The exemption removes only the expiry.")

# CA-X section
E(REG, "## CA-X: When a required pre-ex-date exit cannot execute\n",
  "## CA-X: When a required pre-ex-date exit cannot execute\n\n"
  "**Status (Revision 16): PENDING USER APPROVAL** (status table row CA-X). D21's approval does not approve these rules. The parts already covered by other decisions are listed in the status row.\n")
E(REG, "| Kill switch active | `kill_switch` record | **D21 (pending your approval; see section D21):** (a) absolute, or (b) a carve-out for CA exits, **except** when the trigger was chain, integrity, clock or data failure |",
  "| Kill switch active | `kill_switch` record | ~~**D21 (pending your approval; see section D21):** (a) absolute, or (b) a carve-out for CA exits, **except** when the trigger was chain, integrity, clock or data failure~~ **[Revision 16: D21 option (b) APPROVED.** The carve-out applies only under a manual kill switch with a listed non-integrity reason code (D21-RC; entries pending, so none yet) in a non-VOID session. Under a chain, clock, data-validity or accounting integrity trigger, committed CA exits are cancelled and none are committed (design 17.7).**]** |")

# D21 section
E(REG, "## D21: Corporate-action exits during the kill switch (PENDING USER APPROVAL)\n",
  "## D21: Corporate-action exits during the kill switch (APPROVED: option (b) with the integrity override, 2026-12-08)\n\n"
  "*(Heading until Revision 15: \"PENDING USER APPROVAL\". The options table below is kept as written.)*\n")
E(REG, "- Tests for both options are in design section 6.8.\n\n**Status: not in effect** until you choose.\n\n---\n\n## D22",
  "- Tests for both options are in design section 6.8.\n\n~~**Status: not in effect** until you choose.~~\n\n"
  "**Revision 16: APPROVED, option (b), with the integrity override (design 17.7).** The four clarifications:\n"
  "1. **Reason codes:** a closed list of manual non-integrity reason codes (row D21-RC). Its entries are **PENDING your approval**, and none are proposed. Any code outside the list, and a missing code, fails closed as integrity class.\n"
  "2. **Triggers:** the automatic triggers are design 6.6's (accounting failure, chain-verification failure, state- or risk-state reconstruction mismatch, anchor-repository history rewrite). Clock and data failures VOID the session under C4, and repeated VOIDs go to D11 review. Neither is an automatic kill-switch trigger.\n"
  "3. **Wording:** the integrity categories are \"chain, clock, data-validity or accounting integrity\" throughout.\n"
  "4. **Committed CA exits:** they are cancelled (`CANCELLED_KILL`) when an integrity-class kill switch fires.\n\n"
  "CA exits continue only under a qualifying manual non-integrity kill switch, in a session that is not VOID. **CA-X stays a separate pending decision.** Index-leaver exits are not covered by the carve-out.\n\n---\n\n## D22")

# D22 section (DC4)
E(REG, "## D22: Suspension of 20 or more sessions (PENDING USER APPROVAL)\n",
  "## D22: Suspension of 20 or more sessions (PENDING USER APPROVAL)\n\n"
  "**[Revision 16, DC4: this section is SUPERSEDED as the statement of the proposal. It shows the Revision 3 choice, kept below as history. The current proposal, still PENDING and not decided, is the one in the status table row D22 and in design 17.9, 18.4, 19.1, 19.2 and 20.2:]**\n"
  "- last valid close in **reported equity**, and zero in **risk equity**;\n"
  "- running-maximum peaks that never reset;\n"
  "- a recorded maximum drawdown that never decreases;\n"
  "- resumption cannot lift a C3 halt;\n"
  "- attribution of stale entries and resolutions;\n"
  "- both equities reported side by side;\n"
  "- the 20-session review stays a record (outside D18; Revision 15).\n\n"
  "Option (b) below (write down at 20 sessions) is kept as the alternative, not recommended. **Nothing about D22 is decided.**\n")

# D8 section
E(REG, "## D8: Mandatory risk controls (PENDING USER APPROVAL)\n",
  "## D8: Mandatory risk controls (APPROVED 2026-12-07: C1–C5 specifications, mandatory status, L1/L2/L3 layers; no D18 value)\n\n"
  "*(Heading until Revision 15: \"PENDING USER APPROVAL\".)* **Layer mapping (Revision 16, design 17.6):** L1 = CI tests on synthetic data; L2 = rehearsal drills on the REHEARSAL chain, **including the SCENARIO chain** as a sub-layer; L3 = production activation (a PRODUCTION profile matching APPROVED D23 records), which needs D18 approval and G5. Every threshold below stays UNAPPROVED and INACTIVE.\n")
E(REG, "| C5 kill switch | A manual or automatic trigger (chain, clock, accounting, repeated VOID) | All orders cancelled, subject to D21 | Manual, with an approval record (D23) | — |",
  "| C5 kill switch | A manual or automatic trigger. ~~(chain, clock, accounting, repeated VOID)~~ **[Revision 16, aligned to design 6.6: automatic = accounting failure, chain-verification failure, state- or risk-state reconstruction mismatch, anchor-repository history rewrite. Clock and data failures VOID the session (C4); repeated VOIDs go to D11 review (R1, pending)]** | All orders cancelled, subject to D21 (approved, option b, integrity override; design 17.7) | Manual, with an approval record (D23, pending) | — |")

# D23-D28 table D24 row
E(REG, "| D24 | Membership updates | Point-in-time table keyed by security and ISIN; universe at T = members effective at T+1 as known at T; late discoveries are corrected forward only (design 17.3) | Survivorship bias and retroactive edits are otherwise possible |",
  "| D24 | Membership updates | Point-in-time table keyed by security and ISIN; universe at T = members effective at T+1 as known at T; late discoveries are corrected forward only (design 17.3). **[APPROVED 2026-12-08, with its clarifications and leaver rules; see the status table]** | Survivorship bias and retroactive edits are otherwise possible |")

# recorded decisions: append rows after the D29 NOT APPROVED row
E(REG, "| 2026-12-07 | D29 | **NOT APPROVED / REQUIRES INVESTIGATION** |",
  Path("/tmp/claude-0/-home-user-AURA-Trade-AI/2c45578f-b65c-5585-b449-fa3d36ef69bc/scratchpad/r16/recorded_rows.md").read_text().rstrip("\n")
  + "\n| 2026-12-07 | D29 | **NOT APPROVED / REQUIRES INVESTIGATION** |")

# Part 1 checklist marks
for did, old in [
    ("D4", "| D4 | Dividend = receivable at the ex-date (gross);"),
    ("D5", "| D5 | Unfilled orders carried for up to 5 sessions at the original target; CA exits exempt |"),
    ("D26", "| D26 | A new decision supersedes a carried order (`SUPERSEDED`) |"),
    ("D7", "| D7 | ATR stop and 0.5% per-trade risk are not applied to the paper portfolio |"),
    ("D8", "| D8 | C1–C5 specification, mandatory before start, test layers L1/L2/SCENARIO. **Activates no threshold** |"),
    ("D21", "| D21 | Option **(b)**: CA exits continue during the kill switch,"),
    ("D24", "| D24 | Point-in-time membership by security and ISIN;"),
    ("D27", "| D27 | Fractional CA entitlements floored;"),
]:
    tag = {"D5": " (**APPROVED 2026-12-07**, K = 5; leaver exits also exempt, 2026-12-08)",
           "D8": " (**APPROVED 2026-12-07**; SCENARIO is part of L2)",
           "D21": " (**APPROVED 2026-12-08**)",
           "D24": " (**APPROVED 2026-12-08**)"}.get(did, " (**APPROVED 2026-12-07**)")
    E(REG, old, old.replace(f"| {did} |", f"| {did}{tag} |", 1))

# final classification update
E(REG, "The lists below are otherwise unchanged. Where they name D3 or D6 as \"ready\", that wording is superseded.",
  "The lists below are otherwise unchanged. Where they name D3 or D6 as \"ready\", that wording is superseded.\n\n"
  "**Revision 16 update to this classification:**\n"
  "- APPROVED: D4, D5 (K = 5, leaver exemption) with D26, D7, D8, D21 (option b with the integrity override), D24, D27.\n"
  "- New pending items: CA-X and D21-RC.\n\n"
  "Where list 1 below names them as \"ready\", that wording is superseded. Everything else in the lists is unchanged.")

E(REG, "**REVISION 15: D11, D18 AND G4 CLASSIFIED; AUDIT FINDINGS A1–A4 CORRECTED — NO VALUE APPROVED OR ACTIVATED — PHASE 8A IMPLEMENTATION NOT STARTED.**",
  "**REVISION 15: D11, D18 AND G4 CLASSIFIED; AUDIT FINDINGS A1–A4 CORRECTED — NO VALUE APPROVED OR ACTIVATED — PHASE 8A IMPLEMENTATION NOT STARTED.**\n\n"
  "**REVISION 16: APPROVED DECISIONS RECORDED (D4, D5 + D26, D7, D8, D21, D24, D27); D5/D24 LEAVER EXEMPTION RECORDED; CA-X AND D21-RC ROWS ADDED — PENDING DECISIONS UNCHANGED — NO VALUE APPROVED OR ACTIVATED — G0 NOT COMPLETE — PHASE 8A IMPLEMENTATION NOT STARTED.**")

# =====================================================================================
errors = []
for f, old, new in EDITS:
    n = texts[f].count(old)
    if n != 1:
        errors.append(f"{f.name}: anchor occurs {n}x: {old[:90]!r}")
        continue
    texts[f] = texts[f].replace(old, new, 1)
if errors:
    print("NOT WRITTEN:\n" + "\n".join(errors))
    sys.exit(1)
for f, t in texts.items():
    f.write_text(t)
print(f"applied {len(EDITS)} edits")
