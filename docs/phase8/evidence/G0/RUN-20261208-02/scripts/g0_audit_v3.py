#!/usr/bin/env python3
"""Phase 8 G0 read-only audits, v3 (after Revision 16). Writes nothing but stdout.
Exit 0 = criterion met (PASS), 1 = not met (FAIL).

Usage: g0_audit_v3.py <AUDIT_ID> <REPO_ROOT> [<PRE_EDIT_REGISTER> <PRE_EDIT_DESIGN>]

v3 changes from v1/v2 (documented, not silent):
- 'Active text' excludes ~~struck-through~~ segments, which is how both documents keep superseded
  wording visible as history.
- Probes check the recorded meaning (status prefix, required elements), not v1's literal strings.
- G0-01 also verifies that every decision outside the approval set is byte-identical to the
  pre-edit register (identified by SHA-256), so no other status changed.
- G0-03 carries forward the manual classification of RUN-20261208-01 (G0-03-review.md) by
  line-content hash, so only new or changed unmarked hits are reported.
- New G0-13: the D5/D24 consistency checks requested on 2026-12-08.
"""
import hashlib
import re
import subprocess
import sys
from pathlib import Path

AID, ROOT = sys.argv[1], Path(sys.argv[2])
PRE_REG = Path(sys.argv[3]) if len(sys.argv) > 3 else None
PRE_DES = Path(sys.argv[4]) if len(sys.argv) > 4 else None
DES = ROOT / "docs" / "PHASE8A_PREIMPLEMENTATION_DESIGN.md"
REG = ROOT / "docs" / "PHASE8A_DECISION_REGISTER.md"
des, reg = DES.read_text(), REG.read_text()
STRIKE = re.compile(r"~~.*?~~", re.S)


def active(t):
    return STRIKE.sub("", t)


ades, areg = active(des), active(reg)


def sec(t, start, end):
    a = t.index(start)
    b = t.index(end, a + len(start))
    return t[a:b]


def status_rows(text):
    out, on = {}, False
    for ln in text.splitlines():
        if ln.startswith("## Status of every decision"):
            on = True
            continue
        if on and ln.startswith("### "):
            break
        if on and ln.startswith("| ") and not ln.startswith("| ID") and not ln.startswith("|---"):
            cells = [c.strip() for c in ln.strip("|").split("|")]
            out[cells[0]] = ln
    # multi-line rows (D24) continue until the next "| " row; capture full block text
    blk, cur = {}, None
    on = False
    for ln in text.splitlines():
        if ln.startswith("## Status of every decision"):
            on = True
            continue
        if on and ln.startswith("### "):
            break
        if not on:
            continue
        if ln.startswith("| ") and not ln.startswith("| ID") and not ln.startswith("|---"):
            cur = ln.strip("|").split("|")[0].strip()
            blk[cur] = ln
        elif cur:
            blk[cur] += "\n" + ln
    return blk


def status_cell(row):
    return [c.strip() for c in row.strip("|").split("|")][2] if row else ""


def recorded(text):
    rows, on = [], False
    for ln in text.splitlines():
        if ln.startswith("## Recorded user decisions"):
            on = True
            continue
        if on and ln.startswith("## "):
            break
        if on and ln.startswith("| 20"):
            c = [x.strip() for x in ln.strip("|").split("|")]
            rows.append((c[0], c[1], c[2], c[3] if len(c) > 3 else ""))
    return rows


def show(ok, label, detail=""):
    print(f"  [{'OK ' if ok else 'GAP'}] {label}" + (f" -- {detail}" if detail else ""))
    return ok


def g0_01():
    print("G0-01 (v3): approvals recorded with scope; all other statuses unchanged vs pre-edit register")
    st = status_rows(reg)
    rec = recorded(reg)
    g = 0
    req = {
        "D4": ["**APPROVED**", "D28", "manual dividend-filing"],
        "D5": ["**APPROVED**", "K = 5", "index-leaver exits", "No other safety, integrity, membership, price-evidence or execution constraint is bypassed"],
        "D26": ["**APPROVED**"],
        "D7": ["**APPROVED**"],
        "D8": ["**APPROVED**", "C1–C5", "L1/L2/L3", "activates no threshold", "does not approve or activate any D18 value"],
        "D21": ["**APPROVED: option (b) with the integrity override**", "non-VOID", "Does not approve CA-X"],
        "D24": ["**APPROVED**", "T+1", "missing constituent file → VOID", "six clarifications", "genesis seeding", "leaver-exit rules 1–4", "K = 5 exemption"],
        "D27": ["**APPROVED**"],
        "D21-RC": ["**PENDING USER APPROVAL.**", "No entries proposed or approved"],
        "CA-X": ["**PENDING USER APPROVAL.**", "Separate from D21"],
    }
    for did, needles in req.items():
        row = st.get(did, "")
        cell = status_cell(row)
        ok_prefix = cell.startswith(needles[0])
        g += not show(ok_prefix, f"{did}: status begins {needles[0]!r}", cell[:110].replace("\n", " "))
        for n in needles[1:]:
            g += not show(n in row, f"{did}: row states {n!r}")
        if did not in ("D21-RC", "CA-X"):
            g += not show("Until Revision 15: PENDING USER APPROVAL" in row, f"{did}: earlier status preserved in the row")
    ids = " | ".join(r[1] for r in rec)
    for need in ("D4, D5, D26, D7, D27, D8", "D21", "D24", "D24 leaver exits", "D5 / D24"):
        g += not show(any(r[1] == need for r in rec), f"verbatim record row {need!r}")
    g += not show(any("Timely announcement: if removal is known before the previous session's cut-off" in r[3] for r in rec),
                  "leaver rules recorded verbatim (rule 1 wording of 2026-12-08)")
    # unchanged rows
    if PRE_REG:
        pre = PRE_REG.read_text()
        print(f"  [info] pre-edit register sha256 {hashlib.sha256(pre.encode()).hexdigest()}")
        pst = status_rows(pre)
        for did in ("T0", "D1", "D2", "D3", "D6", "D9", "D10", "D11", "D12", "D13", "D14", "D15", "D16", "D17", "D18",
                    "D19", "D20", "D22", "D23", "D25", "D28", "D29"):
            g += not show(pst.get(did) == st.get(did), f"{did}: status row unchanged from pre-edit (status preserved)")
        prer = recorded(pre)
        g += not show(all(r in rec for r in prer), f"all {len(prer)} pre-existing recorded-decision rows preserved unchanged")
    print(f"\nG0-01 gaps: {g}")
    return g == 0


def g0_02():
    print("G0-02 (v3): D11/D18/G4 block identical in design 28.2 and register Part 4")
    start = "**Authoritative D11, D18 and G4 classification (Revision 15).**"
    end = "**Outside D11, D18 and G4 (unchanged):**"

    def block(t):
        a = t.index(start)
        b = t.index("\n", t.index(end, a))
        return t[a:b]
    bd, br = block(des), block(reg)
    print(f"design sha256 {hashlib.sha256(bd.encode()).hexdigest()} / register sha256 {hashlib.sha256(br.encode()).hexdigest()}")
    rows = len([ln for ln in bd.splitlines() if re.match(r"\| \d+ \|", ln)])
    print(f"D18 rows {rows}; RESULT: {'IDENTICAL' if bd == br else 'DIFFERENT'}")
    return bd == br and rows == 13 and des.count(start) == 1 and reg.count(start) == 1


REVIEWED_LINES = {  # from G0-03-review.md (RUN-20261208-01): classified not-active; keyed by pre-edit line number
    325, 510, 517, 525, 526, 528, 559, 1123, 2199, 2202, 2223, 2297, 2357, 2994, 3042, 3050, 3051, 3052, 3053, 3055}


def g0_03():
    print("G0-03 (v3): superseded rules still presented as active")
    reviewed = set()
    if PRE_DES:
        pl = PRE_DES.read_text().splitlines()
        reviewed = {hashlib.sha256(pl[n - 1].encode()).hexdigest() for n in REVIEWED_LINES}
        print(f"  [info] {len(reviewed)} line contents carried forward as reviewed (G0-03-review.md)")
    pats = {
        "PREV_CL_PR as band basis": r"PREV_CL_PR",
        "'Band evidence (section 4)'": r"Band evidence \(section 4\)",
        "bh used for fills": r"\bbh\b",
        "eq_band_changes_<T>": r"eq_band_changes_<T>",
        "'exit two sessions before the ex-date'": r"two sessions before the ex-date",
        "universe 'on T'": r"on T with a price on T",
        "T1-T12 G1/G2 scope": r"T1[–-]T12",
    }
    marks = re.compile(r"(?i)supersed|historical|audit only|audit-only|replaces|not used|never|cross-check|was |earlier|old |revision \d+:|no longer|instead|look-ahead|removed|replaced|reject|withdrawn")
    unmarked = []
    for name, ptn in pats.items():
        for doc, text in (("design", des), ("register", reg)):
            lines = text.splitlines()
            for i, ln in enumerate(lines, 1):
                if not re.search(ptn, active(ln)):
                    continue  # only struck-through occurrences on this line
                h = next((lines[j] for j in range(i - 1, -1, -1) if lines[j].startswith("#")), "")
                # banner within the same section
                sstart = next((j for j in range(i - 1, -1, -1) if lines[j].startswith("#")), 0)
                banner = any(re.search(r"(?i)\[supersed", lines[j]) for j in range(sstart, i))
                ok = bool(marks.search(ln)) or bool(re.search(r"(?i)supersed", h)) or banner \
                    or hashlib.sha256(ln.encode()).hexdigest() in reviewed
                if not ok:
                    unmarked.append((name, doc, i, ln.strip()[:140]))
    for u in unmarked:
        print("  UNMARKED:", u)
    print(f"Unmarked active hits: {len(unmarked)}")
    return not unmarked


def g0_04():
    print("G0-04 (v3, = v2 logic): 13 D18 parameters unapproved and inactive; no PRODUCTION profile")
    ok = True
    for doc, t in (("design", des), ("register", reg)):
        ok &= show("Every item is proposed, NOT APPROVED and INACTIVE." in t, f"{doc}: D18 block 'NOT APPROVED and INACTIVE'")
    st = status_cell(status_rows(reg).get("D18", ""))
    ok &= show("NOT APPROVED; INACTIVE" in st and "No PRODUCTION profile exists" in st, "register D18 status row")
    params = ["p = 1%", "d = 10%", "κ = 25%", "5-session classification-snapshot staleness", "λ = 4%", "θ = 15%",
              "θ_recover = θ − 5 pp", "06:30 IST", "1 s clock offset", "50% bhavcopy row-count", "X = 3", "Y = 5", "30-day dividend alert"]
    neg = re.compile(r"(?i)NOT APPROVED|UNAPPROVED|not approved|unapproved|PENDING|proposed|never approves|no value|not D18|isn't approved|not an approval|no D18 value")
    for p in params:
        bad = [f"{n}:{i}" for n, t in (("design", des), ("register", reg)) for i, ln in enumerate(t.splitlines(), 1)
               if p in ln and re.search(r"\bAPPROVED\b", ln) and not neg.search(ln)]
        ok &= show(not bad, f"'{p}' never stated as approved", ", ".join(bad))
    files = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True).stdout.split()
    unt = subprocess.run(["git", "ls-files", "--others", "--exclude-standard"], cwd=ROOT, capture_output=True, text=True).stdout.split()
    for f in [f for f in files + unt if re.search(r"(?i)profile|production", f)]:
        txt = (ROOT / f).read_text(errors="replace")
        risk = bool(re.search(r"PRODUCTION|REHEARSAL|kappa|κ|theta|θ|lambda|λ|kill.?switch|D18", txt)) or "production" in f.lower()
        ok &= show(not risk, f"{f} is not a PRODUCTION/risk profile")
    ok &= show(not (ROOT / "src" / "aura" / "forward").exists(), "src/aura/forward does not exist")
    gg = subprocess.run(["git", "grep", "-n", "-I", "-E", "PRODUCTION", "--", "src", "experiments", "pyproject.toml", ".github"],
                        cwd=ROOT, capture_output=True, text=True).stdout.strip()
    ok &= show(not gg, "no PRODUCTION token in src/, experiments/, pyproject.toml, .github/")
    return ok


def g0_05():
    print("G0-05 (v3): DC1-DC13 present in the documents (content checks)")
    st = status_rows(reg)
    d173 = sec(des, "### 17.3", "### 17.4")
    d177 = sec(des, "### 17.7", "### 17.8")
    rd22 = sec(reg, "## D22:", "## D8:")
    t13 = sec(des, "### T13.", "## 12.")
    e16 = next(ln for ln in des.splitlines() if ln.startswith("| E16 |"))
    clean_cfg = subprocess.run(["git", "diff", "--quiet", "HEAD", "--", "pyproject.toml", ".github"], cwd=ROOT).returncode == 0
    dc = {
        "DC1 approvals transcribed": all(status_cell(st.get(k, "")).startswith("**APPROVED") for k in ("D4", "D5", "D26", "D7", "D8", "D21", "D24", "D27")),
        "DC2 D21 four clarifications": all(s in d177 for s in ("Closed list of manual non-integrity reason codes", "Trigger lists reconciled",
                                                             "One wording for the integrity categories", "Already-committed CA exits")),
        "DC3 D24 clarifications + leaver rules + 7.1": all(s in d173 for s in ("anchored fetch time", "Missing constituent file", "TRANSITION_RESOLVED",
                                                                              "Mergers and demergers", "Genesis seeding", "Timely announcement",
                                                                              "Late announcement before the effective date", "Discovery after the effective date",
                                                                              "Failed exit")) and "on T with a price on T" not in ades
                                                       and "handled as `NO_PRICE` (17.4)" not in ades,
        "DC4 D22 register section consolidated": "SUPERSEDED as the statement of the proposal" in rd22 and "Nothing about D22 is decided" in rd22,
        "DC5 18.1 band reference": "Band evidence (section 4) using the row's official `PREV_CL_PR`" not in ades,
        "DC6 L1/L2(SCENARIO)/L3 mapping": "includes the SCENARIO chain" in des and "including the SCENARIO chain" in reg,
        "DC7 T-scope": "belongs to **G3 and G4**" in des and "plus T13's documents" in des,
        "DC8 TB2 recorded": "TB2 PASSED by your report" in des and "2a407bccb479b4d1613ac8489c8cb81547b2cc20d2aca271955b54d2ec2001e0" in des
                            and "bbdc40fa24749037b6f2b895b71b98324421a978e75937870153fc35ffac7340" in des and "Host verification (I4, G3) is not done" in des,
        "DC9 T13 CI 3.12 and 3.13": "**3.12 and 3.13**" in t13 and "D16 (pending)" in t13,
        "DC10 CA-X register row": status_cell(st.get("CA-X", "")).startswith("**PENDING USER APPROVAL"),
        "DC11 I14/I15 drafts": (ROOT / "docs/phase8/I14_APPROVAL_RECORD_PROCEDURE.md").is_file()
                               and (ROOT / "docs/phase8/I15_MEMBERSHIP_UPDATE_PROCEDURE.md").is_file()
                               and "[PENDING D23]" in (ROOT / "docs/phase8/I14_APPROVAL_RECORD_PROCEDURE.md").read_text(),
        "DC12 lint/CI proposal documented, config untouched": "### 29.5 Lint and CI proposal" in des and clean_cfg,
        "DC13 E16 corrected": "Fixed-band limits use NSE's `PREV_CL_PR`" not in active(e16) and "PricRg" in e16,
    }
    n = 0
    for k, v in dc.items():
        n += v
        print(f"  [{'DONE' if v else 'OPEN'}] {k}")
    print(f"DC done: {n}/13")
    return n == 13


def g0_12():
    print("G0-12 (v3): document hashes (inspection baseline; not a freeze; nothing committed)")
    for p in (DES, REG, ROOT / "docs/phase8/I14_APPROVAL_RECORD_PROCEDURE.md", ROOT / "docs/phase8/I15_MEMBERSHIP_UPDATE_PROCEDURE.md"):
        b = p.read_bytes()
        print(f"  {hashlib.sha256(b).hexdigest()}  {p.relative_to(ROOT)}  ({len(b)} bytes)")
    for p in (PRE_REG, PRE_DES):
        if p:
            print(f"  pre-edit: {hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}")
    return True


def g0_13():
    print("G0-13 (new): D5/D24 consistency checks (authorisation of 2026-12-08, section 7)")
    ok = True
    d33 = sec(des, "### 3.3", "### 3.4")
    d173 = sec(des, "### 17.3", "### 17.4")
    d292 = sec(des, "### 29.2", "### 29.3")
    t10 = sec(des, "## 10. Testing plan", "## 11.")
    d71 = next(ln for ln in des.splitlines() if ln.startswith("| Universe |"))
    d5 = status_rows(reg).get("D5", "")
    cax = sec(reg, "### Scheduling", "### Failure causes")
    # 1 no contradiction: no active statement that leaver exits expire
    contra = [ln for ln in ades.splitlines() + areg.splitlines()
              if re.search(r"(?i)(leaver|leaves_index)", ln) and re.search(r"(?i)\bexpire|EXPIRED", ln) and not re.search(r"(?i)exempt|never expires|not expire|past K", ln)]
    ok &= show(not contra, "1 D5 and D24 do not contradict (no active line says leaver exits expire)", "; ".join(c[:80] for c in contra))
    ok &= show("index-leaver exits" in d5 and "exempt from the K = 5 expiry" in d173 and "Index-leaver exit (D24 rules 1–4) ─▶ retried every open until FILLED (exempt from K" in d33,
               "2 index-leaver exits explicitly exempt from K = 5 (register D5, design 17.3, 3.3)")
    ok &= show("CA exits are exempt from the K = 5 expiry (D5)" in cax and "CA exit (CA-X) ─▶ retried every open until FILLED (exempt from K)" in d33
               and "CA exits (unchanged)" in d5, "3 corporate-action exits keep their exemption (CA-X, 3.3, D5)")
    ok &= show("keep retrying under the applicable exit rules until execution is feasible" in d173 and "Retried at every open" in d292,
               "4 failed index-leaver exits continue retrying")
    ok &= show("removes only the expiry" in d292 and "never bypasses the evidence, integrity, VOID, kill-switch, membership or execution rules" in d173
               and "VOID sessions commit nothing" in d292, "5 retry does not bypass integrity or execution constraints")
    ok &= show("members effective at T+1" in d71 and "open of the last member session" in d173 and "Rule 1's timing is the D24 T+1 logic" in d292,
               "6 D24 T+1 membership and leaver timing consistent (7.1, 17.3, 29.2)")
    ok &= show(all(f"G2-MEM-{n:02d}" in t10 for n in range(9, 13)), "7 test plan includes G2-MEM-09..12 (design 10)")
    ok &= show(bool(re.search(r"G2-MEM-12\*\*.{0,200}past K = 5", t10)) and "never expires" in t10,
               "8 test plan covers leaver exits continuing beyond K = 5 (G2-MEM-12)")
    return ok


def g0_08():
    print("G0-08 (v3): CA-X has a register row identifying covered parts and parts needing a separate decision")
    row = status_rows(reg).get("CA-X", "")
    ok = show(status_cell(row).startswith("**PENDING USER APPROVAL"), "CA-X status PENDING USER APPROVAL")
    ok &= show("Parts already covered elsewhere" in row and "Needing your separate decision" in row, "covered and separate parts listed")
    ok &= show("D21's approval does not approve these rules" in reg, "D21 approval does not approve CA-X")
    print("  [info] the CA-X DECISION itself remains pending (G0-10)")
    return ok


def g0_09():
    print("G0-09 (v3): I14 and I15 procedures drafted (drafts; not yet reviewed by you)")
    i14 = (ROOT / "docs/phase8/I14_APPROVAL_RECORD_PROCEDURE.md")
    i15 = (ROOT / "docs/phase8/I15_MEMBERSHIP_UPDATE_PROCEDURE.md")
    ok = show(i14.is_file() and "DRAFT" in i14.read_text(), "I14 draft exists")
    ok &= show(i15.is_file() and "DRAFT" in i15.read_text(), "I15 draft exists")
    if i14.is_file():
        t = i14.read_text()
        ok &= show(t.count("[PENDING D23") >= 4 and "No signing procedure is defined until you decide" in t, "I14 marks D23-dependent elements PENDING; no signing procedure invented")
    if i15.is_file():
        t = i15.read_text()
        ok &= show(all(s in t for s in ("Genesis seeding", "VOID", "anchored fetch time", "[REVIEW]")), "I15 covers seeding, VOID rule, anchored proof; review items marked")
    return ok


sys.exit(0 if {"G0-01": g0_01, "G0-02": g0_02, "G0-03": g0_03, "G0-04": g0_04, "G0-05": g0_05,
               "G0-08": g0_08, "G0-09": g0_09, "G0-12": g0_12, "G0-13": g0_13}[AID]() else 1)
