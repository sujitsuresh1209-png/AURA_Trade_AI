#!/usr/bin/env python3
"""Phase 8 G0 read-only audits, v4 (after Revision 17: D25). Writes nothing but stdout.
Exit 0 = criterion met (PASS), 1 = not met (FAIL).

Usage: g0_audit_v4.py <AUDIT_ID> <REPO_ROOT> [<PRE_EDIT_REGISTER> <PRE_EDIT_DESIGN>]
  Pre-edit = Revision 16 copies (RUN-20261208-03/pre_edit/docs). The scripts directory (apply17.py,
  sec30.md, user_msg.txt) is located next to this file.

v4 changes from v3 (documented, not silent):
- G0-01: D25 moved from the "unchanged" list to the approval checks. Every other status row is compared
  with the Revision 16 register: byte-identical, except D8 and D24, which are compared after removing
  their declared Revision 17 annotations. The D25 recorded row is checked against the user's message.
- G0-03: the RUN-20261208-01 manual review is keyed to the Revision 15 design (RUN-20261208-02/pre_edit),
  where its line numbers apply.
- New G0-14: the current documents equal the Revision 16 copies plus exactly the declared edits
  (apply17.py --dry-run reproduces every SHA-256).
- New G0-15: the D25 audit list (X/Y, BE, D21, D24/K = 5, no authorisation inferred, D25-DC1..DC6).
- New G0-16: no active statement that D25 (core) is still pending.
- New G0-17: repository scope: only untracked documentation; no source, test, config, CI, model or data change.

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
SCR = Path(__file__).resolve().parent
REVIEW_BASE = ROOT / "docs/phase8/evidence/G0/RUN-20261208-02/pre_edit/PHASE8A_PREIMPLEMENTATION_DESIGN.md"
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
    print("G0-01 (v4): approvals recorded with scope (now incl. D25); all other statuses unchanged vs Revision 16 register")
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
        "D25": ["**APPROVED: core D25, with the stated exclusions and clarifications**", "the five classes",
                "no retrospective reclassification", "n_gap, n_excused, n_prelist and n_stale", "n_gap ≥ X → VOID",
                "n_excused + n_prelist ≥ Y → incident and validity review, never automatic VOID",
                "n_stale has no session-validity effect", "EQ full-exit evidence process",
                "X = 3 and Y = 5 (D18 parameters, unapproved and inactive)",
                "BE-series exits (D25-BE: PROPOSED; TB5 evidence and your separate approval needed)",
                "K = 5 exemption", "never discards it", "the D21 integrity override", "D25 creates no kill-switch exception",
                "Until Revision 16: PENDING USER APPROVAL"],
    }
    for did, needles in req.items():
        row = st.get(did, "")
        cell = status_cell(row)
        ok_prefix = cell.startswith(needles[0])
        g += not show(ok_prefix, f"{did}: status begins {needles[0]!r}", cell[:110].replace("\n", " "))
        for n in needles[1:]:
            g += not show(n in row, f"{did}: row states {n!r}")
        if did not in ("D21-RC", "CA-X", "D25"):
            g += not show("Until Revision 15: PENDING USER APPROVAL" in row, f"{did}: earlier status preserved in the row")
    ids = " | ".join(r[1] for r in rec)
    for need in ("D4, D5, D26, D7, D27, D8", "D21", "D24", "D24 leaver exits", "D5 / D24"):
        g += not show(any(r[1] == need for r in rec), f"verbatim record row {need!r}")
    g += not show(any("Timely announcement: if removal is known before the previous session's cut-off" in r[3] for r in rec),
                  "leaver rules recorded verbatim (rule 1 wording of 2026-12-08)")
    # D25 recorded row, verbatim against the user's message
    msg = (SCR / "user_msg.txt").read_text()
    appr = "D25 — APPROVE CORE D25 with the stated exclusions and clarifications."
    d25 = [r for r in rec if r[1] == "D25"]
    g += not show(len(d25) == 1 and d25[0][0] == "2026-12-08", "exactly one D25 recorded row, dated 2026-12-08 (date of your message)")
    g += not show(('"' + appr + '"') in msg and d25 and d25[0][3].startswith('"' + appr + '"'), "D25 approval sentence recorded verbatim")
    g += not show(bool(d25) and d25[0][2].startswith("**APPROVED: core D25"), "D25 recorded decision label")
    scope_words = msg.split("Record D25 as APPROVED, with the exact scope:")[1].split("2. Apply the six")[0]
    norm = lambda t: re.sub(r"[\s•*;]+", " ", t).strip()
    g += not show(bool(d25) and norm(scope_words) in norm(d25[0][3]), "D25 scope items 1-10 recorded verbatim (whitespace/bullets normalised)")
    dc = [r for r in rec if r[1] == "D25-DC1–DC6"]
    g += not show(len(dc) == 1 and "not a decision; not G1 approval" in dc[0][2]
                  and all(re.search(rf"^DC{i}\. ", msg, re.M) and re.search(rf"^(DC{i}\. .*)$", msg, re.M).group(1) in dc[0][3] for i in range(1, 7)),
                  "D25-DC1..DC6 authorisation row: DC texts verbatim; marked not a decision, not G1")
    # unchanged rows
    if PRE_REG:
        pre = PRE_REG.read_text()
        print(f"  [info] pre-edit register sha256 {hashlib.sha256(pre.encode()).hexdigest()}")
        pst = status_rows(pre)
        others = [k for k in pst if k not in ("D8", "D24", "D25")]
        print(f"  [info] {len(pst)} status rows in the Revision 16 register; {len(st)} now")
        g += not show(set(pst) == set(st), "same set of status rows (none added or removed)")
        for did in others:
            g += not show(pst.get(did) == st.get(did), f"{did}: status row byte-identical to Revision 16")
        ann = re.compile(r";? ?\*\*\[Revision 17[^\]]*\]\*\*")
        for did in ("D8", "D24"):
            cur = ann.sub("", st.get(did, "")).replace("(~~pending~~ core approved 2026-12-08, Revision 17)", "(pending)")
            g += not show(cur == pst.get(did), f"{did}: identical to Revision 16 apart from the declared Revision 17 annotation")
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
    print("G0-03 (v4): superseded rules still presented as active")
    reviewed = set()
    if REVIEW_BASE.is_file():
        pl = REVIEW_BASE.read_text().splitlines()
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


def g0_14():
    print("G0-14 (new): current documents = Revision 16 copies + exactly the declared Revision 17 edits")
    pre_root = PRE_REG.parent if PRE_REG else None
    out = subprocess.run([sys.executable, "-I", str(SCR / "apply17.py"), str(pre_root), str(SCR / "user_msg.txt"),
                          str(SCR / "sec30.md"), "--dry-run"], capture_output=True, text=True)
    print(out.stdout.rstrip())
    ok = show(out.returncode == 0 and "DRY RUN OK" in out.stdout, "apply17.py applies cleanly to the Revision 16 copies (all anchors unique)")
    cur = {"PHASE8A_PREIMPLEMENTATION_DESIGN.md": DES, "PHASE8A_DECISION_REGISTER.md": REG,
           "I14_APPROVAL_RECORD_PROCEDURE.md": ROOT / "docs/phase8/I14_APPROVAL_RECORD_PROCEDURE.md",
           "I15_MEMBERSHIP_UPDATE_PROCEDURE.md": ROOT / "docs/phase8/I15_MEMBERSHIP_UPDATE_PROCEDURE.md"}
    for name, p in cur.items():
        m = re.search(rf"^{re.escape(name)} edits: \d+ sha256: ([0-9a-f]{{64}})", out.stdout, re.M)
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        ok &= show(bool(m) and m.group(1) == h, f"{name}: reproduced SHA-256 equals current file", h)
    return ok


def g0_15():
    print("G0-15 (new): D25 audit list (authorisation of 2026-12-08, section 4)")
    ok = True
    d181 = sec(des, "### 18.1", "### 18.2")
    d191 = sec(des, "### 19.1", "### 19.2")
    s30 = sec(des, "## 30.", "**Confirmation.**")
    pre_des = PRE_DES.read_text() if PRE_DES else ""
    pre_reg = PRE_REG.read_text() if PRE_REG else ""
    # (a) X and Y unapproved and inactive
    blk = lambda t: t[t.index("**Authoritative D11, D18 and G4 classification (Revision 15).**"):t.index("\n", t.index("**Outside D11, D18 and G4 (unchanged):**"))]
    ok &= show(blk(des) == blk(pre_des) and blk(reg) == blk(pre_reg), "a1 D18 block (13 items, incl. 11 X = 3 and 12 Y = 5) byte-identical to Revision 16 in both documents")
    ok &= show("| 11 | Price coverage (C4, D25) | X = 3 missing members → VOID |" in blk(des) and "| 12 | Price coverage (C4, D25) | Y = 5 explained gaps → review |" in blk(des),
               "a2 X and Y still listed as D18 items 11 and 12")
    ok &= show(status_cell(status_rows(reg).get("D18", "")) == status_cell(status_rows(pre_reg).get("D18", "")), "a3 register D18 status row unchanged (NOT APPROVED; INACTIVE)")
    added = [l[1:] for f_new, f_old in ((des, pre_des), (reg, pre_reg)) for l in __import__("difflib").unified_diff(f_old.splitlines(), f_new.splitlines(), lineterm="", n=0)
             if l.startswith("+") and not l.startswith("+++")]
    bad = [l[:100] for l in added if re.search(r"\b(X = 3|Y = 5|X=3|Y=5|\b3 and 5\b|3 or 5)", active(l)) and not re.search(r"(?i)unapproved|not approved|remain unapproved|stay unapproved", active(l))]
    ok &= show(not bad, f"a4 every added line naming X = 3 / Y = 5 says unapproved ({len(added)} added lines scanned)", "; ".join(bad))
    # (b) BE-series unapproved
    be = re.compile(r"(?i)BE-series|BE series|\bD25-BE\b|BE \(trade-for-trade")
    neg = re.compile(r"(?i)not approved|unapproved|PROPOSED|proposed|excluded|pending|TB5|still open|Waiting on evidence|open item|investigation")
    hits = [(n, i, active(l)) for n, t in (("design", des), ("register", reg)) for i, l in enumerate(t.splitlines(), 1) if be.search(active(l))]
    badbe = [f"{n}:{i}" for n, i, l in hits if re.search(r"\bAPPROVED\b|\bapproved\b", l) and not neg.search(l)]
    ok &= show(not badbe, f"b1 no active line presents BE-series exits as approved ({len(hits)} BE lines scanned)", ", ".join(badbe))
    ok &= show("BE-series exits are not approved" in d181 and "D25-BE | **PROPOSED; not approved.**" in s30, "b2 18.1 (D25-DC4) and 30.3 state BE-series exits unapproved")
    # (c) D21 preserved
    for a, b in (("### 17.7", "### 17.8"), ("### 29.3", "### 29.4")):
        ok &= show(sec(des, a, b) == sec(pre_des, a, b), f"c {a} byte-identical to Revision 16")
    for k in ("D21", "D21-RC", "CA-X"):
        ok &= show(status_rows(reg).get(k) == status_rows(pre_reg).get(k), f"c register {k} row byte-identical to Revision 16")
    ok &= show("D25 creates no kill-switch exception" in d181 and "Integrity triggers always override" in d181, "c 18.1 D25-DC6: no kill-switch exception; integrity overrides")
    # (d) D24 retries and K = 5
    ok &= show(sec(des, "### 3.3", "### 3.4") == sec(pre_des, "### 3.3", "### 3.4"), "d 3.3 (order lifecycle, K = 5 exemptions) byte-identical to Revision 16")
    cur292 = re.sub(r"\(~~D25 pending~~ \*\*\[Revision 17[^\]]*\]\*\*\)", "(D25 pending)", sec(des, "### 29.2", "### 29.3"))
    ok &= show(cur292 == sec(pre_des, "### 29.2", "### 29.3"),
               "d 29.2 (leaver rules 1-4, K = 5 exemption, no-bypass list) identical to Revision 16 apart from the one declared annotation")
    for k in ("D5", "D26"):
        ok &= show(status_rows(reg).get(k) == status_rows(pre_reg).get(k), f"d register {k} row byte-identical to Revision 16")
    ok &= show("`NOT_TRADABLE` defers an outstanding exit; it never discards it." in d181 and "exempt from the K = 5 expiry" in d181
               and "retried under rule 4" in d181, "d 18.1 D25-DC3: defer not discard; rule 4 retries; K = 5 exemption")
    # (e) no implementation / paper-trading authorisation inferred
    auth = re.compile(r"(?i)\b(authori[sz]ed?|authori[sz]ation|approv\w*|permitted|start\w*)\b")
    topic = re.compile(r"(?i)\bG1\b|implement|paper trading|PRODUCTION|broker|official start")
    negs = re.compile(r"(?i)\bnot\b|\bno\b|\bnever\b|isn't|NOT|nothing")
    bade = [l[:120] for l in added if topic.search(active(l)) and auth.search(active(l)) and not negs.search(active(l))]
    ok &= show(not bade, "e no added line grants or infers implementation, G1, PRODUCTION, broker or paper-trading authority", "; ".join(bade))
    # (f) D25-DC1..DC6 present
    dcs = {
        "D25-DC1": "**Evidence precedence (D25-DC1).**" in d181 and "**Identifier mapping (D25-DC1).**" in d181 and "Conflicting evidence fails closed" in d181 and "D25-DC1" in d191,
        "D25-DC2": "**Suspension evidence must be in force (D25-DC2).**" in d181 and "D25-DC2" in d191,
        "D25-DC3": "D25-DC3: `NOT_TRADABLE` and D24 leaver exits" in d181,
        "D25-DC4": "**[Revision 17, D25-DC4.]**" in d181 and "**EQ exits** are within the approved D25 scope." in d181,
        "D25-DC5": "**Immutability (D25-DC5).**" in d181 and "D25-DC5] Immutable after T's cut-off" in d191,
        "D25-DC6": "**D25 overrides none of the following (Revision 17, D25-DC6).**" in d181,
    }
    for k, v in dcs.items():
        ok &= show(v, f"f {k} written into 18.1/19.1")
    ok &= show("### 30.2 Clarifications D25-DC1–DC6" in s30 and all(f"| D25-DC{i} |" in s30 for i in range(1, 7)), "f 30.2 lists D25-DC1..DC6 with locations")
    # (g) 18.1 stale line struck
    ok &= show("D25 itself is still **PENDING**." not in active(d181) and "~~D25 itself is still **PENDING**.~~" in d181, "g 'D25 itself is still PENDING' struck through, kept as history")
    return ok


def g0_16():
    print("G0-16 (new): no active statement that D25 (core) is still pending")
    hist = []
    bad = []
    for name, p in (("design", DES), ("register", REG), ("I14", ROOT / "docs/phase8/I14_APPROVAL_RECORD_PROCEDURE.md"),
                    ("I15", ROOT / "docs/phase8/I15_MEMBERSHIP_UPDATE_PROCEDURE.md")):
        lines = p.read_text().splitlines()
        for i, l in enumerate(lines, 1):
            a = active(l)
            if not re.search(r"D25(?!-BE)(?! BE)[^|]{0,40}?\b(pending|PENDING)\b", a):
                continue
            if "Revision 17" in l or "D25 itself is still PENDING\" is struck" in l:
                continue
            blk = next((lines[j] for j in range(i - 1, -1, -1) if re.match(r"^\*\*Revision \d+ changes|^## |^# ", lines[j])), "")
            if re.match(r"^\*\*Revision ([1-9]|1[0-6]) changes", blk):
                hist.append(f"{name}:{i} (history block: {blk[:30]})")
                continue
            bad.append(f"{name}:{i}: {a[:120]}")
    for h in hist:
        print("  [history]", h)
    for b in bad:
        print("  ACTIVE:", b)
    print(f"Active stale D25-pending statements: {len(bad)}")
    return not bad


def g0_17():
    print("G0-17 (new): repository scope - documentation only")
    ok = True
    import os
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    print(f"  [info] HEAD {head}")
    ok &= show(head == "ef8d87d0c4c059590bb7dc66cad21d99e5149c23", "HEAD unchanged (no commit)")
    d = subprocess.run(["git", "diff", "HEAD", "--name-only"], cwd=ROOT, capture_output=True, text=True).stdout.split()
    ok &= show(not d, "no tracked file modified (git diff HEAD empty): no source, test, config, CI, model or dataset change", " ".join(d))
    st = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all"], cwd=ROOT, capture_output=True, text=True).stdout.splitlines()
    outside = [l for l in st if not l.startswith("?? docs/")]
    ok &= show(not outside, f"all {len(st)} working-tree entries are untracked files under docs/", "; ".join(outside[:5]))
    stg = subprocess.run(["git", "diff", "--cached", "--name-only"], cwd=ROOT, capture_output=True, text=True).stdout.split()
    ok &= show(not stg, "nothing staged")
    ups = subprocess.run(["git", "status", "-sb"], cwd=ROOT, capture_output=True, text=True).stdout.splitlines()[0]
    print(f"  [info] {ups}")
    ok &= show("AURA_SEALED_DATABASE_URL" not in os.environ, "AURA_SEALED_DATABASE_URL unset")
    ok &= show(not (ROOT / "src" / "aura" / "forward").exists(), "no forward-engine package (no implementation)")
    return ok


sys.exit(0 if {"G0-01": g0_01, "G0-02": g0_02, "G0-03": g0_03, "G0-04": g0_04, "G0-05": g0_05,
               "G0-08": g0_08, "G0-09": g0_09, "G0-12": g0_12, "G0-13": g0_13,
               "G0-14": g0_14, "G0-15": g0_15, "G0-16": g0_16, "G0-17": g0_17}[AID]() else 1)
