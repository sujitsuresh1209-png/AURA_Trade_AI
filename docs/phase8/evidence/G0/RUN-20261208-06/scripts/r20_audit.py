#!/usr/bin/env python3
"""Revision 20 focused read-only audits. Writes nothing but stdout. Exit 0 = PASS.
Usage: r20_audit.py <ID> <REPO_ROOT>"""
import difflib, hashlib, os, re, subprocess, sys
from pathlib import Path
AID, ROOT = sys.argv[1], Path(sys.argv[2])
SCR = Path(__file__).resolve().parent; RUN = SCR.parent
EV = ROOT / "docs/phase8/evidence"
TER = ROOT / "docs/phase8/TEST_EVIDENCE_REGISTER.md"; PRE = RUN / "pre_edit/docs/phase8/TEST_EVIDENCE_REGISTER.md"
cur, pre = TER.read_text(), PRE.read_text()
sha = lambda b: hashlib.sha256(b).hexdigest()
def show(ok, label, detail=""):
    print(f"  [{'OK ' if ok else 'GAP'}] {label}" + (f" -- {detail}" if detail else "")); return ok

def r1():
    print("R20-01: exactly the two authorised strings changed")
    ok = show(sha(PRE.read_bytes()) == "4539eab5fb3e845f57a4037044131ba85ecc4e51d0df865c6c9d69da2610e887", "pre-edit copy = audited Revision 19 register (4539eab5…e887)")
    d = [l for l in difflib.unified_diff(pre.splitlines(), cur.splitlines(), lineterm="", n=0) if not l.startswith(("---", "+++"))]
    print("\n".join("    " + l for l in d))
    hunks = [l for l in d if l.startswith("@@")]
    ok &= show(hunks == ["@@ -179 +179 @@", "@@ -281 +281 @@"], "two one-line hunks, at lines 179 and 281")
    pl, cl = pre.splitlines(), cur.splitlines()
    ok &= show(len(pl) == len(cl) and all(a == b for i, (a, b) in enumerate(zip(pl, cl), 1) if i not in (179, 281)), "every other line identical")
    ok &= show(pl[178].replace("14aa1144…f6a", "14aa1144…b27a") == cl[178] and pl[280].replace("ead2e5a3…25ef", "ead2e5a3…458d") == cl[280],
               "line 179: 14aa1144…f6a → 14aa1144…b27a; line 281: ead2e5a3…25ef → ead2e5a3…458d; nothing else on those lines")
    ok &= show(cur.endswith("\n") == pre.endswith("\n") and len(cur.encode()) - len(pre.encode()) == 1, "byte length +1 (f6a → b27a; 25ef → 458d)")
    out = subprocess.run([sys.executable, "-I", str(SCR / "apply20.py"), str(RUN / "pre_edit/docs"), "--dry-run"], capture_output=True, text=True).stdout
    print("    " + out.replace("\n", "\n    ").rstrip())
    ok &= show(f"sha256: {sha(TER.read_bytes())}" in out and "DRY RUN OK" in out, "apply20.py --dry-run on the pre-edit copy reproduces the current SHA-256", sha(TER.read_bytes()))
    return ok

def r2():
    print("R20-02: corrected abbreviations match their full hashes and actual files")
    ok = True
    reg16 = EV / "G0/RUN-20261208-03/pre_edit/docs/PHASE8A_DECISION_REGISTER.md"
    h = sha(reg16.read_bytes()); print(f"    {h}  {reg16.relative_to(ROOT)}")
    ok &= show(h.startswith("14aa1144") and h.endswith("b27a"), "14aa1144…b27a = SHA-256 of the RUN-20261208-03 pre-edit register (Revision 16)")
    g12 = (EV / "G0/RUN-20261208-03/G0-12/log.txt").read_text()
    ok &= show(f"pre-edit: {h}  PHASE8A_DECISION_REGISTER.md" in g12, "same full hash recorded in RUN-20261208-03 G0-12 log")
    sec03 = cur[cur.index("## RUN-20261208-03"):cur.index("## RUN-20261208-04")]
    ok &= show("register `14aa1144…b27a`" in sec03 and "`pre_edit/docs/` holds the Revision 16 copies" in sec03, "line 179 sits in the RUN-20261208-03 section describing that pre-edit copy")
    ter19 = EV / "G0/RUN-20261208-05/pre_edit/docs/phase8/TEST_EVIDENCE_REGISTER.md"
    h2 = sha(ter19.read_bytes()); print(f"    {h2}  {ter19.relative_to(ROOT)}")
    ok &= show(h2.startswith("ead2e5a3") and h2.endswith("458d"), "ead2e5a3…458d = SHA-256 of the RUN-20261208-05 pre-edit evidence register")
    ok &= show(h2 == "ead2e5a33cb16b72c58e176d7df62477dc9fb094152c6c949484ce681e8f458d", "equals the full hash reported when RUN-20261208-04's section was appended")
    sec05 = cur[cur.index("## RUN-20261208-05"):]
    ok &= show("this register before this section, `ead2e5a3…458d`" in sec05, "line 281 sits in the RUN-20261208-05 section")
    ok &= show("14aa1144…f6a" not in cur and "ead2e5a3…25ef" not in cur, "neither incorrect abbreviation remains")
    return ok

def r3():
    print("R20-03: every hash quoted in the evidence register resolves")
    pool = {}
    for p in (ROOT / "docs").rglob("*"):
        if p.is_file() and "__pycache__" not in p.parts:
            b = p.read_bytes(); pool[sha(b)] = f"file {p.relative_to(ROOT)}"
            for x in re.findall(rb"[0-9a-f]{64}", b): pool.setdefault(x.decode(), f"quoted in {p.relative_to(ROOT)}")
    full = re.findall(r"`([0-9a-f]{64})`", cur)
    ok = show(all(h in pool for h in full), f"{len(full)} full hashes all found (as a file hash or in evidence content)", ", ".join(h[:12] for h in full if h not in pool))
    files = {sha(p.read_bytes()) for p in (ROOT / "docs").rglob("*") if p.is_file() and "__pycache__" not in p.parts}
    ab = re.findall(r"`([0-9a-f]{8})…([0-9a-f]{3,4})`", cur)
    unres = []
    for a, b in ab:
        if any(h.startswith(a) and h.endswith(b) for h in files): continue
        hit = [h for h in pool if h.startswith(a) and h.endswith(b)]
        if hit: print(f"    [non-file] {a}…{b} = {hit[0]} ({pool[hit[0]]})"); continue
        unres.append(f"{a}…{b}")
    ok &= show(not unres, f"{len(ab)} abbreviated hashes all resolve", ", ".join(unres))
    return ok

def r4():
    print("R20-04: evidence-register history preserved")
    p = pre.replace("14aa1144…f6a", "\0A").replace("ead2e5a3…25ef", "\0B")
    ok = show(cur.replace("14aa1144…b27a", "\0A").replace("ead2e5a3…458d", "\0B") == p, "reverting the two strings gives the pre-edit register byte for byte")
    for r in ("03", "04", "05"):
        q = (EV / f"G0/RUN-20261208-{r}/pre_edit/docs/phase8/TEST_EVIDENCE_REGISTER.md").read_bytes()
        ok &= show(PRE.read_bytes().startswith(q), f"pre-edit register still has the RUN-{r} starting register as a byte-prefix (append-only history)")
    for r, line in (("03", 179), ("05", 281)):
        q = (EV / f"G0/RUN-20261208-{r}/pre_edit/docs/phase8/TEST_EVIDENCE_REGISTER.md").read_bytes().decode()
        ok &= show(len(q.splitlines()) < line, f"line {line} lies after the RUN-{r} starting register (it was written by that run, not earlier history)")
    for title in ("## G0: read-only audits", "## G2: baseline repository tests", "## RUN-20261208-03", "## RUN-20261208-04", "## RUN-20261208-05"):
        ok &= show(cur.count(title) == pre.count(title) == 1, f"section kept: {title}")
    return ok

def r5():
    print("R20-05: no other file changed; repository scope")
    before = {l.split("  ", 1)[1]: l.split("  ", 1)[0] for l in (SCR / "before_sha.txt").read_text().splitlines()}
    now = {}
    for p in sorted((ROOT / "docs").rglob("*")):
        if p.is_file() and not str(p.relative_to(ROOT)).startswith("docs/phase8/evidence/G0/RUN-20261208-06/"):
            now[str(p.relative_to(ROOT))] = sha(p.read_bytes())
    changed = sorted(k for k in set(before) | set(now) if before.get(k) != now.get(k))
    ok = show(changed == ["docs/phase8/TEST_EVIDENCE_REGISTER.md"], f"of {len(before)} pre-existing files under docs/, only the evidence register differs", ", ".join(changed))
    pyc = ROOT / "docs/phase8/evidence/G0/RUN-20261208-03/scripts/__pycache__/g0_audit_v4.cpython-313.pyc"
    st = dict(l.rsplit(" ", 2)[0:1] + [l.rsplit(" ", 2)[1:]] for l in (SCR / "before_stat.txt").read_text().splitlines())
    ok &= show([str(int(pyc.stat().st_mtime)), str(pyc.stat().st_size)] == st[str(pyc.relative_to(ROOT))], "ignored Python cache file untouched (mtime and size unchanged)")
    new = sorted(str(p.relative_to(RUN)) for p in RUN.rglob("*") if p.is_file())
    print("    [info] new evidence folder RUN-20261208-06 holds", len(new), "files")
    g = lambda *a: subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True).stdout
    ok &= show(g("rev-parse", "HEAD").strip() == "ef8d87d0c4c059590bb7dc66cad21d99e5149c23", "HEAD unchanged (no commit)")
    ok &= show(not g("diff", "HEAD", "--name-only").strip() and not g("diff", "--cached", "--name-only").strip(), "no tracked change, nothing staged: no source, test, config, CI, model or dataset change")
    st2 = g("status", "--porcelain", "--untracked-files=all").splitlines()
    ok &= show(all(l.startswith("?? docs/") for l in st2), f"all {len(st2)} working-tree entries are untracked files under docs/")
    ok &= show("AURA_SEALED_DATABASE_URL" not in os.environ, "sealed database URL unset")
    return ok

def r6():
    print("R20-06: every earlier evidence checksum still verifies")
    n = bad = 0
    for s in sorted(EV.rglob("SHA256SUMS")):
        if RUN in s.parents: continue
        n += 1
        for line in s.read_text().splitlines():
            h, name = line.split(maxsplit=1); name = name.lstrip("*")
            if sha((s.parent / name).read_bytes()) != h: bad += 1; print("    FAIL", s.parent.relative_to(EV), name)
    return show(n > 0 and bad == 0, f"{n} SHA256SUMS files (RUN-01 G0 and G2, RUN-02 to RUN-05) verify; {bad} failures")

sys.exit(0 if {"R20-01": r1, "R20-02": r2, "R20-03": r3, "R20-04": r4, "R20-05": r5, "R20-06": r6}[AID]() else 1)
