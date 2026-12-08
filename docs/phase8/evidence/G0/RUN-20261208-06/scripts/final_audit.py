#!/usr/bin/env python3
"""Final cumulative read-only audit (Revisions 16-19). Reads files; writes nothing but stdout."""
import difflib, hashlib, os, re, subprocess, sys
from pathlib import Path
ROOT = Path(sys.argv[1]); SEC = sys.argv[2]
EV = ROOT / "docs/phase8/evidence/G0"
REV = {15: EV / "RUN-20261208-02/pre_edit", 16: EV / "RUN-20261208-03/pre_edit/docs", 17: EV / "RUN-20261208-04/pre_edit/docs", 18: EV / "RUN-20261208-05/pre_edit/docs"}
def load(rev, name):
    if rev == 19: return (ROOT / "docs" / name).read_text()
    p = REV[rev] / (Path(name).name if rev == 15 else name)
    return p.read_text() if p.is_file() else None
DES, REGN = "PHASE8A_PREIMPLEMENTATION_DESIGN.md", "PHASE8A_DECISION_REGISTER.md"
des, reg = load(19, DES), load(19, REGN)
i14 = (ROOT / "docs/phase8/I14_APPROVAL_RECORD_PROCEDURE.md").read_text()
i15 = (ROOT / "docs/phase8/I15_MEMBERSHIP_UPDATE_PROCEDURE.md").read_text()
active = lambda t: re.sub(r"~~.*?~~", "", t, flags=re.S)
fails = 0
def show(ok, label, detail=""):
    global fails; fails += not ok
    print(f"  [{'OK ' if ok else 'GAP'}] {label}" + (f" -- {detail}" if detail else "")); return ok
def sec(t, a, b): i = t.index(a); return t[i:t.index(b, i + len(a))]
def rows(t):
    out, on, k = {}, False, None
    for ln in t.splitlines():
        if ln.startswith("## Status of every decision"): on = True; continue
        if on and ln.startswith("### "): break
        if not on: continue
        if ln.startswith("| ") and not ln.startswith("| ID") and not ln.startswith("|---"):
            k = ln.strip("|").split("|")[0].strip(); out[k] = ln
        elif k: out[k] += "\n" + ln
    return out
def cell(r): return [c.strip() for c in r.strip("|").split("|")][2] if r else ""
def recorded(t):
    return [ln for ln in t.splitlines() if ln.startswith("| 20")]
def msg(run): return (EV / run / "scripts/user_msg.txt").read_text()
ORDER = ["TRANSITION_RESOLVED", "PRE_LISTING", "SUSPENDED", "TRANSITION_UNRESOLVED", "MISSING_DATA"]

if SEC == "3":
    print("SECTION 3: approval records")
    st = rows(reg); d25 = st.get("D25", "")
    show(cell(d25).startswith("**APPROVED: core D25, with the stated exclusions and clarifications** (2026-12-08"), "D25 status: APPROVED core, dated 2026-12-08")
    for n in ("the five classes", "no retrospective reclassification", "n_gap, n_excused, n_prelist and n_stale",
              "n_gap ≥ X → VOID", "n_excused + n_prelist ≥ Y → incident and validity review, never automatic VOID", "n_stale has no session-validity effect",
              "EQ full-exit evidence process", "**Not approved:** X = 3 and Y = 5 (D18 parameters, unapproved and inactive)",
              "BE-series exits (D25-BE: PROPOSED; TB5 evidence and your separate approval needed)", "K = 5 exemption", "never discards it",
              "the D21 integrity override", "D25 creates no kill-switch exception", "Until Revision 16: PENDING USER APPROVAL",
              "**Revision 18:** the D25-DC1 evidence precedence order and conflict rule are approved by you (2026-12-08; design 31); register record only, not yet in a D23/I14 approval record.",
              "**Revision 19:** the conflict split (mapping conflict → TRANSITION_UNRESOLVED; any other conflict → MISSING_DATA; both counted in n_gap; both raise an incident) is approved by you (2026-12-08; design 32); register record only, not yet in a D23/I14 approval record."):
        show(n in d25, f"D25 row states: {n[:80]}")
    rec = recorded(reg)
    # D25 core
    m17 = msg("RUN-20261208-03"); appr = "D25 — APPROVE CORE D25 with the stated exclusions and clarifications."
    r = [l for l in rec if l.startswith("| 2026-12-08 | D25 |")]
    norm = lambda t: re.sub(r"[\s•*;]+", " ", t).strip()
    scope = m17.split("Record D25 as APPROVED, with the exact scope:")[1].split("2. Apply the six")[0]
    show(len(r) == 1 and f'"{appr}"' in r[0] and norm(scope) in norm(r[0]), "D25 core: one recorded row, approval sentence + scope 1-10 verbatim (vs your message)")
    # precedence
    m18 = msg("RUN-20261208-04"); v18 = " ".join(l.strip() for l in m18.split("Your task:")[0].splitlines()[1:] if l.strip())
    r = [l for l in rec if l.startswith("| 2026-12-08 | D25-DC1 precedence |")]
    show(len(r) == 1 and f'"{v18}"' in r[0] and "not yet in a D23/I14 approval record" in r[0], "precedence: one row, verbatim (vs your message), marked not yet in D23/I14")
    d181 = sec(des, "### 18.1", "### 18.2")
    steps = [re.match(r"^([1-5])\. \*\*(\w+):\*\*", l) for l in d181.splitlines()]
    steps = [(m.group(1), m.group(2)) for m in steps if m]
    show([s[1] for s in steps] == ORDER and [s[0] for s in steps] == list("12345"), "design 18.1 lists the five steps in the approved order, first match wins", str(steps))
    show("The first step that matches decides the class" in d181, "18.1: first matching step decides the class")
    show(d181.count("[Revision 18: this five-step order and the conflict rule below are approved by you (2026-12-08); recorded in the register only, not yet in a D23/I14 approval record.") == 1, "18.1 marks the order approved (register only, not D23/I14)")
    # split
    m19 = msg("RUN-20261208-05"); v19 = " ".join(l.strip() for l in m19.split("Authorisation:")[0].splitlines()[1:] if l.strip())
    r = [l for l in rec if l.startswith("| 2026-12-08 | D25-DC1 conflict split |")]
    show(len(r) == 1 and f'"{v19}"' in r[0] and "not yet in a D23/I14 approval record" in r[0], "conflict split: one row, verbatim (vs your message), marked not yet in D23/I14")
    rule = "the member takes the class that counts in n_gap: TRANSITION_UNRESOLVED for a mapping conflict, MISSING_DATA otherwise. An incident is raised."
    show(rule in d181, "18.1 rule text: mapping conflict → TRANSITION_UNRESOLVED, other → MISSING_DATA, n_gap, incident")
    show("| Mapping conflict (for example two candidate rows for one member, or one row mapped to two members) | TRANSITION_UNRESOLVED | Counted | Yes |" in des
         and "| Any other conflict | MISSING_DATA | Counted | Yes |" in des, "section 32 table matches the split")
    bad = [i for i, l in enumerate(active(des + "\n" + reg + "\n" + i15).splitlines(), 1)
           if re.search(r"(?i)mapping conflict\s*→\s*(?!TRANSITION_UNRESOLVED)\w+|other conflict\s*→\s*(?!MISSING_DATA)\w+", l)]
    show(not bad, "no contradictory statement of the split anywhere")
    C = r"(?:TRANSITION_RESOLVED|PRE_LISTING|SUSPENDED|TRANSITION_UNRESOLVED|MISSING_DATA)"
    seqs = [c for t in (des, reg, i15) for c in re.findall(rf"{C}(?:\s*→\s*{C}){{2,}}", active(t))]
    show(seqs and all([x.strip() for x in c.split("→")] == [o for o in ORDER if o in [x.strip() for x in c.split("→")]] for c in seqs), f"all {len(seqs)} arrow-listed orders follow the approved order")
    # register vs chain distinction
    print("  -- register record vs immutable D23/I14 chain")
    show(cell(st.get("D23", "")).startswith("PENDING") or "PENDING USER APPROVAL" in cell(st.get("D23", "")), "D23 status still pending", cell(st.get("D23", ""))[:60])
    show("No approval record, signature or identifier exists yet. None is created by this draft." in i14, "I14: no approval record, signature or identifier exists yet")
    show(i14.count("[PENDING D23") >= 4, "I14 D23-dependent elements still PENDING")
    show("No approval-record identifier or signature was created; D23 is still pending." in reg, "register Revision 17 block: no record/identifier/signature created")
    claims = [l[:100] for l in active(des + reg + i14 + i15).splitlines()
              if re.search(r"(?i)(entered|recorded|written|transcribed) (in|into) (the|an?) (immutable|I14|D23|APPROVALS)", l) and not re.search(r"(?i)\bnot\b|no |never|later|after D23|pending", l)]
    show(not claims, "no line claims an approval is already in the immutable chain", "; ".join(claims))
    # no status upgraded: every row changed since Revision 15
    print("  -- status changes since Revision 15 (no upgrade beyond your approvals)")
    s15 = rows(load(15, REGN))
    changed = sorted(k for k in set(s15) | set(st) if s15.get(k) != st.get(k))
    print("  [info] rows changed since Revision 15:", ", ".join(changed))
    allowed = {"D4", "D5", "D26", "D7", "D8", "D21", "D24", "D27", "D25", "CA-X", "D21-RC"}  # Rev16 approvals + new rows, Rev17-19 D25
    show(set(changed) <= allowed, "only rows you approved (Rev16 list, D25) or the two new pending rows changed", ", ".join(sorted(set(changed) - allowed)))
    for k, pref in (("D1", None), ("D6", "DESIGN APPROVED"), ("D9", None), ("D10", None), ("D11", None), ("D13", None), ("D17", None), ("D29", None), ("D3", None),
                    ("D18", None), ("D22", None), ("D23", None), ("D14", None), ("D16", None), ("D19", None), ("D20", None), ("D28", None), ("D2", None), ("D12", None)):
        show(s15.get(k) == st.get(k), f"{k} row byte-identical to Revision 15 (status not upgraded)")
    for k, pref in (("CA-X", "**PENDING USER APPROVAL"), ("D21-RC", "**PENDING USER APPROVAL")):
        show(cell(st.get(k, "")).startswith(pref), f"{k} still {pref.strip('*')}")

if SEC == "4":
    print("SECTION 4: critical restrictions")
    pre15d, pre15r = load(15, DES), load(15, REGN)
    blk = lambda t: t[t.index("**Authoritative D11, D18 and G4 classification (Revision 15).**"):t.index("\n", t.index("**Outside D11, D18 and G4 (unchanged):**"))]
    show(blk(des) == blk(reg) == blk(pre15d) == blk(pre15r), "D18 block identical in design and register, and unchanged since Revision 15", hashlib.sha256(blk(des).encode()).hexdigest()[:16])
    b = blk(des)
    show("Every item is proposed, NOT APPROVED and INACTIVE." in b and len(re.findall(r"^\| \d+ \|", b, re.M)) == 13, "13 D18 items, all 'proposed, NOT APPROVED and INACTIVE'")
    show("| 11 | Price coverage (C4, D25) | X = 3 missing members → VOID |" in b and "| 12 | Price coverage (C4, D25) | Y = 5 explained gaps → review |" in b, "X = 3 (item 11) and Y = 5 (item 12) inside that block")
    show(rows(reg)["D18"] == rows(pre15r)["D18"] and "NOT APPROVED; INACTIVE" in rows(reg)["D18"], "register D18 row unchanged since Revision 15 (NOT APPROVED; INACTIVE)")
    neg = re.compile(r"(?i)NOT APPROVED|UNAPPROVED|not approved|unapproved|PENDING|proposed|never approves|no value|not D18|isn't approved|not an approval|no D18 value|remain unapproved|stay unapproved|does not approve")
    params = ["p = 1%", "d = 10%", "κ = 25%", "λ = 4%", "θ = 15%", "θ_recover", "06:30 IST", "1 s clock", "50% bhavcopy", "X = 3", "Y = 5", "30-day dividend", "5-session classification"]
    bad = [f"{n}:{i}" for n, t in (("design", des), ("register", reg)) for i, l in enumerate(t.splitlines(), 1)
           for p in params if p in active(l) and re.search(r"\bAPPROVED\b|\bactivated\b|\bACTIVE\b", active(l)) and not neg.search(active(l)) and "INACTIVE" not in active(l)]
    show(not bad, "no active line states any D18 value approved or active", ", ".join(bad))
    be = re.compile(r"(?i)BE-series|BE series|\bD25-BE\b|BE \(trade-for-trade")
    benegs = re.compile(r"(?i)not approved|unapproved|PROPOSED|proposed|excluded|pending|TB5|still open|Waiting on evidence|open item|investigation")
    hits = [(n, i, active(l)) for n, t in (("design", des), ("register", reg), ("I15", i15)) for i, l in enumerate(t.splitlines(), 1) if be.search(active(l))]
    badbe = [f"{n}:{i}" for n, i, l in hits if re.search(r"\bapproved\b|\bAPPROVED\b", l) and not benegs.search(l)]
    show(not badbe, f"BE-series exits never presented as approved ({len(hits)} BE lines checked)", ", ".join(badbe))
    show(cell(rows(reg).get("D25", "")).count("BE-series exits (D25-BE: PROPOSED") == 1 and "| D25-BE | Exits in the BE series (B8). **[Revision 17: still PROPOSED and unapproved." in reg, "register: D25-BE still PROPOSED/unapproved")
    s304 = sec(des, "### 30.4", "### 30.5")
    show("**Open point found (not decided).** It is not settled whether a **BE-series close** counts as a valid close" in s304 and "this revision chooses no rule" in s304, "30.4 BE-close question stated open, no rule chosen")
    show("The BE-close question (30.4): open." in sec(des, "## 31.", "## 32.") and "The BE-close question (30.4): open." in sec(des, "## 32.", "**Confirmation.**"), "sections 31 and 32 keep it open")
    show("the BE-close point (30.4)" in sec(des, "### 30.5", "## 31."), "30.5 lists it as pending your decision")
    # D21
    p16 = load(16, DES)
    for a, b2 in (("### 17.7", "### 17.8"), ("### 29.3", "### 29.4")):
        show(sec(des, a, b2) == sec(p16, a, b2), f"design {a} (D21) byte-identical since Revision 16")
    r16 = rows(load(16, REGN))
    for k in ("D21", "D21-RC", "CA-X"):
        show(rows(reg)[k] == r16[k], f"register {k} row byte-identical since Revision 16")
    d177 = sec(des, "### 17.7", "### 17.8")
    show("Integrity triggers always override" in sec(des, "### 29.3", "### 29.4") and "chain, clock, data-validity or accounting integrity" in des, "integrity override and single wording present")
    show("D25 creates no kill-switch exception" in sec(des, "### 18.1", "### 18.2"), "D25 adds no kill-switch exception")
    # D24
    strip = lambda t: re.sub(r" ?\*\*\[Revision 1[789][^\]]*\]\*\*", "", t)
    d173, p173 = sec(des, "### 17.3", "### 17.4"), sec(p16, "### 17.3", "### 17.4")
    norm173 = strip(d173).replace("(18.1, ~~D25 pending~~)", "(18.1, D25 pending)").replace("~~D25 is **PENDING**~~.", "D25 is **PENDING**.")
    show(norm173 == p173, "design 17.3 (D24) identical to Revision 16 apart from Revision 17 annotations")
    for n in ("Timely announcement", "Late announcement before the effective date", "Discovery after the effective date", "Failed exit", "Genesis seeding", "Missing constituent file"):
        show(n in d173, f"17.3 still contains: {n}")
    d292 = sec(des, "### 29.2", "### 29.3")
    show(re.sub(r"\(~~D25 pending~~ \*\*\[Revision 17[^\]]*\]\*\*\)", "(D25 pending)", d292) == sec(p16, "### 29.2", "### 29.3"), "design 29.2 (leaver rules, K = 5 exemption, no-bypass list) identical to Revision 16 apart from one annotation")
    show(re.sub(r" \*\*\[Revision 17[^\]]*\]\*\*", "", rows(reg)["D24"]).replace("(~~pending~~ core approved 2026-12-08, Revision 17)", "(pending)") == r16["D24"], "register D24 row identical to Revision 16 apart from Revision 17 annotations")
    # D5/D26
    show(sec(des, "### 3.3", "### 3.4") == sec(p16, "### 3.3", "### 3.4"), "design 3.3 (order lifecycle, K = 5 and exemptions) byte-identical since Revision 16")
    for k in ("D5", "D26"):
        show(rows(reg)[k] == r16[k], f"register {k} row byte-identical since Revision 16")
    show("K = 5" in rows(reg)["D5"] and "index-leaver exits" in rows(reg)["D5"], "D5 row keeps K = 5 and the leaver exemption")
    # D29
    for a, b2 in (("### 26.2", "### 26.3"), ("### 26.3", "### 26.4")):
        show(sec(des, a, b2) == sec(pre15d, a, b2), f"design {a} (D29) byte-identical since Revision 15")
    show(rows(reg)["D29"] == rows(pre15r)["D29"], "register D29 row byte-identical since Revision 15")
    show("**Never** a fill at the close, last traded price, VWAP, an earlier price or an estimate." in des, "no-substitute-price rule present")
    # authority
    adds = [l[1:] for o, n in ((pre15d, des), (pre15r, reg)) for l in difflib.unified_diff(o.splitlines(), n.splitlines(), lineterm="", n=0) if l.startswith("+") and not l.startswith("+++")]
    grant = [l[:110] for l in adds if re.search(r"(?i)\bG1\b|implement|paper trading|PRODUCTION|broker|real money|live trad", l)
             and re.search(r"(?i)\bauthori[sz]|\bapprov|\bpermit|\bstart", l) and not re.search(r"(?i)\bnot\b|\bno\b|\bnever\b|nothing|isn't|before|until|requires|needs|only", l)]
    print(f"  [info] {len(adds)} lines added since Revision 15 scanned for granted authority")
    for g in grant: print("   CHECK:", g)
    show(not grant, "no added line grants G1, implementation, PRODUCTION, broker, real-money or paper-trading authority")
    show(not (ROOT / "src/aura/forward").exists(), "no forward-engine package exists")
    gg = subprocess.run(["git", "grep", "-n", "-I", "PRODUCTION", "--", "src", "experiments", "pyproject.toml", ".github"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    show(not gg, "no PRODUCTION token in src/, experiments/, pyproject.toml, .github/")
    files = subprocess.run(["git", "ls-files", "--others", "--cached", "--exclude-standard"], cwd=ROOT, capture_output=True, text=True).stdout.split()
    prof = [f for f in files if re.search(r"(?i)production|\.profile|risk_profile", f) and not f.startswith("docs/")]
    show(not prof, "no PRODUCTION/risk profile file", " ".join(prof))
    show("AURA_SEALED_DATABASE_URL" not in os.environ, "sealed database URL unset in this audit")
print(f"\nSECTION {SEC} gaps: {fails}")
sys.exit(1 if fails else 0)
