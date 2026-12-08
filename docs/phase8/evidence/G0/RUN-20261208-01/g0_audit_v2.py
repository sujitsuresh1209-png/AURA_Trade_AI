#!/usr/bin/env python3
"""Phase 8 G0 read-only audits (G0-01..G0-05, G0-12). Reads the two Phase 8A documents and the
repository; writes nothing except to stdout. Exit 0 = criterion met (PASS), 1 = not met (FAIL).

Usage: g0_audit.py <AUDIT_ID> <REPO_ROOT>
"""
import hashlib
import re
import subprocess
import sys
from pathlib import Path

AID, ROOT = sys.argv[1], Path(sys.argv[2])
DES = ROOT / "docs" / "PHASE8A_PREIMPLEMENTATION_DESIGN.md"
REG = ROOT / "docs" / "PHASE8A_DECISION_REGISTER.md"
des, reg = DES.read_text(), REG.read_text()
dl, rl = des.splitlines(), reg.splitlines()


def status_rows():
    """Register 'Status of every decision' table: ID -> (status cell, full row)."""
    out, on = {}, False
    for ln in rl:
        if ln.startswith("## Status of every decision"):
            on = True
            continue
        if on and ln.startswith("### "):
            break
        if on and ln.startswith("| ") and not ln.startswith("| ID") and not ln.startswith("|---"):
            cells = [c.strip() for c in ln.strip("|").split("|")]
            out[cells[0]] = (cells[2] if len(cells) > 2 else "", ln)
    return out


def recorded():
    """Register 'Recorded user decisions' table: list of (id cell, decision cell)."""
    out, on = [], False
    for ln in rl:
        if ln.startswith("## Recorded user decisions"):
            on = True
            continue
        if on and ln.startswith("## "):
            break
        if on and ln.startswith("| 20"):
            c = [x.strip() for x in ln.strip("|").split("|")]
            out.append((c[1], c[2]))
    return out


def show(ok, label, detail=""):
    print(f"  [{'OK ' if ok else 'GAP'}] {label}" + (f" -- {detail}" if detail else ""))
    return ok


def g0_01():
    print("G0-01: user approvals in the conversation vs the decision register (status table + recorded decisions)")
    print("Expected statuses come from the user's messages of 2026-12-07/08; the audit never upgrades a status.\n")
    st, rec = status_rows(), recorded()
    rec_ids = {}
    for i, d in rec:
        for part in re.split(r",\s*", i):
            rec_ids.setdefault(part, []).append(d)
    # (id, expected-by-conversation, predicate on status cell, extra checks)
    exp = [
        ("D3", "APPROVED", lambda s: s.startswith("**APPROVED**")),
        ("D4", "APPROVED; D28 dependency kept; manual dividend-filing procedure", lambda s: "APPROVED" in s and "PENDING" not in s),
        ("D5", "APPROVED incl. K = 5 (with D26)", lambda s: "APPROVED" in s and "PENDING" not in s),
        ("D26", "APPROVED (with D5)", lambda s: "APPROVED" in s and "PENDING" not in s),
        ("D6", "DESIGN APPROVED; permanent tests pending; p = 1% unapproved (D18)",
         lambda s: "DESIGN APPROVED" in s and "p = 1% UNAPPROVED" in s and "pending" in s),
        ("D7", "APPROVED", lambda s: "APPROVED" in s and "PENDING" not in s),
        ("D8", "APPROVED (C1-C5, mandatory, L1/L2/L3); no D18 threshold activated",
         lambda s: "APPROVED" in s and "PENDING" not in s and "activates no threshold" in s.lower()),
        ("D21", "APPROVED option (b) + integrity override; 4 documentation clarifications outstanding",
         lambda s: "APPROVED" in s and "PENDING" not in s),
        ("D24", "APPROVED (T+1; missing file -> VOID; 6 clarifications; genesis seeding; leaver rules 1-4)",
         lambda s: "APPROVED" in s and "PENDING" not in s),
        ("D27", "APPROVED", lambda s: "APPROVED" in s and "PENDING" not in s),
        ("D29", "D29-T ACCEPTED; D29-R CONDITIONALLY APPROVED (paper-trading simulation only)",
         lambda s: "D29-T: ACCEPTED" in s and "D29-R: CONDITIONALLY APPROVED" in s and "NOT approved for live trading" in s),
        ("D1", "APPROVED provisionally (preserve)", lambda s: s == "**APPROVED provisionally**"),
        ("D9", "source APPROVED provisionally; methodology PROPOSED (preserve)",
         lambda s: "Source APPROVED provisionally" in s and "methodology PROPOSED" in s),
        ("D10", "APPROVED behaviour; refinement + F2 pending (preserve)",
         lambda s: "APPROVED** (behaviour)" in s and "PENDING USER APPROVAL" in s),
        ("D11", "APPROVED 500/525; R1-R4 pending (preserve)", lambda s: s.startswith("**APPROVED**")),
        ("D13", "APPROVED; execution BLOCKED (preserve)", lambda s: s == "**APPROVED**"),
        ("D17", "APPROVED; execution BLOCKED (preserve)", lambda s: s == "**APPROVED**"),
    ]
    gaps = 0
    for did, want, pred in exp:
        s, row = st.get(did, ("<no status row>", ""))
        ok = pred(s)
        gaps += not ok
        short = re.sub(r"\s+", " ", s)[:150]
        print(f"{did}: expected = {want}")
        show(ok, "status row", f"register says: {short}")
        r = rec_ids.get(did, [])
        has_rec = any("APPROVED" in x or "ACCEPTED" in x for x in r)
        if did in ("D3", "D6", "D29"):
            gaps += not show(has_rec or did == "D29" and "D29-T" in rec_ids, "verbatim approval in 'Recorded user decisions'")
        elif did in ("D1", "D9", "D10", "D11", "D13", "D17"):
            print("  [n/a] preserved status; not re-recorded by this audit")
        else:
            gaps += not show(has_rec, "verbatim approval in 'Recorded user decisions'", "absent" if not has_rec else "")
        if did == "D4":
            row4 = row
            gaps += not show("D28" in row4 or "D28 and D4" in reg, "D28 dependency documented",
                             "register dependency note 'D28 and D4 ... approved together'" if "D28 and D4" in reg else "")
            gaps += not show("Manual filing procedure" in row4, "manual dividend-filing procedure named as dependency")
        if did == "D5":
            gaps += not show("K = 5" in row, "K = 5 stated in the D5 row")
        if did == "D24":
            leaver = {
                "rule 1 timely: sell at open of last member session": r"leaves_index` rule exits leavers at the open of their last member session",
                "rule 2 late before effective date: first feasible open after discovery": r"(?i)late announcement.{0,80}first feasible open",
                "rule 3 after effective date: MEMBERSHIP_LATE + first feasible open": r"(?i)(after the effective date|post-effective).{0,160}first feasible open",
                "rule 4 failed exit retried until feasible": r"(?i)(leaver|leaves_index|membership exit).{0,160}retr(y|ied)",
            }
            for lab, pat in leaver.items():
                hit = re.search(pat, des) or re.search(pat, reg)
                gaps += not show(bool(hit), f"D24 leaver {lab}", "present (design 7.1, engine behaviour only)" if hit and lab.startswith("rule 1") else ("" if hit else "absent from both documents"))
            six = {
                "9(a) T+1 confirmed and design 7.1 corrected": "on T with a price on T" not in des,
                "9(b) anchored fetch time as proof of announcement": bool(re.search(r"(?i)announcement.{0,120}anchored fetch", des)),
                "9(c) missing constituent file -> VOID": bool(re.search(r"(?i)(missing|unavailable|delayed) constituent file.{0,80}VOID", des)),
                "9(d)/(e) ISIN-change and merger cross-references in 17.3": bool(re.search(r"(?i)ISIN change.{0,200}TRANSITION_(UN)?RESOLVED", des[des.find("### 17.3"):des.find("### 17.4")])),
                "9(f) 17.3 points to 18.1 PRE_LISTING (not 17.4)": "handled as `NO_PRICE` (17.4)" not in des,
                "9(h) genesis seeding rule": bool(re.search(r"(?i)(seed|genesis).{0,120}forward_membership|forward_membership.{0,120}(seed|genesis)", des)),
            }
            for lab, ok in six.items():
                gaps += not show(ok, f"D24 clarification {lab}")
        if did == "D21":
            sec = des[des.find("### 17.7"):des.find("### 17.8")]
            four = {
                "1 closed list of trigger reason codes (non-integrity list; others fail closed)": bool(re.search(r"(?i)non-integrity reason codes?:", des + reg)),
                "2 trigger lists reconciled (register D8 vs design 6.6)": False,  # needs a written reconciliation; none found below
                "3 one integrity-category wording": ("chain, integrity, clock or data failure" not in reg) or ("chain, clock, data validity or accounting integrity" not in des),
                "4 committed CA exit cancelled on an integrity kill switch": bool(re.search(r"(?i)(already[- ]committed|committed) CA exit.{0,80}cancel", des + reg)),
            }
            recon = re.search(r"(?i)trigger.{0,40}reconcil", des + reg)
            four["2 trigger lists reconciled (register D8 vs design 6.6)"] = bool(recon)
            for lab, ok in four.items():
                gaps += not show(ok, f"D21 clarification {lab}")
            print(f"  [info] 17.7 present: {'yes' if sec else 'no'}")
        if did == "D8":
            gaps += not show(bool(re.search(r"(?i)L2.{0,80}SCENARIO.{0,80}(sub-layer|part of L2)|SCENARIO.{0,80}(sub-layer|part of L2)", des + reg)),
                             "L1/L2(SCENARIO)/L3 mapping recorded")
            gaps += not show("D9 (C1), D10, D21, D24, D25" in reg, "D8 dependencies D21, D24, D25, D9 listed")
        print()
    print("Requirements created by the D24 leaver-exit rules (approved by the user; NOT yet recorded):")
    print("  documentation: register D24 status + recorded decision (verbatim); design 17.3 'Leaver exits' rules 1-4;")
    print("    design 7.1 universe row; D5 exemption list must name leaver exits beside CA exits (rule 4 'retry until")
    print("    feasible' otherwise conflicts with K = 5 expiry); D25/D29/D6 failure causes cross-referenced for rule 4.")
    print("  tests (L1, after G1): G2-MEM-09 timely, G2-MEM-10 late-before-effective, G2-MEM-11 post-effective")
    print("    MEMBERSHIP_LATE, G2-MEM-12 failed-exit retry (no price / band / liquidity) not expired by K = 5.")
    print(f"\nG0-01 gaps: {gaps}")
    return gaps == 0


def g0_02():
    print("G0-02: the D11/D18/G4 block in design 28.2 vs register Part 4 (byte comparison)")
    start = "**Authoritative D11, D18 and G4 classification (Revision 15).**"
    end = "**Outside D11, D18 and G4 (unchanged):**"

    def block(t):
        a = t.index(start)
        b = t.index(end, a)
        b = t.index("\n", b)
        return t[a:b]

    bd, br = block(des), block(reg)
    hd, hr = hashlib.sha256(bd.encode()).hexdigest(), hashlib.sha256(br.encode()).hexdigest()
    print(f"design   block: {len(bd)} chars, {bd.count(chr(10)) + 1} lines, sha256 {hd}")
    print(f"register block: {len(br)} chars, {br.count(chr(10)) + 1} lines, sha256 {hr}")
    print(f"occurrences of the block start: design {des.count(start)}, register {reg.count(start)}")
    rows = [ln for ln in bd.splitlines() if re.match(r"\| \d+ \|", ln)]
    print(f"D18 rows in block: {len(rows)} (expected 13)")
    same = bd == br
    print("RESULT:", "IDENTICAL" if same else "DIFFERENT")
    return same and len(rows) == 13 and des.count(start) == 1 and reg.count(start) == 1


def g0_03():
    print("G0-03: superseded rules still presented as active (search + context classification)")
    pats = {
        "PREV_CL_PR as band basis": r"PREV_CL_PR",
        "'Band evidence (section 4)'": r"Band evidence \(section 4\)",
        "same-session band-hit file (bh) used for fills": r"\bbh\b",
        "eq_band_changes_<T> (pre-D29-T dating)": r"eq_band_changes_<T>",
        "'exit two sessions before the ex-date'": r"two sessions before the ex-date",
        "universe 'on T' (pre-D24 T+1)": r"on T with a price on T",
        "T1-T12 G1/G2 scope": r"T1[–-]T12",
    }
    marks = re.compile(r"(?i)supersed|~~|historical|audit only|audit-only|replaces|not used|never|cross-check|was |earlier|old |revision \d+:|no longer|instead|look-ahead|removed|replaced|reject")
    unmarked = []
    for name, ptn in pats.items():
        for doc, lines in (("design", dl), ("register", rl)):
            for i, ln in enumerate(lines, 1):
                if re.search(ptn, ln):
                    ctx = " ".join(lines[max(0, i - 3):i])
                    # nearest section heading
                    h = next((lines[j] for j in range(i - 1, -1, -1) if lines[j].startswith("#")), "")
                    sec_mark = bool(re.search(r"(?i)supersed", h))
                    ok = bool(marks.search(ln)) or sec_mark
                    tag = "marked/historical" if ok else "UNMARKED"
                    if not ok:
                        unmarked.append((name, doc, i))
                    print(f"  [{tag:17}] {name} | {doc}:{i} | {h[:60]} | {ln.strip()[:150]}")
    print(f"\nUnmarked hits needing manual classification: {len(unmarked)}")
    for u in unmarked:
        print("   ", u)
    return not unmarked


def g0_04():
    print("G0-04: all 13 D18 parameters unapproved and inactive; no PRODUCTION profile")
    ok = True
    for doc, t in (("design", des), ("register", reg)):
        has = "Every item is proposed, NOT APPROVED and INACTIVE." in t
        ok &= show(has, f"{doc}: block states 'Every item is proposed, NOT APPROVED and INACTIVE.'")
    st = status_rows().get("D18", ("", ""))[0]
    ok &= show("NOT APPROVED; INACTIVE" in st and "No PRODUCTION profile exists" in st, "register D18 status row", re.sub(r"\s+", " ", st)[:120])
    params = ["p = 1%", "d = 10%", "κ = 25%", "5-session classification-snapshot staleness", "λ = 4%", "θ = 15%",
              "θ_recover = θ − 5 pp", "06:30 IST", "1 s clock offset", "50% bhavcopy row-count", "X = 3", "Y = 5", "30-day dividend alert"]
    for p in params:
        # any line asserting approval of the value without a negation
        bad = [f"{n}:{i}" for n, ls in (("design", dl), ("register", rl)) for i, ln in enumerate(ls, 1)
               if p in ln and re.search(r"\bAPPROVED\b", ln) and not re.search(r"(?i)NOT APPROVED|UNAPPROVED|not approved|unapproved|PENDING|proposed|never approves|no value|not D18|isn't approved|not an approval", ln)]
        ok &= show(not bad, f"D18 '{p}' never stated as approved", ", ".join(bad) if bad else "")
    # repository: no profile files, no forward package, no PRODUCTION config
    files = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True).stdout.split()
    # v2 (RCA for G0-04 run 1): the filename regex also matched reference/costs/broker_profiles.csv, the
    # Phase 2.1 brokerage-cost table. A file now counts only if its name or content marks a risk/run profile.
    prof = [f for f in files if re.search(r"(?i)profile|production", f)]
    for f in prof:
        txt = (ROOT / f).read_text(errors="replace")
        is_risk = bool(re.search(r"PRODUCTION|REHEARSAL|kappa|κ|theta|θ|lambda|λ|kill.?switch|D18", txt)) or "production" in f.lower()
        print(f"  [info] tracked file matching name pattern: {f} -> {'RISK/RUN PROFILE' if is_risk else 'not a risk/run profile (no PRODUCTION/REHEARSAL/D18 tokens)'}")
        ok &= show(not is_risk, f"{f} is not a PRODUCTION/risk profile")
    unt = subprocess.run(["git", "ls-files", "--others", "--exclude-standard"], cwd=ROOT, capture_output=True, text=True).stdout.split()
    prof_u = [f for f in unt if re.search(r"(?i)profile|production", f)]
    ok &= show(not prof_u, "no untracked profile/production files", ", ".join(prof_u))
    ok &= show(not (ROOT / "src" / "aura" / "forward").exists(), "src/aura/forward does not exist (no implementation)")
    g = subprocess.run(["git", "grep", "-n", "-I", "-E", "PRODUCTION", "--", "src", "experiments", "pyproject.toml", ".github"],
                       cwd=ROOT, capture_output=True, text=True).stdout.strip()
    ok &= show(not g, "no 'PRODUCTION' token in src/, experiments/, pyproject.toml, .github/", g[:300])
    return ok


def g0_05():
    print("G0-05: documentation-correction checklist DC1-DC12 (completed in the documents?)")
    st = status_rows()
    s = lambda k: st.get(k, ("", ""))[0]
    reg_d22 = reg[reg.find("## D22:"):reg.find("## D8:")]
    pyproj = (ROOT / "pyproject.toml").read_text()
    ci = (ROOT / ".github" / "workflows" / "tests.yml").read_text()
    dc = [
        ("DC1", "record the user's approvals (D4, D5+K=5, D26, D7, D8, D21, D24 incl. leaver rules, D27)",
         all("PENDING" not in s(k) for k in ("D4", "D5", "D26", "D7", "D8", "D21", "D24", "D27"))),
        ("DC2", "D21: reason-code list, trigger-list reconciliation, one category wording, committed-CA-exit cancellation",
         bool(re.search(r"(?i)non-integrity reason codes?:", des + reg))),
        ("DC3", "D24: T+1 in 7.1, anchored announcement proof, missing file -> VOID, ISIN rule, merger x-ref, 17.4->18.1, leaver rules, seeding",
         "on T with a price on T" not in des and "handled as `NO_PRICE` (17.4)" not in des),
        ("DC4", "register D22 section superseded/consolidated", bool(re.search(r"(?i)supersed", reg_d22))),
        ("DC5", "design 18.1 item 3 band reference (PREV_CL_PR) replaced by D29-T/D29-R",
         "Band evidence (section 4) using the row's official `PREV_CL_PR`" not in des),
        ("DC6", "one controlling L1 / L2 (incl. SCENARIO) / L3 mapping",
         bool(re.search(r"(?i)SCENARIO.{0,80}(sub-layer|part of L2)", des + reg))),
        ("DC7", "G1/G2 = T1-T11 + T13 documents; T12 in G3/G4; T0 operational",
         bool(re.search(r"(?i)T12 belongs to G3", des + reg))),
        ("DC8", "T0/I4 acceptance records TB2 (user-reported PASS) instead of 'still pending'",
         "full load and prediction verification is still pending" not in des),
        ("DC9", "T13 vs G2 CI versions consistent (3.12 and 3.13)", "CI green on 3.12," not in des),
        ("DC10", "CA-X status row in the register", "CA-X" in st),
        ("DC11", "I14 and I15 procedures drafted", bool(re.search(r"(?m)^#+ .*I15", des + reg))),
        ("DC12", "lint pin, baseline record and CI matrix 3.12 + 3.13",
         "ruff" in pyproj and "3.13" in ci),
    ]
    done = 0
    for k, what, ok in dc:
        done += ok
        print(f"  [{'DONE' if ok else 'OPEN'}] {k}: {what}")
    print(f"\nDC items done: {done}/12. (Edits were not authorised; OPEN is the expected current state.)")
    return done == 12


def g0_12():
    print("G0-12: inspection-baseline hashes of the Phase 8A documents (NOT a freeze; nothing committed)")
    for p in (DES, REG):
        b = p.read_bytes()
        print(f"  {hashlib.sha256(b).hexdigest()}  {p.relative_to(ROOT)}  ({len(b)} bytes, {b.count(b'\n')} lines)")
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    tracked = subprocess.run(["git", "ls-files", "--error-unmatch", str(DES), str(REG)], cwd=ROOT, capture_output=True, text=True)
    print(f"  HEAD {head}; documents tracked by git: {'yes' if tracked.returncode == 0 else 'no (untracked working-tree files)'}")
    return True


sys.exit(0 if {"G0-01": g0_01, "G0-02": g0_02, "G0-03": g0_03, "G0-04": g0_04, "G0-05": g0_05, "G0-12": g0_12}[AID]() else 1)
