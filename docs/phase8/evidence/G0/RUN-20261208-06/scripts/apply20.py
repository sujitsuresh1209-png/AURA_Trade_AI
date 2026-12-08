#!/usr/bin/env python3
"""Revision 20: correct exactly two abbreviated hashes in TEST_EVIDENCE_REGISTER.md.
All-or-nothing: each old string must occur exactly once, on the stated line, or nothing is written.
Usage: apply20.py <docs_dir> [--dry-run]"""
import sys, hashlib, pathlib
p = pathlib.Path(sys.argv[1]) / "phase8" / "TEST_EVIDENCE_REGISTER.md"
dry = "--dry-run" in sys.argv
EDITS = [(179, "14aa1144…f6a", "14aa1144…b27a"),
         (281, "ead2e5a3…25ef", "ead2e5a3…458d")]
text = p.read_text(encoding="utf-8")
lines = text.split("\n")
for ln, old, new in EDITS:
    assert text.count(old) == 1, f"{old!r} occurs {text.count(old)} times"
    assert lines[ln - 1].count(old) == 1, f"{old!r} not on line {ln}"
    lines[ln - 1] = lines[ln - 1].replace(old, new)
out = "\n".join(lines)
print("TEST_EVIDENCE_REGISTER.md edits:", len(EDITS), "sha256:", hashlib.sha256(out.encode()).hexdigest(), "lines:", out.count("\n"))
if dry:
    print("DRY RUN OK")
else:
    p.write_text(out, encoding="utf-8"); print("WRITTEN")
