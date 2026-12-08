#!/usr/bin/env python3
"""Revision 18 focused read-only audits. Writes nothing but stdout. Exit 0 = PASS.
Usage: r18_audit.py <ID> <REPO_ROOT> <PRE_EDIT_DOCS_DIR>   (pre-edit = Revision 17 copies)"""
import difflib, hashlib, os, re, subprocess, sys
from pathlib import Path
AID, ROOT, PRE = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
SCR = Path(__file__).resolve().parent
F = {"design": "PHASE8A_PREIMPLEMENTATION_DESIGN.md", "register": "PHASE8A_DECISION_REGISTER.md",
     "I14": "phase8/I14_APPROVAL_RECORD_PROCEDURE.md", "I15": "phase8/I15_MEMBERSHIP_UPDATE_PROCEDURE.md"}
cur = {k: (ROOT / "docs" / v).read_text() for k, v in F.items()}
pre = {k: (PRE / v).read_text() for k, v in F.items()}
active = lambda t: re.sub(r"~~.*?~~", "", t, flags=re.S)
ORDER = ["TRANSITION_RESOLVED", "PRE_LISTING", "SUSPENDED", "TRANSITION_UNRESOLVED", "MISSING_DATA"]

def show(ok, label, detail=""):
    print(f"  [{'OK ' if ok else 'GAP'}] {label}" + (f" -- {detail}" if detail else "")); return ok

def sec(t, a, b):
    i = t.index(a); return t[i:t.index(b, i + len(a))]

def rows(t):
    out, on, curk = {}, False, None
    for ln in t.splitlines():
        if ln.startswith("## Status of every decision"): on = True; continue
        if on and ln.startswith("### "): break
        if not on: continue
        if ln.startswith("| ") and not ln.startswith("| ID") and not ln.startswith("|---"):
            curk = ln.strip("|").split("|")[0].strip(); out[curk] = ln
        elif curk: out[curk] += "\n" + ln
    return out

def added(k):
    return [l[1:] for l in difflib.unified_diff(pre[k].splitlines(), cur[k].splitlines(), lineterm="", n=0)
            if l.startswith("+") and not l.startswith("+++")]

def r1():
    print("R18-01: current documents = Revision 17 copies + exactly the declared edits (apply18.py --dry-run)")
    out = subprocess.run([sys.executable, "-I", str(SCR / "apply18.py"), str(PRE), str(SCR / "user_msg.txt"), "--dry-run"], capture_output=True, text=True)
    print(out.stdout.rstrip()); ok = show(out.returncode == 0 and "DRY RUN OK" in out.stdout, "applies cleanly; every anchor unique")
    for k in ("design", "register", "I15"):
        name = Path(F[k]).name; m = re.search(rf"^{re.escape(name)} edits: \d+ sha256: ([0-9a-f]{{64}})", out.stdout, re.M)
        h = hashlib.sha256(cur[k].encode()).hexdigest()
        ok &= show(bool(m) and m.group(1) == h, f"{k}: reproduced SHA-256 equals current", h)
    ok &= show(cur["I14"] == pre["I14"], "I14 byte-identical to Revision 17 (D23/I14 requirements untouched)")
    return ok

def r2():
    print("R18-02: approval recorded verbatim with date; nothing else changed in the register's decision rows")
    msg = (SCR / "user_msg.txt").read_text()
    verb = " ".join(l.strip() for l in msg.split("Your task:")[0].splitlines()[1:] if l.strip())
    rec = [l for l in cur["register"].splitlines() if l.startswith("| 2026-12-08 | D25-DC1 precedence |")]
    ok = show(len(rec) == 1, "exactly one recorded row 'D25-DC1 precedence', dated 2026-12-08 (date of your message)")
    ok &= show(bool(rec) and f'"{verb}"' in rec[0], "your approval text recorded verbatim (line breaks removed)")
    ok &= show(bool(rec) and "not yet in a D23/I14 approval record" in rec[0], "row states it is not yet in a D23/I14 approval record")
    prer = [l for l in pre["register"].splitlines() if l.startswith("| 20")]
    curr = [l for l in cur["register"].splitlines() if l.startswith("| 20")]
    ok &= show(all(l in curr for l in prer) and len(curr) == len(prer) + 1, f"all {len(prer)} earlier recorded rows unchanged; one row added")
    ps, cs = rows(pre["register"]), rows(cur["register"])
    ok &= show(set(ps) == set(cs), f"same {len(cs)} status rows")
    same = [k for k in ps if k != "D25" and ps[k] == cs[k]]
    ok &= show(len(same) == len(ps) - 1, f"{len(same)} of {len(ps)-1} status rows other than D25 byte-identical to Revision 17")
    ins = " **Revision 18:** the D25-DC1 evidence precedence order and conflict rule are approved by you (2026-12-08; design 31); register record only, not yet in a D23/I14 approval record."
    ok &= show(cs["D25"].replace(ins, "") == ps["D25"], "D25 row = Revision 17 row + one declared sentence (decisions, exclusions, X/Y, BE preserved)")
    return ok

def r3():
    print("R18-03: D25-DC1 marked user-approved; step wording unchanged; one order everywhere")
    d = sec(cur["design"], "### 18.1", "### 18.2"); dp = sec(pre["design"], "### 18.1", "### 18.2")
    steps = lambda t: [l for l in t.splitlines() if re.match(r"^[1-5]\. \*\*(TRANSITION_RESOLVED|PRE_LISTING|SUSPENDED|TRANSITION_UNRESOLVED|MISSING_DATA):\*\*", l)]
    ok = show(steps(d) == steps(dp) and len(steps(d)) == 5, "the five step lines in 18.1 are byte-identical to Revision 17")
    ok &= show([re.search(r"\*\*(\w+):", l).group(1) for l in steps(d)] == ORDER, "18.1 step order = approved order")
    ok &= show("this five-step order and the conflict rule below are approved by you (2026-12-08)" in d, "18.1 precedence marked approved")
    ok &= show('Conflicting evidence must fall into a class counted in `n_gap` and must create an incident."]**' in d, "18.1 conflict rule marked approved (your words)")
    ok &= show("identifier mapping stays a Revision 17 clarification" in cur["design"], "identifier mapping not over-claimed as approved")
    bad = []
    for k in ("design", "register", "I15"):
        for i, l in enumerate(active(cur[k]).splitlines(), 1):
            C = r"(?:TRANSITION_RESOLVED|PRE_LISTING|SUSPENDED|TRANSITION_UNRESOLVED|MISSING_DATA)"
            for chain in re.findall(rf"{C}(?:\s*→\s*{C}){{2,}}", l):   # arrow-joined sequences of 3+ classes
                seq = [x.strip() for x in chain.split("→")]
                if seq != [o for o in ORDER if o in seq]: bad.append(f"{k}:{i}")
    n = sum(len(re.findall(r"(?:TRANSITION_RESOLVED|PRE_LISTING|SUSPENDED|TRANSITION_UNRESOLVED|MISSING_DATA)(?:\s*→\s*(?:TRANSITION_RESOLVED|PRE_LISTING|SUSPENDED|TRANSITION_UNRESOLVED|MISSING_DATA)){2,}", active(cur[k]))) for k in ("design", "register", "I15"))
    ok &= show(not bad and n > 0, f"every arrow-joined class sequence ({n} found) follows the approved order", ", ".join(bad))
    for k, needle in (("design", "includes the approved D25-DC1 precedence"), ("design", "that precedence order and its conflict rule are approved by you"),
                      ("I15", "MISSING_DATA, first match wins, and the conflict rule are approved by you")):
        ok &= show(needle in cur[k], f"{k}: reference updated ({needle[:45]}…)")
    return ok

def r4():
    print("R18-04: preserved items (X/Y, BE, BE-close question, D21, D24, D5/D26, D29, D23/I14)")
    ok = True
    blk = lambda t: t[t.index("**Authoritative D11, D18 and G4 classification (Revision 15).**"):t.index("\n", t.index("**Outside D11, D18 and G4 (unchanged):**"))]
    ok &= show(all(blk(cur[k]) == blk(pre[k]) for k in ("design", "register")), "D18 block (incl. X = 3, Y = 5) byte-identical in both documents")
    for a, b in (("### 3.3", "### 3.4"), ("### 17.3", "### 17.4"), ("### 17.7", "### 17.8"), ("### 26.2", "### 26.3"), ("### 26.3", "### 26.4"),
                 ("### 29.2", "### 29.3"), ("### 29.3", "### 29.4"), ("### 30.4", "### 30.5"), ("### 30.5", "## 31.")):
        if b == "## 31.":   # 30.5 is followed by the new section 31 now, by the closing rule before
            same = sec(cur["design"], a, b).rstrip() == sec(pre["design"], a, "\n---\n\n**Confirmation.**").rstrip()
        else:
            same = sec(cur["design"], a, b) == sec(pre["design"], a, b)
        ok &= show(same, f"design {a} byte-identical to Revision 17")
    ps, cs = rows(pre["register"]), rows(cur["register"])
    for k in ("D5", "D26", "D21", "D21-RC", "D24", "D29", "D18", "D23", "CA-X"):
        ok &= show(ps.get(k) == cs.get(k), f"register {k} row byte-identical")
    adds = added("design") + added("register") + added("I15")
    ok &= show(not [l for l in adds if re.search(r"(?i)BE-series|BE series|D25-BE", l) and re.search(r"\bapproved\b", l) and not re.search(r"(?i)unapproved|not approved|stay unapproved", l)],
               "no added line presents BE-series exits as approved")
    ok &= show("The BE-close question (30.4): open." in cur["design"], "BE-close question stated open")
    ok &= show(not [l for l in adds if re.search(r"X = 3|Y = 5", l) and not re.search(r"(?i)unapproved", l)], "every added line naming X = 3 / Y = 5 says unapproved")
    chain = [l for l in adds if re.search(r"I14|D23", l)]
    badc = [l[:90] for l in chain if not re.search(r"(?i)not yet|pending|has \*\*not\*\*|untouched", l)]
    ok &= show(chain and not badc, f"all {len(chain)} added lines naming D23/I14 say it is pending / not yet entered", "; ".join(badc))
    badg = [l[:90] for l in adds if re.search(r"(?i)\bG1\b|implement|paper trading|PRODUCTION|broker", l) and re.search(r"(?i)authori|approv|permit", l)
            and not re.search(r"(?i)\bnot\b|\bno\b|nothing", l)]
    ok &= show(not badg, "no added line infers G1, implementation, PRODUCTION, broker or paper-trading authority", "; ".join(badg))
    return ok

def r5():
    print("R18-05: stale references - precedence still described as proposed, pending or awaiting review")
    bad = []
    for k in ("design", "register", "I14", "I15"):
        for i, l in enumerate(cur[k].splitlines(), 1):
            a = active(l)
            if re.search(r"(?i)precedence", a) and re.search(r"(?i)proposed|pending|not approved|unapproved|for your review|my drafting|please review", a) \
               and "Revision 18" not in l and not l.startswith("| 20"):   # recorded rows are verbatim history
                bad.append(f"{k}:{i}: {a[:110]}")
    print("  [info] verbatim 'Recorded user decisions' rows are excluded (history, quoted as written)")
    for b in bad: print("  STALE?", b)
    print(f"Stale precedence references: {len(bad)}"); return not bad

def r6():
    print("R18-06: repository scope - documentation only")
    ok = True
    h = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    ok &= show(h == "ef8d87d0c4c059590bb7dc66cad21d99e5149c23", "HEAD unchanged (no commit)", h)
    d = subprocess.run(["git", "diff", "HEAD", "--name-only"], cwd=ROOT, capture_output=True, text=True).stdout.split()
    ok &= show(not d, "git diff HEAD empty: no source, test, config, CI, model or dataset change")
    st = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all"], cwd=ROOT, capture_output=True, text=True).stdout.splitlines()
    ok &= show(all(l.startswith("?? docs/") for l in st), f"all {len(st)} working-tree entries are untracked files under docs/")
    ok &= show(not subprocess.run(["git", "diff", "--cached", "--name-only"], cwd=ROOT, capture_output=True, text=True).stdout.strip(), "nothing staged")
    ok &= show("AURA_SEALED_DATABASE_URL" not in os.environ, "AURA_SEALED_DATABASE_URL unset")
    ok &= show(not (ROOT / "src/aura/forward").exists(), "no forward-engine package")
    return ok

sys.exit(0 if {"R18-01": r1, "R18-02": r2, "R18-03": r3, "R18-04": r4, "R18-05": r5, "R18-06": r6}[AID]() else 1)
