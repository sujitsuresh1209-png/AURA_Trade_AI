#!/usr/bin/env python3
"""Revision 17: record D25 core approval and clarifications D25-DC1..DC6.
All-or-nothing: every anchor must occur exactly once, or nothing is written.
Usage: apply17.py <docs_dir> <user_msg.txt> <sec30.md> [--dry-run]"""
import sys, re, hashlib, pathlib
docs = pathlib.Path(sys.argv[1]); msg = open(sys.argv[2], encoding='utf-8').read()
sec30 = open(sys.argv[3], encoding='utf-8').read().rstrip('\n')
dry = '--dry-run' in sys.argv

# ---- verbatim pieces from the user's message -------------------------------
APPROVAL = 'D25 — APPROVE CORE D25 with the stated exclusions and clarifications.'
assert ('"' + APPROVAL + '"') in msg
scope = msg.split('Record D25 as APPROVED, with the exact scope:')[1].split('2. Apply the six documentation clarifications')[0]
def flat(t):
    lines = [l.strip() for l in t.strip().splitlines() if l.strip()]
    out = []
    for l in lines:
        if l.startswith('* '):
            out.append((' • ' if out else '• ') + l[2:])
        else:
            out.append((' ' if out else '') + l)
    return ''.join(out).replace('|', '\\|')
SCOPE = flat(scope)
dcs = re.findall(r'^(DC[1-6]\. .*)$', msg, re.M); assert len(dcs) == 6
DCS = ' '.join(dcs)
auth = msg.split('You are authorised to:')[1].split('You are NOT authorised to:')[0]
notauth = msg.split('You are NOT authorised to:')[1].split('1. Record the exact D25 decision')[0]
AUTH = flat(auth); NOTAUTH = flat(notauth)

D = docs / 'PHASE8A_PREIMPLEMENTATION_DESIGN.md'
R = docs / 'PHASE8A_DECISION_REGISTER.md'
I14 = docs / 'phase8' / 'I14_APPROVAL_RECORD_PROCEDURE.md'
I15 = docs / 'phase8' / 'I15_MEMBERSHIP_UPDATE_PROCEDURE.md'
texts = {p: p.read_text(encoding='utf-8') for p in (D, R, I14, I15)}
edits = []
def E(p, old, new): edits.append((p, old, new))
A17 = 'Revision 17'

# ============================ DESIGN ==========================================
E(D, '**Revision 16 (2026-12-08). Documentation only: your approvals recorded and corrections DC1–DC13 (section 29).**',
'''**Revision 17 (2026-12-08). Documentation only: your D25 approval recorded and clarifications D25-DC1–DC6 (section 30).**
- D25 is **APPROVED (core)**, with your stated exclusions and clarifications: the five classes, mechanical evidence-based classification, the four counts, the trigger **forms** and the EQ full-exit evidence process.
- **Not approved:** X = 3 and Y = 5 (D18 parameters; unapproved and inactive), and BE-series exits (D25-BE; they need TB5 evidence and your separate approval).
- Clarifications D25-DC1–DC6 are written into 18.1 and 19.1, with cross-references in 5.3, 10, 17.3, 19.4, 20.3, 29.1, 29.2 and 29.6, the register and the I14/I15 drafts. (They are numbered D25-DC1…DC6 so they are not confused with the Revision 16 corrections DC1–DC13.)
- No other decision or status changed. No threshold activated. This is not G1 approval. Nothing implemented, committed or pushed.

**Revision 16 (2026-12-08). Documentation only: your approvals recorded and corrections DC1–DC13 (section 29).**''')

E(D, 'G2-MEM-07 ISIN change verified or unverified (D25 classes, pending); G2-MEM-08 pre-listing constituent (D25 PRE_LISTING, pending; CA-X pending);',
     'G2-MEM-07 ISIN change verified or unverified (D25 classes, ~~pending~~ **[Revision 17: approved 2026-12-08; precedence per 18.1, D25-DC1]**); G2-MEM-08 pre-listing constituent (D25 PRE_LISTING, ~~pending~~ **[Revision 17: approved 2026-12-08; a leaver exit is deferred, not discarded, D25-DC3]**; CA-X pending);')

E(D, '- *Revision 4 (D25, pending):* price coverage is checked **per security**.',
     '- *Revision 4 (D25, pending; **[Revision 17: D25 core APPROVED 2026-12-08 (section 30); the value 3 stays an unapproved, inactive D18 parameter]**):* price coverage is checked **per security**.')

E(D, 'It is the D25 class PRE_LISTING (18.1, D25 pending),',
     'It is the D25 class PRE_LISTING (18.1, ~~D25 pending~~ **[Revision 17: D25 core APPROVED 2026-12-08]**),')

E(D, "These class names are D25's, and D25 is **PENDING**.",
     "These class names are D25's, and ~~D25 is **PENDING**~~ **[Revision 17: D25 core APPROVED 2026-12-08 (section 30); identifier mapping and evidence precedence in 18.1 (D25-DC1)]**.")

E(D, "**Classification.** It is done mechanically from evidence published by T's cut-off, hashed and stored. The operator cannot reclassify after the cut-off to rescue a session.",
"""**Classification.** It is done mechanically from evidence published by T's cut-off, hashed and stored. The operator cannot reclassify after the cut-off to rescue a session.

**[Revision 17: D25 core APPROVED (2026-12-08; section 30). Clarifications D25-DC1, D25-DC2 and D25-DC5 follow.]**

**Identifier mapping (D25-DC1).** Before classification, each current member (M_T, D24) is resolved by `security_id` to its known ISIN and symbol. The sources are the membership table (D24) and the symbol-change and ISIN-change circulars, or verified CA records, published by T's cut-off. Rows are matched by ISIN or `security_id`, never by today's symbol alone.
- A member with exactly one valid row under its known identifiers is **priced**. It has no D25 class and counts nowhere.
- Every other member receives **exactly one** class, by the first matching step below.

**Evidence precedence (D25-DC1).** The first step that matches decides the class:
1. **TRANSITION_RESOLVED:** exactly one valid row exists under an identifier mapped from the member by evidence published by the cut-off, and that row is mapped to no other member.
2. **PRE_LISTING:** the NSE Indices inclusion notice names the member, and the exchange's files show it is not yet listed.
3. **SUSPENDED:** official suspension evidence published by the cut-off is in force at T (D25-DC2), and no exchange file for T shows the security trading.
4. **TRANSITION_UNRESOLVED:** no valid row under the known identifiers, and a rename or ISIN change is suspected but not evidenced. Also any ambiguous mapping: two candidate rows for one member, or one row mapped to two members.
5. **MISSING_DATA:** every other case. This includes an invalid row, and a suspension contradicted by the exchange's files.

**Conflicting evidence fails closed.** If the evidence supports two classes in a way these steps do not settle, the member takes the class that counts in n_gap: TRANSITION_UNRESOLVED for a mapping conflict, MISSING_DATA otherwise. An incident is raised.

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
- Session evidence is append-only, like every chain record.""")

E(D, '| **No**, if evidenced. Without evidence it is MISSING_DATA |',
     '| **No**, if evidenced. Without evidence it is MISSING_DATA. **[Revision 17, D25-DC2: only while the evidence is in force at T. If the exchange shows trading resumed, or the evidence is withdrawn or lapsed, and our row is missing, it is MISSING_DATA]** |')

E(D, '  - The value 3 is an unapproved D18 parameter.',
     '  - The value 3 is an unapproved D18 parameter. **[Revision 17: the form (n_gap ≥ X → VOID) is approved with D25. X = 3 stays an unapproved, inactive D18 parameter.]**')

E(D, 'if PRE_LISTING + SUSPENDED members ≥ 5 at once (proposed), raise an incident and a validity review.',
     'if PRE_LISTING + SUSPENDED members ≥ 5 at once (~~proposed~~ **[Revision 17: the form n_excused + n_prelist ≥ Y → incident and validity review, never VOID, is approved with D25 (19.1). Y = 5 stays an unapproved, inactive D18 parameter]**), raise an incident and a validity review.')

E(D, '| Not tradable: no orders. From listing, normal rules |',
     '| Not tradable: no orders. From listing, normal rules. **[Revision 17, D25-DC3: an outstanding exit obligation is deferred, not discarded (below)]** |')

E(D, '| No buys or trims. Exits recorded `NOT_TRADABLE` each session until a valid row reappears |',
     '| No buys or trims. Exits recorded `NOT_TRADABLE` each session until a valid row reappears. **[Revision 17, D25-DC3: `NOT_TRADABLE` defers the exit; it never discards it (below)]** |')

E(D, "- **Commit at T:** allowed for MISSING_DATA and TRANSITION_UNRESOLVED (the security is presumed trading). Not committed for SUSPENDED or PRE_LISTING, which are recorded `NOT_TRADABLE`.",
"""- **Commit at T:** allowed for MISSING_DATA and TRANSITION_UNRESOLVED (the security is presumed trading). Not committed for SUSPENDED or PRE_LISTING, which are recorded `NOT_TRADABLE`.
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
  - CA exits are unchanged. Their own rules are CA-X (pending).""")

E(D, '     D25 itself is still **PENDING**.',
     '     ~~D25 itself is still **PENDING**.~~ **[Revision 17: D25 core APPROVED 2026-12-08, including this EQ full-exit evidence process (section 30).]**')

E(D, '  4. Series: EQ; or **BE (trade-for-trade, compulsory delivery) for exits only — proposed, not yet approved**.',
"""  4. Series: EQ; or **BE (trade-for-trade, compulsory delivery) for exits only — proposed, not yet approved**.

     **[Revision 17, D25-DC4.]**
     - **EQ exits** are within the approved D25 scope.
     - **BE-series exits are not approved.** They are excluded from D25 (D25-BE, B8) and need TB5 evidence and your separate approval.
     - Until then, an exit whose only T+1 row is in series BE is not filled. It stays open and is retried (D25-DC3).
     - The D29 limit source reads `PricRg` for series EQ or BE (26.2, 26.3). That is evidence handling only, not an approval of BE exits.""")

E(D, '- **Never** a fill at the close, last traded price, VWAP, an earlier price or an estimate. Without that evidence the exit stays unfilled and is retried.',
"""- **Never** a fill at the close, last traded price, VWAP, an earlier price or an estimate. Without that evidence the exit stays unfilled and is retried.

**D25 overrides none of the following (Revision 17, D25-DC6).** D25 cannot override or relax them, or create an exception to them:
- **D21 integrity restrictions.** Integrity triggers always override. D25 creates no kill-switch exception (17.7, 29.3).
- **D29 evidence.** The D29-T/D29-R price and band evidence, including the one-tick test and fail-closed handling (26.2, 26.3).
- **D5 and D26.** The carry-over rules, including K = 5 and its exemptions, and supersession (29.2).
- **D24.** Point-in-time membership and the leaver-exit rules 1–4 with their constraints (17.3, 29.2).

Where D25 appears to conflict with one of these, the other rule governs, and an incident is raised.""")

E(D, 'Each member has exactly one D25 class (18.1).',
     'Each member has exactly one D25 class (18.1). **[Revision 17, D25-DC1: this means each member without a valid row under its known identifiers. A member priced under its known identifiers has no class and counts nowhere. The mapping and the evidence precedence are in 18.1.]**')

E(D, "If the security reappears in the exchange's files but our row is missing, it becomes MISSING_DATA that day.",
     "If the security reappears in the exchange's files but our row is missing, it becomes MISSING_DATA that day. **[Revision 17, D25-DC2: SUSPENDED is excused only while valid official suspension evidence is in force at T. It is MISSING_DATA when the exchange's files show trading resumed, or when the evidence is withdrawn or lapsed.]**")

E(D, "- **All four counts are stored in every session's record and reported.**",
     "- **All four counts are stored in every session's record and reported.**\n- **[Revision 17, D25-DC5] Immutable after T's cut-off.** The classes, their evidence hashes and all four counts are anchored with the session record and never changed afterwards. Later evidence is recorded as a new linked incident record. Session evidence is append-only (18.1).")

E(D, '- Both thresholds (3 and 5) are D18 parameters: **unapproved**.',
     '- Both thresholds (3 and 5) are D18 parameters: **unapproved**. **[Revision 17: D25 approves the trigger forms (≥ X → VOID; ≥ Y → incident and validity review). X = 3 and Y = 5 stay unapproved and inactive (28.2 items 11 and 12).]**')

E(D, '| D25 | Classes, and the separation of counts and triggers (18.1, 19.1); not the BE item |',
     '| D25 | Classes, and the separation of counts and triggers (18.1, 19.1); not the BE item. **[Revision 17: APPROVED (core), 2026-12-08 (section 30). The BE item and the values X and Y are not approved]** |')

E(D, '- D25 BE-series exits (B8).',
     '- D25 BE-series exits (B8). **[Revision 17: still pending; excluded from the D25 approval. Needs TB5 evidence and your separate approval.]**')

E(D, '  - Approving D25 approves the classes, the counts and the form of the triggers. **It does not approve the numbers 3 or 5.**',
     '  - Approving D25 approves the classes, the counts and the form of the triggers. **It does not approve the numbers 3 or 5.** **[Revision 17: D25 was approved on exactly this basis (2026-12-08). The numbers 3 and 5 remain unapproved and inactive.]**')

E(D, 'D24 (approved), D25 (pending), D9 methodology (pending)',
     'D24 (approved), D25 (pending; **[Revision 17: core APPROVED 2026-12-08; BE-series exits pending]**), D9 methodology (pending)')

E(D, '- D25 commit rules: suspended or pre-listing members are recorded `NOT_TRADABLE` and retried (D25 pending);',
     '- D25 commit rules: suspended or pre-listing members are recorded `NOT_TRADABLE` and retried (~~D25 pending~~ **[Revision 17: D25 core APPROVED 2026-12-08. `NOT_TRADABLE` defers a leaver exit and never discards it (18.1, D25-DC3)]**);')

E(D, '- D25 (classes, counts, trigger forms);',
     '- ~~D25 (classes, counts, trigger forms);~~ **[Revision 17: D25 core APPROVED 2026-12-08 (section 30)]**')

E(D, '- D25-BE (TB5);',
     '- D25-BE (TB5); **[Revision 17: still unapproved. Excluded from the D25 approval; needs TB5 evidence and your separate approval]**')

E(D, '**G0 is not complete.** Pending decisions, evidence-dependent items and the frozen design reference remain.',
      '**G0 is not complete.** Pending decisions, evidence-dependent items and the frozen design reference remain.\n\n' + sec30)

E(D, '**REVISION 16: APPROVED DECISIONS RECORDED; D5/D24 LEAVER EXEMPTION RECORDED; CORRECTIONS DC1–DC13 APPLIED — PENDING DECISIONS UNCHANGED — NO VALUE APPROVED OR ACTIVATED — G0 NOT COMPLETE — PHASE 8A IMPLEMENTATION NOT STARTED.**',
      '**REVISION 16: APPROVED DECISIONS RECORDED; D5/D24 LEAVER EXEMPTION RECORDED; CORRECTIONS DC1–DC13 APPLIED — PENDING DECISIONS UNCHANGED — NO VALUE APPROVED OR ACTIVATED — G0 NOT COMPLETE — PHASE 8A IMPLEMENTATION NOT STARTED.**\n\n**REVISION 17: D25 CORE APPROVAL RECORDED (BE-SERIES EXITS EXCLUDED; X AND Y UNAPPROVED AND INACTIVE); CLARIFICATIONS D25-DC1–DC6 APPLIED — OTHER DECISIONS UNCHANGED — NO VALUE APPROVED OR ACTIVATED — G0 NOT COMPLETE — G1 NOT AUTHORISED — PHASE 8A IMPLEMENTATION NOT STARTED.**')

# ============================ REGISTER ========================================
E(R, '# Phase 8A: Decision Register (Revision 16: approved decisions recorded; D5/D24 leaver exemption; corrections DC1–DC13)',
     '# Phase 8A: Decision Register (Revision 17: D25 core approval recorded; clarifications D25-DC1–DC6. Revision 16: approved decisions recorded; D5/D24 leaver exemption; corrections DC1–DC13)')

E(R, '**Revision 16 changes (documentation only; your authorisation of 2026-12-08):**',
'''**Revision 17 changes (documentation only; your authorisation of 2026-12-08):**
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

**Revision 16 changes (documentation only; your authorisation of 2026-12-08):**''')

E(R, 'D25 (missing prices; pending)',
     'D25 (missing prices; pending; **[Revision 17: core approved 2026-12-08; BE-series exits pending]**)')

E(R, 'Does not approve D25, CA-X or any D18 value. *(Until Revision 15: PENDING USER APPROVAL.)*',
     'Does not approve D25, CA-X or any D18 value. **[Revision 17: D25 core was approved separately, on 2026-12-08.]** *(Until Revision 15: PENDING USER APPROVAL.)*')

E(R, 'C4; D25 (pending) for the class names;',
     'C4; D25 (~~pending~~ core approved 2026-12-08, Revision 17) for the class names;')

E(R, '| D25 | Missing-price classes and counts | PENDING USER APPROVAL (design 18.1, 19.1): **n_gap ≥ 3 → VOID**; **n_excused + n_prelist ≥ 5 → review**; n_stale has no validity effect. BE-series exits: PROPOSED. The values 3 and 5 are D18 parameters | Approve the classes, counts and triggers | C4, D24 |',
     '| D25 | Missing-price classes and counts | **APPROVED: core D25, with the stated exclusions and clarifications** (2026-12-08; design 18.1, 19.1, 30). '
     '**Approved:** the five classes (TRANSITION_RESOLVED, TRANSITION_UNRESOLVED, PRE_LISTING, SUSPENDED, MISSING_DATA); mechanical, evidence-based classification from evidence published by T\'s cut-off, hashed and stored, with no retrospective reclassification; the four counts n_gap, n_excused, n_prelist and n_stale; the trigger **forms** (n_gap ≥ X → VOID; n_excused + n_prelist ≥ Y → incident and validity review, never automatic VOID; n_stale has no session-validity effect); and the EQ full-exit evidence process (commit without T\'s close; fill only on valid T+1 official price, identifier mapping, opening-price and band evidence; no estimated, stale or substituted price). '
     '**Not approved:** X = 3 and Y = 5 (D18 parameters, unapproved and inactive); BE-series exits (D25-BE: PROPOSED; TB5 evidence and your separate approval needed). '
     '**Preserved:** D24 membership and leaver rules 1–4 with the K = 5 exemption (`NOT_TRADABLE` defers a leaver exit and never discards it); the D21 integrity override; all execution-evidence restrictions. D25 creates no kill-switch exception. '
     'Clarifications D25-DC1–DC6 are in design 18.1 and 19.1 (summary 30.2). '
     '*(Until Revision 16: PENDING USER APPROVAL (design 18.1, 19.1): **n_gap ≥ 3 → VOID**; **n_excused + n_prelist ≥ 5 → review**; n_stale has no validity effect. BE-series exits: PROPOSED. The values 3 and 5 are D18 parameters.)* '
     '| X and Y (D18, separate approval records); D25-BE (TB5 and your approval); the BE-close classification point (design 30.4; not decided) | C4, D24; D18 (values); D21; D29 |')

E(R, "- **D8 goes with D21, D24 and D25.** C5's handling of CA exits is D21; C4's rules are D24 and D25. D8 can be approved together with them or after them.",
     "- **D8 goes with D21, D24 and D25.** C5's handling of CA exits is D21; C4's rules are D24 and D25. D8 can be approved together with them or after them. **[Revision 17: D8, D21, D24 and D25 (core) are now all approved. D25-BE (not approved), the D21-RC entries and every D18 value remain open.]**")

E(R, '(design 17.4) | Replaces "any missing → VOID" (X2) |',
     '(design 17.4) | Replaces "any missing → VOID" (X2). **[Revision 17: superseded by the D25 approval (status table; design 18.1, 19.1, 30): classes, with n_gap ≥ X → VOID. X = 3 is unapproved]** |')

E(R, '| 2026-12-07 | D29 | **NOT APPROVED / REQUIRES INVESTIGATION** |',
     f'| 2026-12-08 | D25 | **APPROVED: core D25, with the stated exclusions and clarifications** (BE-series exits excluded; X and Y not approved; Revision 17 records it, dated by your message) | "{APPROVAL}" Scope, as stated in your message (line breaks removed; bullets shown as •): "{SCOPE}" |\n'
     f'| 2026-12-08 | D25-DC1–DC6 | **DOCUMENTATION AUTHORISED** (not a decision; not G1 approval) | "You are authorised to: {AUTH}" "You are NOT authorised to: {NOTAUTH}" (bullets shown as •) "{DCS}" |\n'
     '| 2026-12-07 | D29 | **NOT APPROVED / REQUIRES INVESTIGATION** |')

E(R, '| D25 | Classes (TRANSITION_RESOLVED or UNRESOLVED, PRE_LISTING, SUSPENDED, MISSING_DATA);',
     '| D25 (**APPROVED 2026-12-08**: core; BE-series exits excluded) | Classes (TRANSITION_RESOLVED or UNRESOLVED, PRE_LISTING, SUSPENDED, MISSING_DATA);')

E(R, '| D25-BE | Exits in the BE series (B8) |',
     '| D25-BE | Exits in the BE series (B8). **[Revision 17: still PROPOSED and unapproved. Excluded from the D25 approval; needs TB5 evidence and your separate approval]** |')

E(R, '- D25 (classes and rule; not the BE-series item).',
     '- ~~D25 (classes and rule; not the BE-series item).~~ **[Revision 17: D25 core APPROVED 2026-12-08.]**')

E(R, '- **D25:** BE-series exits.',
     '- **D25:** BE-series exits. **[Revision 17: still open. Needs TB5 evidence and your separate approval.]**')

E(R, '**REVISION 16: APPROVED DECISIONS RECORDED (D4, D5 + D26, D7, D8, D21, D24, D27); D5/D24 LEAVER EXEMPTION RECORDED; CA-X AND D21-RC ROWS ADDED — PENDING DECISIONS UNCHANGED — NO VALUE APPROVED OR ACTIVATED — G0 NOT COMPLETE — PHASE 8A IMPLEMENTATION NOT STARTED.**',
     '**REVISION 16: APPROVED DECISIONS RECORDED (D4, D5 + D26, D7, D8, D21, D24, D27); D5/D24 LEAVER EXEMPTION RECORDED; CA-X AND D21-RC ROWS ADDED — PENDING DECISIONS UNCHANGED — NO VALUE APPROVED OR ACTIVATED — G0 NOT COMPLETE — PHASE 8A IMPLEMENTATION NOT STARTED.**\n\n**REVISION 17: D25 CORE APPROVAL RECORDED (BE-SERIES EXITS EXCLUDED; X AND Y UNAPPROVED AND INACTIVE); CLARIFICATIONS D25-DC1–DC6 — OTHER DECISIONS UNCHANGED — NO VALUE APPROVED OR ACTIVATED — G0 NOT COMPLETE — G1 NOT AUTHORISED — PHASE 8A IMPLEMENTATION NOT STARTED.**')

# ============================ I14 / I15 =======================================
E(I14, 'Examples: D29-R (paper-trading simulation only), D6 (design approved, tests pending) and D1 (provisional).',
       'Examples: D29-R (paper-trading simulation only), D6 (design approved, tests pending) and D1 (provisional). **[Revision 17]** Also D25: core approved, with BE-series exits excluded and X and Y not approved.')
E(I14, '- The D18 values: none is approved.',
       '- The D18 values: none is approved. **[Revision 17]** This includes X = 3 and Y = 5 under D25.')

E(I15, '**Status:** this is a draft (Revision 16), not in effect.',
       '**Status:** this is a draft (Revision 16; **Revision 17:** D25 references updated after your D25 core approval of 2026-12-08), not in effect.')
E(I15, '| Renames and ISIN transitions (D25 classes, **[PENDING]**) |',
       '| Renames and ISIN transitions (D25 classes, ~~**[PENDING]**~~ **approved 2026-12-08**; mapping and precedence in design 18.1, D25-DC1) |')
E(I15, '| Pre-listing constituents (D25 PRE_LISTING **[PENDING]**; CA-X **[PENDING]**) |',
       '| Pre-listing constituents (D25 PRE_LISTING ~~**[PENDING]**~~ **approved 2026-12-08**; CA-X **[PENDING]**) |')
E(I15, '   - failed exits are retried, exempt from K = 5, with no bypass of evidence or integrity rules.',
       '   - failed exits are retried, exempt from K = 5, with no bypass of evidence or integrity rules;\n   - **[Revision 17, D25-DC3]** a leaver exit for a SUSPENDED or PRE_LISTING security is recorded `NOT_TRADABLE`. That **defers** it; it is never discarded. It is committed by the first decision at which it is tradable, in series EQ only (BE-series exits are not approved; D25-DC4).')
E(I15, 'otherwise TRANSITION_UNRESOLVED (D25 classes, **[PENDING]**) |',
       'otherwise TRANSITION_UNRESOLVED (D25 classes, ~~**[PENDING]**~~ **approved 2026-12-08**) |')
E(I15, '| Pre-listing constituent | D25 PRE_LISTING (**[PENDING]**); entitlement unvalued until listing |',
       '| Pre-listing constituent | D25 PRE_LISTING (~~**[PENDING]**~~ **approved 2026-12-08**); entitlement unvalued until listing |')

# ---- apply all-or-nothing --------------------------------------------------
new = dict(texts); bad = []
for p, old, nw in edits:
    c = new[p].count(old)
    if c != 1: bad.append((p.name, c, old[:90])); continue
    new[p] = new[p].replace(old, nw)
if bad:
    for b in bad: print('ANCHOR FAIL', b)
    sys.exit(1)
for p in new:
    print(p.name, 'edits:', sum(1 for e in edits if e[0] == p), 'sha256:', hashlib.sha256(new[p].encode()).hexdigest(), 'lines:', new[p].count('\n'))
if not dry:
    for p in new: p.write_text(new[p], encoding='utf-8')
    print('WRITTEN')
else:
    print('DRY RUN OK')
