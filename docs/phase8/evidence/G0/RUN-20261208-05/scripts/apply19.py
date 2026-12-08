#!/usr/bin/env python3
"""Revision 19: record the user's approval of the D25-DC1 conflict-classification split.
All-or-nothing: every anchor must occur exactly once, or nothing is written.
Usage: apply19.py <docs_dir> <user_msg.txt> [--dry-run]"""
import sys, hashlib, pathlib
docs = pathlib.Path(sys.argv[1]); msg = open(sys.argv[2], encoding='utf-8').read()
dry = '--dry-run' in sys.argv
head = msg.split('Authorisation:')[0]
VERB = ' '.join(l.strip() for l in head.splitlines()[1:] if l.strip()).replace('|', '\\|')
assert VERB.startswith("I explicitly approve the exact conflict-classification split proposed in Revision 18:")
assert VERB.endswith("* Both classifications create an incident.")

D = docs / 'PHASE8A_PREIMPLEMENTATION_DESIGN.md'
R = docs / 'PHASE8A_DECISION_REGISTER.md'
I15 = docs / 'phase8' / 'I15_MEMBERSHIP_UPDATE_PROCEDURE.md'
texts = {p: p.read_text(encoding='utf-8') for p in (D, R, I15)}
edits = []
def E(p, old, new): edits.append((p, old, new))
SPLIT = "mapping conflict → TRANSITION_UNRESOLVED; any other conflict → MISSING_DATA; both counted in n_gap; both raise an incident"

# ============================ DESIGN ==========================================
E(D, '**Revision 18 (2026-12-08). Documentation only: your approval of the D25-DC1 evidence precedence recorded (section 31).**',
f'''**Revision 19 (2026-12-08). Documentation only: your approval of the D25-DC1 conflict-classification split recorded (section 32).**
- The split ({SPLIT}) is now **approved by you**.
- It is marked so in 18.1, 19.1, 30.2, the test plan (6.8 C4, 10 G2-MEM-07), I15 and the register. The rule text in 18.1 is unchanged.
- The five-step precedence order and the rest of D25 are unchanged. X = 3 and Y = 5 stay unapproved and inactive, BE-series exits stay unapproved, and the BE-close question stays open.
- Recorded in the register only. **It is not yet in a D23/I14 approval record**; D23 is still pending. Not G1 approval; nothing implemented, committed or pushed.

**Revision 18 (2026-12-08). Documentation only: your approval of the D25-DC1 evidence precedence recorded (section 31).**''')

E(D, 'and conflicting evidence (a class counted in n_gap, plus an incident). Test design only; no test written]**',
     'and conflicting evidence (a class counted in n_gap, plus an incident). Test design only; no test written]** **[Revision 19: with the approved split, two conflict cases: a mapping conflict → TRANSITION_UNRESOLVED, and any other conflict → MISSING_DATA. Each is counted in n_gap, raises an incident, and is never priced, TRANSITION_RESOLVED or excused. Test design only; no test written]**')

E(D, '**[Revision 18: that precedence order and its conflict rule are approved by you]**);',
     '**[Revision 18: that precedence order and its conflict rule are approved by you]** **[Revision 19: an ambiguous or conflicting mapping is TRANSITION_UNRESOLVED, in n_gap, with an incident (approved split)]**);')

E(D, 'Conflicting evidence must fall into a class counted in `n_gap` and must create an incident."]**',
     f'Conflicting evidence must fall into a class counted in `n_gap` and must create an incident."]** **[Revision 19: the split in this paragraph ({SPLIT}) is approved by you (2026-12-08); register record only, not yet in a D23/I14 approval record. A member with conflicting evidence is never resolved into an ordinary valid state: it is never priced, TRANSITION_RESOLVED, SUSPENDED or PRE_LISTING.]**')

E(D, ' **[Revision 18: the precedence order and conflict rule are approved by you (2026-12-08).]**',
     ' **[Revision 18: the precedence order and conflict rule are approved by you (2026-12-08).]** **[Revision 19: so is the conflict split: mapping conflict → TRANSITION_UNRESOLVED, any other conflict → MISSING_DATA, both in n_gap, both with an incident.]**')

E(D, 'The identifier mapping stays a Revision 17 clarification]** |',
     'The identifier mapping stays a Revision 17 clarification]** **[Revision 19: the conflict split (mapping → TRANSITION_UNRESOLVED; other → MISSING_DATA; both n_gap; both incident) is approved by you (2026-12-08; section 32)]** |')

E(D, '- The test-plan notes are test design. No test, source, configuration or CI file was changed.\n\n**G0 is not complete. G1 is not authorised.**',
f'''- The test-plan notes are test design. No test, source, configuration or CI file was changed.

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

**G0 is not complete. G1 is not authorised.**''')

E(D, '**REVISION 18: D25-DC1 EVIDENCE PRECEDENCE AND CONFLICT RULE APPROVED (REGISTER ONLY; NOT YET IN AN I14 RECORD) — OTHER DECISIONS UNCHANGED — NO VALUE APPROVED OR ACTIVATED — G0 NOT COMPLETE — G1 NOT AUTHORISED — PHASE 8A IMPLEMENTATION NOT STARTED.**',
     '**REVISION 18: D25-DC1 EVIDENCE PRECEDENCE AND CONFLICT RULE APPROVED (REGISTER ONLY; NOT YET IN AN I14 RECORD) — OTHER DECISIONS UNCHANGED — NO VALUE APPROVED OR ACTIVATED — G0 NOT COMPLETE — G1 NOT AUTHORISED — PHASE 8A IMPLEMENTATION NOT STARTED.**\n\n**REVISION 19: D25-DC1 CONFLICT-CLASSIFICATION SPLIT APPROVED (REGISTER ONLY; NOT YET IN AN I14 RECORD) — OTHER DECISIONS UNCHANGED — NO VALUE APPROVED OR ACTIVATED — G0 NOT COMPLETE — G1 NOT AUTHORISED — PHASE 8A IMPLEMENTATION NOT STARTED.**')

# ============================ REGISTER ========================================
E(R, '# Phase 8A: Decision Register (Revision 18: D25-DC1 evidence precedence approved.',
     '# Phase 8A: Decision Register (Revision 19: D25-DC1 conflict split approved. Revision 18: D25-DC1 evidence precedence approved.')

E(R, '**Revision 18 changes (documentation only; your authorisation of 2026-12-08):**',
f'''**Revision 19 changes (documentation only; your authorisation of 2026-12-08):**
- Your approval of the **D25-DC1 conflict-classification split** is recorded verbatim under "Recorded user decisions": {SPLIT}.
- The D25 status row notes it; its earlier wording is unchanged. The precedence order is unchanged.
- Not yet entered in a D23/I14 approval record (D23 pending). No other decision or status changed.

**Revision 18 changes (documentation only; your authorisation of 2026-12-08):**''')

E(R, 'register record only, not yet in a D23/I14 approval record. *(Until Revision 16:',
     f'register record only, not yet in a D23/I14 approval record. **Revision 19:** the conflict split ({SPLIT}) is approved by you (2026-12-08; design 32); register record only, not yet in a D23/I14 approval record. *(Until Revision 16:')

E(R, '| 2026-12-07 | D29 | **NOT APPROVED / REQUIRES INVESTIGATION** |',
     f'| 2026-12-08 | D25-DC1 conflict split | **APPROVED** (the split as written in design 18.1; Revision 19 records it, dated by your message; not yet in a D23/I14 approval record) | "{VERB}" (line breaks removed) |\n'
     '| 2026-12-07 | D29 | **NOT APPROVED / REQUIRES INVESTIGATION** |')

E(R, '**REVISION 18: D25-DC1 EVIDENCE PRECEDENCE AND CONFLICT RULE APPROVED (REGISTER ONLY; NOT YET IN AN I14 RECORD) — OTHER DECISIONS UNCHANGED — NO VALUE APPROVED OR ACTIVATED — G0 NOT COMPLETE — G1 NOT AUTHORISED — PHASE 8A IMPLEMENTATION NOT STARTED.**',
     '**REVISION 18: D25-DC1 EVIDENCE PRECEDENCE AND CONFLICT RULE APPROVED (REGISTER ONLY; NOT YET IN AN I14 RECORD) — OTHER DECISIONS UNCHANGED — NO VALUE APPROVED OR ACTIVATED — G0 NOT COMPLETE — G1 NOT AUTHORISED — PHASE 8A IMPLEMENTATION NOT STARTED.**\n\n**REVISION 19: D25-DC1 CONFLICT-CLASSIFICATION SPLIT APPROVED (REGISTER ONLY; NOT YET IN AN I14 RECORD) — OTHER DECISIONS UNCHANGED — NO VALUE APPROVED OR ACTIVATED — G0 NOT COMPLETE — G1 NOT AUTHORISED — PHASE 8A IMPLEMENTATION NOT STARTED.**')

# ============================ I15 =============================================
E(I15, '**Revision 18:** the D25-DC1 precedence approval noted), not in effect.',
       '**Revision 18:** the D25-DC1 precedence approval noted; **Revision 19:** the conflict-split approval noted), not in effect.')
E(I15, 'otherwise TRANSITION_UNRESOLVED (D25 classes, ~~**[PENDING]**~~ **approved 2026-12-08**) |',
       'otherwise TRANSITION_UNRESOLVED (D25 classes, ~~**[PENDING]**~~ **approved 2026-12-08**). **Revision 19:** a mapping conflict (two candidate rows for one member, or one row for two members) is TRANSITION_UNRESOLVED, counted in n_gap, with an incident; any other conflict is MISSING_DATA, likewise (approved split, 2026-12-08) |')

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
