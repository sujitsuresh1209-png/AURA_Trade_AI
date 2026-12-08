#!/usr/bin/env python3
"""Revision 18: record the user's approval of the D25-DC1 evidence precedence order and conflict rule.
All-or-nothing: every anchor must occur exactly once, or nothing is written.
Usage: apply18.py <docs_dir> <user_msg.txt> [--dry-run]"""
import sys, hashlib, pathlib
docs = pathlib.Path(sys.argv[1]); msg = open(sys.argv[2], encoding='utf-8').read()
dry = '--dry-run' in sys.argv
head = msg.split('Your task:')[0]
lines = [l.strip() for l in head.splitlines()[1:] if l.strip()]
VERB = ' '.join(lines).replace('|', '\\|')          # verbatim approval text, line breaks removed
assert VERB.startswith("I explicitly approve Claude's proposed five-step D25 evidence precedence order exactly as written:")
assert VERB.endswith("Conflicting evidence must fall into a class counted in `n_gap` and must create an incident.")

D = docs / 'PHASE8A_PREIMPLEMENTATION_DESIGN.md'
R = docs / 'PHASE8A_DECISION_REGISTER.md'
I15 = docs / 'phase8' / 'I15_MEMBERSHIP_UPDATE_PROCEDURE.md'
texts = {p: p.read_text(encoding='utf-8') for p in (D, R, I15)}
edits = []
def E(p, old, new): edits.append((p, old, new))
NOTE = "approved by you (2026-12-08); recorded in the register only, not yet in a D23/I14 approval record"

# ============================ DESIGN ==========================================
E(D, '**Revision 17 (2026-12-08). Documentation only: your D25 approval recorded and clarifications D25-DC1–DC6 (section 30).**',
'''**Revision 18 (2026-12-08). Documentation only: your approval of the D25-DC1 evidence precedence recorded (section 31).**
- The five-step order (TRANSITION_RESOLVED → PRE_LISTING → SUSPENDED → TRANSITION_UNRESOLVED → MISSING_DATA, first match wins) and the conflict rule (conflicting evidence goes to a class counted in n_gap and raises an incident) are now **approved by you**.
- They are marked so in 18.1, 19.1, 30.2, the test plan (6.8 C4, 10 G2-MEM-07) and I15. The text of the steps is unchanged.
- The rest of D25-DC1 (identifier mapping) stays a Revision 17 clarification. Nothing else changed: X = 3 and Y = 5 stay unapproved and inactive, BE-series exits stay unapproved, and the BE-close question stays open.
- The approval is recorded in the register only. **It is not yet in a D23/I14 approval record**; D23 is still pending. Not G1 approval; nothing implemented, committed or pushed.

**Revision 17 (2026-12-08). Documentation only: your D25 approval recorded and clarifications D25-DC1–DC6 (section 30).**''')

E(D, '| C4 stale data | Every D25 class, the ≥ 3 rule, cut-off, clock offset, membership staleness |',
     '| C4 stale data | Every D25 class, the ≥ 3 rule, cut-off, clock offset, membership staleness. **[Revision 18: includes the approved D25-DC1 precedence: one case per step (TRANSITION_RESOLVED → PRE_LISTING → SUSPENDED → TRANSITION_UNRESOLVED → MISSING_DATA), cases where two steps match (first match wins), and conflicting evidence (a class counted in n_gap, plus an incident). Test design only; no test written]** |')

E(D, 'G2-MEM-07 ISIN change verified or unverified (D25 classes, ~~pending~~ **[Revision 17: approved 2026-12-08; precedence per 18.1, D25-DC1]**);',
     'G2-MEM-07 ISIN change verified or unverified (D25 classes, ~~pending~~ **[Revision 17: approved 2026-12-08; precedence per 18.1, D25-DC1]** **[Revision 18: that precedence order and its conflict rule are approved by you]**);')

E(D, '**Evidence precedence (D25-DC1).** The first step that matches decides the class:',
     f'**Evidence precedence (D25-DC1).** **[Revision 18: this five-step order and the conflict rule below are {NOTE}. The step wording is unchanged from Revision 17.]** The first step that matches decides the class:')

E(D, '**Conflicting evidence fails closed.** If the evidence supports two classes in a way these steps do not settle, the member takes the class that counts in n_gap: TRANSITION_UNRESOLVED for a mapping conflict, MISSING_DATA otherwise. An incident is raised.',
     '**Conflicting evidence fails closed.** If the evidence supports two classes in a way these steps do not settle, the member takes the class that counts in n_gap: TRANSITION_UNRESOLVED for a mapping conflict, MISSING_DATA otherwise. An incident is raised. **[Revision 18: approved by you (2026-12-08), in your words: "Conflicting evidence must fall into a class counted in `n_gap` and must create an incident."]**')

E(D, 'A member priced under its known identifiers has no class and counts nowhere. The mapping and the evidence precedence are in 18.1.]**',
     'A member priced under its known identifiers has no class and counts nowhere. The mapping and the evidence precedence are in 18.1.]** **[Revision 18: the precedence order and conflict rule are approved by you (2026-12-08).]**')

E(D, '| D25-DC1 | Identifier mapping (by `security_id` and ISIN, from D24 records and circulars published by the cut-off) and a five-step evidence precedence, so each unpriced member gets exactly one class. A priced member has no class. Conflicting evidence fails closed to a class counted in n_gap, with an incident |',
     '| D25-DC1 | Identifier mapping (by `security_id` and ISIN, from D24 records and circulars published by the cut-off) and a five-step evidence precedence, so each unpriced member gets exactly one class. A priced member has no class. Conflicting evidence fails closed to a class counted in n_gap, with an incident. **[Revision 18: the precedence order and conflict rule are approved by you (2026-12-08; section 31). The identifier mapping stays a Revision 17 clarification]** |')

E(D, '**G0 is not complete. G1 is not authorised.** No implementation, PRODUCTION profile, broker connection or paper trading is authorised by this revision.',
'''**G0 is not complete. G1 is not authorised.** No implementation, PRODUCTION profile, broker connection or paper trading is authorised by this revision.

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

**G0 is not complete. G1 is not authorised.**''')

E(D, '**REVISION 17: D25 CORE APPROVAL RECORDED (BE-SERIES EXITS EXCLUDED; X AND Y UNAPPROVED AND INACTIVE); CLARIFICATIONS D25-DC1–DC6 APPLIED — OTHER DECISIONS UNCHANGED — NO VALUE APPROVED OR ACTIVATED — G0 NOT COMPLETE — G1 NOT AUTHORISED — PHASE 8A IMPLEMENTATION NOT STARTED.**',
     '**REVISION 17: D25 CORE APPROVAL RECORDED (BE-SERIES EXITS EXCLUDED; X AND Y UNAPPROVED AND INACTIVE); CLARIFICATIONS D25-DC1–DC6 APPLIED — OTHER DECISIONS UNCHANGED — NO VALUE APPROVED OR ACTIVATED — G0 NOT COMPLETE — G1 NOT AUTHORISED — PHASE 8A IMPLEMENTATION NOT STARTED.**\n\n**REVISION 18: D25-DC1 EVIDENCE PRECEDENCE AND CONFLICT RULE APPROVED (REGISTER ONLY; NOT YET IN AN I14 RECORD) — OTHER DECISIONS UNCHANGED — NO VALUE APPROVED OR ACTIVATED — G0 NOT COMPLETE — G1 NOT AUTHORISED — PHASE 8A IMPLEMENTATION NOT STARTED.**')

# ============================ REGISTER ========================================
E(R, '# Phase 8A: Decision Register (Revision 17: D25 core approval recorded; clarifications D25-DC1–DC6.',
     '# Phase 8A: Decision Register (Revision 18: D25-DC1 evidence precedence approved. Revision 17: D25 core approval recorded; clarifications D25-DC1–DC6.')

E(R, '**Revision 17 changes (documentation only; your authorisation of 2026-12-08):**',
'''**Revision 18 changes (documentation only; your authorisation of 2026-12-08):**
- Your approval of the **D25-DC1 evidence precedence** is recorded verbatim under "Recorded user decisions": the five-step order exactly as written in design 18.1, first match wins, and conflicting evidence to a class counted in n_gap with an incident.
- The D25 status row notes it; its earlier wording is unchanged. The identifier-mapping part of D25-DC1 stays a Revision 17 clarification.
- Not yet entered in a D23/I14 approval record (D23 pending). No other decision or status changed.

**Revision 17 changes (documentation only; your authorisation of 2026-12-08):**''')

E(R, 'Clarifications D25-DC1–DC6 are in design 18.1 and 19.1 (summary 30.2). *(Until Revision 16:',
     'Clarifications D25-DC1–DC6 are in design 18.1 and 19.1 (summary 30.2). **Revision 18:** the D25-DC1 evidence precedence order and conflict rule are approved by you (2026-12-08; design 31); register record only, not yet in a D23/I14 approval record. *(Until Revision 16:')

E(R, '| 2026-12-07 | D29 | **NOT APPROVED / REQUIRES INVESTIGATION** |',
     f'| 2026-12-08 | D25-DC1 precedence | **APPROVED** (the order exactly as written in design 18.1, and the conflict rule; Revision 18 records it, dated by your message; not yet in a D23/I14 approval record) | "{VERB}" (line breaks removed) |\n'
     '| 2026-12-07 | D29 | **NOT APPROVED / REQUIRES INVESTIGATION** |')

E(R, '**REVISION 17: D25 CORE APPROVAL RECORDED (BE-SERIES EXITS EXCLUDED; X AND Y UNAPPROVED AND INACTIVE); CLARIFICATIONS D25-DC1–DC6 — OTHER DECISIONS UNCHANGED — NO VALUE APPROVED OR ACTIVATED — G0 NOT COMPLETE — G1 NOT AUTHORISED — PHASE 8A IMPLEMENTATION NOT STARTED.**',
     '**REVISION 17: D25 CORE APPROVAL RECORDED (BE-SERIES EXITS EXCLUDED; X AND Y UNAPPROVED AND INACTIVE); CLARIFICATIONS D25-DC1–DC6 — OTHER DECISIONS UNCHANGED — NO VALUE APPROVED OR ACTIVATED — G0 NOT COMPLETE — G1 NOT AUTHORISED — PHASE 8A IMPLEMENTATION NOT STARTED.**\n\n**REVISION 18: D25-DC1 EVIDENCE PRECEDENCE AND CONFLICT RULE APPROVED (REGISTER ONLY; NOT YET IN AN I14 RECORD) — OTHER DECISIONS UNCHANGED — NO VALUE APPROVED OR ACTIVATED — G0 NOT COMPLETE — G1 NOT AUTHORISED — PHASE 8A IMPLEMENTATION NOT STARTED.**')

# ============================ I15 =============================================
E(I15, '**Status:** this is a draft (Revision 16; **Revision 17:** D25 references updated after your D25 core approval of 2026-12-08), not in effect.',
       '**Status:** this is a draft (Revision 16; **Revision 17:** D25 references updated after your D25 core approval of 2026-12-08; **Revision 18:** the D25-DC1 precedence approval noted), not in effect.')
E(I15, 'mapping and precedence in design 18.1, D25-DC1) |',
       'mapping and precedence in design 18.1, D25-DC1; **Revision 18:** the precedence order TRANSITION_RESOLVED → PRE_LISTING → SUSPENDED → TRANSITION_UNRESOLVED → MISSING_DATA, first match wins, and the conflict rule are approved by you, 2026-12-08) |')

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
