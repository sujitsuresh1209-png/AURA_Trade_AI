# Phase 8: Test Evidence Register

**Authorisation:** your "LIMITED EXECUTION AUTHORISATION" of 2026-12-08, covering G0 read-only audits and G2 baseline tests only. It is **not** G1.

**Run:** `RUN-20261208-01`, at commit `ef8d87d0c4c059590bb7dc66cad21d99e5149c23` (branch `claude/funny-tesla-tho6av`).

**Status of this file and its evidence:** untracked and uncommitted.

## Rules applied

- Each executed item has its own folder, `evidence/<gate>/RUN-20261208-01/<ID>/`, holding:
  - `log.txt`: the complete, unmodified combined stdout and stderr;
  - `meta.json`: command, working directory, environment overrides, commit, working-tree state, UTC start and end, exit code;
  - `SHA256SUMS`;
  - `junit.xml` for pytest runs.
- A rerun gets a new folder (`-r2`). Original logs are never overwritten.
- `AURA_SEALED_DATABASE_URL` was removed from every run's environment (`meta.json` records `"sealed_url_set": false`).
- No sealed database, sealed file or sealed reference directory was accessed. The one test that reads a sealed file from disk when present (`tests/test_sealed.py::test_sealed_change_file_is_consistent_if_present`) was **deselected** in the working-tree runs. It is recorded as SKIPPED, not PASS.
- **Status values:**
  - PASS: the criterion was met by execution.
  - FAIL: the criterion was not met.
  - SKIPPED: not run, for a recorded reason.
  - BLOCKED: cannot run yet.

## Environment

| Item | Value |
|---|---|
| Host | Ephemeral cloud container (Linux 6.18). Not the persistent host |
| Python 3.13 | 3.13.18, `/usr/local/bin/python3`, with the existing editable install of `aura`. Freeze: `G2-REG-01-env-py313` |
| Python 3.12 | 3.12.3, fresh venv in the scratchpad (`g2/venv312`). Test dependencies from PyPI; `aura` imported via `PYTHONPATH=src`, with no install into the repository. Freeze and install log: `G2-REG-02-env-py312` |
| Clean clone | Fresh `git clone --no-local` of `origin`, checkout `ef8d87d`, fresh 3.13.18 venv, `pip install -e ".[dev,dl]"` (in the scratchpad). Freeze: `G2-CC-01-setup` |
| torch | 2.15.0 (PyPI build, CUDA libraries, run on CPU). **Deviation from CI:** CI installs the CPU wheel from `download.pytorch.org`, which this environment's network policy blocks (`403`) |
| PostgreSQL | 16, local temporary cluster `/var/tmp/aura-pgdata`, port 5433. Started for these runs; not a persistent host |
| Test databases | `aura_test` (3.13), `aura_cc_test` (3.12), `aura_clean_test` (clean clone). The tests drop and recreate their schema |
| Real data | `AURA_REAL_DATABASE_URL` = local `aura_real` (2023-01-02 to 2026-12-03), read-only tests; unset for the clean clone, as in CI |
| ruff | 0.16.9 (`/root/.local/bin/ruff`), not pinned in the project; run with `--no-cache` |

## G0: read-only audits (`evidence/G0/RUN-20261208-01/`)

The audit script was copied into the evidence folder (`g0_audit.py`; `g0_audit_v2.py` for the G0-04 rerun) and run with `python3 -I <script> <ID> .`.

| ID | Requirement | Start (UTC) | End (UTC) | Exit | Log SHA-256 | Status | Result |
|---|---|---|---|---|---|---|---|
| G0-01 | Every user approval is recorded correctly | 04:45:43 | 04:45:44 | 1 | `96b908f8f0150bf0769c587e48956ef5fd30934af677af32b369d111e0d8b5ba` | **FAIL** | 30 gaps. D4, D5, D26, D7, D8, D21, D24 and D27 are still PENDING in the register, with no verbatim record. D21's four clarifications, D24's six clarifications, D24 leaver rules 2–4, genesis seeding and the D8 L1/L2/L3 mapping are absent. D3, D6, D29-T/R, D1, D9, D10, D11, D13 and D17 match |
| G0-02 | The D11/D18/G4 block is identical in design 28.2 and register Part 4 | 04:45:44 | 04:45:44 | 0 | `cbd1f0ed6a347d71dcac203c8cb4672768fb622fefe596e2741907f819ae4add` | **PASS** | Byte-identical (2,312 characters; block SHA-256 `34595bb8…a5a5`); 13 D18 rows; one occurrence in each document |
| G0-03 | No superseded rule is presented as active | 04:45:44 | 04:45:44 | 1 | `38a1c03c81e789881c53163bee04e0b473d52aadff3fbb0ae64e2f5bf4395481` | **FAIL** | 26 heuristic hits, classified in `G0-03-review.md` (SHA-256 `6ce6a0cf7fbb6cfe07427a12a24c7c839fde854fdf504f7b8b7adc4c576f6459`) using `G0-03-context`. Two genuine: design 18.1 item 3 (`PREV_CL_PR`; DC5) and design §14 E16 (`PREV_CL_PR` fixed-band limits; new, DC13) |
| G0-03-context | Supporting context for G0-03 | 04:46:36 | 04:46:37 | 0 | `7d367cd6eac542652ca140b908801b463efefb3695bf37cb292cc6fcf12695fd` | (support) | Section and nearest supersession marker for each hit |
| G0-04 | All 13 D18 parameters unapproved and inactive; no PRODUCTION profile | 04:45:44 | 04:45:44 | 1 | `23a40df5b0d446d08fdba7e835b3108d5c5009f3ac60392d518b5aaa29dd4472` | FAIL (probe defect; superseded by r2) | The only gap was a filename match on `reference/costs/broker_profiles.csv` |
| G0-04-r2 | Same, with the corrected probe | 04:46:28 | 04:46:28 | 0 | `826d409b095733c54fdcaca3c205009b1425c5f64423af802a9c65549b4d378e` | **PASS** | **Root cause of run 1:** the probe's regex matched any filename containing "profile". The file is the Phase 2.1 brokerage-cost table, with no PRODUCTION, REHEARSAL or D18 tokens. Run 2 checks content. All 13 D18 items are NOT APPROVED and INACTIVE in both documents; no D18 value is stated as approved; no profile file; no `src/aura/forward`; no PRODUCTION token in src/, experiments/, pyproject.toml or .github/ |
| G0-05 | DC1–DC12 corrections completed | 04:45:44 | 04:45:44 | 1 | `2fecb9f0158b09db57346b880a87d67435779eeb2a4995099688fa0ad3b4dbdb` | **FAIL** (expected) | 0 of 12 done. Documentation edits were not authorised |
| G0-12 | Inspection-baseline hashes of the documents (not a freeze) | 04:45:43 | 04:45:43 | 0 | `848f402920a0b782afa996a6b573904c99d1c487cc6dc8aa793e0be9058b4dd8` | **PASS** (recorded) | Design `7cf89f9b46112181b6e7165714cb0fde46089d798c64109c09b0b62c572689c2` (279,030 bytes); register `f8d1fe7c54ab8352728b6428344ce8d8f60a04594076ffb26bbacc7b6ab9d5d5` (68,204 bytes); both untracked; HEAD `ef8d87d` |

**G0 items not run** (outside this authorisation, or blocked):

| ID | Status | Reason |
|---|---|---|
| G0-06 and G0-07 | Covered inside G0-01 | Found absent |
| G0-08 | BLOCKED | CA-X decision pending |
| G0-09 | BLOCKED | I14 and I15 not drafted; D23 pending |
| G0-10 | BLOCKED | 11 decisions pending |
| G0-11 | BLOCKED | Evidence or fallback decisions pending |

## G2: baseline repository tests (`evidence/G2/RUN-20261208-01/`)

| ID | Requirement | Command (abridged; full in `meta.json`) | Start (UTC) | End (UTC) | Exit | Log SHA-256 | Status | Result |
|---|---|---|---|---|---|---|---|---|
| G2-REG-01 | Existing suite on Python 3.13 | `python3 -m pytest -rA -p no:cacheprovider --junitxml=… tests/ --deselect tests/test_sealed.py::test_sealed_change_file_is_consistent_if_present` | 04:32:26 | 04:45:27 | 0 | `f887f5b539142b02a1c80141f99d6853151642406fd7b22e20343005d7ab33f0` | **PASS** | 450 passed, 3 skipped, 1 deselected (778 s). JUnit: 453 tests, 0 failures, 0 errors |
| G2-REG-02 | Existing suite on Python 3.12 | Same, with `venv312/bin/python`, `PYTHONPATH=src` and `aura_cc_test` | 04:42:38 | 04:52:41 | 0 | `6cad2d3fadb2421d82c1740cdd18d8437a859cbfe003f5b9e050cbf0ba6a451f` | **PASS** | 450 passed, 3 skipped, 1 deselected (600 s) |
| G2-LINT-01 | Ruff lint baseline | `ruff check --no-cache --statistics src tests`, then the full concise output | 04:42:52 | 04:42:52 | 1 | `fa75c97021db85ab0db08de42fb8807df15360dd845c1c7ba78bb8dad9d595f5` | **PASS** (at baseline) | 59 findings, all pre-existing. Ruff's exit code 1 means findings exist; the criterion is "equal to baseline, no new findings" |
| G2-LINT-01-compare | Comparison with the recorded baseline | Normalised (file, rule) diff against the earlier `lint_base.txt` | 04:43:14 | 04:43:14 | 0 | `486cc152a33991e3ddc030e341e841f7f61b22c5713f329623e96b27c6b2abe6` | **PASS** | Identical set: 59 = 59 |
| G2-CC-01 | Clean clone of the authorised commit | Fresh clone of `origin` at `ef8d87d`, fresh venv, `pip install -e ".[dev,dl]"`, `pytest -rA tests/` with `aura_clean_test`; real and sealed URLs unset | 04:48:10 | 04:50:06 | 0 | `823c34a27c0392129b52bb56e2251029f2e4e63e342a08c987596613b1060d23` | **PASS** | 404 passed, 50 skipped (114 s). No `data/`, `models/` or `.env` in the clone (`G2-CC-01-setup`, log `3faff050…1c85`) |
| G2-CI-01 | Current CI status (read-only) | `gh api repos/…/commits/ef8d87d…/check-runs` and `actions/runs?head_sha=…` | 04:42:52 | 04:42:54 | 0 | `c8306b0757b68ab49315b105afa490684e0b407deb0844e742f82344df4c2f82` | **PASS** (recorded) | Workflow "tests", run 47780925445, push on `claude/funny-tesla-tho6av`: completed / **success**, 2026-12-07 08:30:10–08:32:24 UTC. Python 3.12 job only |
| G2-ENG-01 | Engine, strategy and cost code unchanged (baseline) | `git diff --exit-code ef8d87d -- src/aura/backtesting src/aura/strategies src/aura/costs`, plus an untracked-file check | 04:42:52 | 04:42:52 | 0 | `ef531359d643af3356b9cdaa396edcbf6d1b7790951ac04c97a1dc194778e971` | **PASS** | No diff and no untracked files. Index-entry hash of the three trees: `04178f19…dbff` |

**Environment-capture runs:**

| Run | Exit | Log SHA-256 |
|---|---|---|
| `G2-REG-01-env-py313` | 0 | `f645b756…dd76` |
| `G2-REG-02-env-py312` | 0 | `29a81963…1e3c` |
| `G2-CC-01-setup` | 0 | `3faff050…1c85` |

### Skips and deselections

| Run | Test | Status | Reason |
|---|---|---|---|
| REG-01, REG-02 | `test_real_sealed.py` (3 tests) | SKIPPED | `AURA_SEALED_DATABASE_URL` deliberately unset; sealed data must not be accessed |
| REG-01, REG-02 | `test_sealed.py::test_sealed_change_file_is_consistent_if_present` | SKIPPED (deselected) | It reads `data/sealed/phase1_2019_2022/reference/nifty50_changes.csv` from disk when present. Deselected to keep the sealed data unread |
| CC-01 | 45 `realdata` tests (`test_real_backtest_gate`, `test_real_phase2`, `test_real_phase3`) | SKIPPED | No real database in a clean clone (as in CI) |
| CC-01 | `test_real_sealed.py` (3 + 1) | SKIPPED | Sealed URL unset; no sealed directory in the clone |
| CC-01 | The sealed-file test above | SKIPPED | File not present in the clone |

### G2 items blocked (not run)

| ID | Status | Reason |
|---|---|---|
| G2-CI-02 | BLOCKED | Needs G1, a CI workflow change and a push, and D16 |
| G2-ARCH-01 | BLOCKED | Needs G1. The existing architecture test did pass inside REG-01/02 |
| All Phase 8 feature tests (FE, CA, FL, MEM, PX, ACC, RC, INT, RD) | BLOCKED | Need G1 and the code, which doesn't exist yet. Many also wait on pending decisions |

## D24 leaver-exit rules: approved by you, not yet recorded

**Approved (2026-12-08):**
1. Timely announcement: sell at the open of the last member session.
2. Late announcement before the effective date: sell at the first feasible open after discovery.
3. Discovery after the effective date: record `MEMBERSHIP_LATE` and sell at the first feasible open after discovery.
4. Failed exit (missing price, band limit, liquidity): retry under the applicable exit rules until execution becomes feasible.

**Required documentation changes,** awaiting your authorisation: see the final report.

**Required tests (L1, after G1):**

| Test | Covers |
|---|---|
| G2-MEM-09 | Rule 1 |
| G2-MEM-10 | Rule 2 |
| G2-MEM-11 | Rule 3 |
| G2-MEM-12 | Rule 4: retry, not expired at K = 5 |

## Integrity of this register

- The per-run `SHA256SUMS` files cover each folder.
- The two Phase 8A documents were not modified; their hashes match G0-12.

---

# RUN-20261208-02: G0 audits re-run after Revision 16 documentation corrections

- **Authorisation:** your "G0 APPROVED DECISIONS RECORDING AND DOCUMENTATION CORRECTIONS" message of 2026-12-08. It covers documentation only and is **not G1**.
- **Location:** `evidence/G0/RUN-20261208-02/`. The RUN-20261208-01 evidence above is unchanged; its `SHA256SUMS` files re-verify.
- **Commit:** `ef8d87d` (no commit made).

**Inputs preserved in the run folder:**
- `pre_edit/` holds the documents before the edits: design `7cf89f9b…689c2` and register `f8d1fe7c…d5d5`. These are the G0-12 hashes of RUN-20261208-01.
- `scripts/` holds the edit script `apply16.py` with its two text inputs, and the audit script `g0_audit_v3.py`.
- `DOC-DIFF/log.txt` holds the complete unified diff of every change, including the two new procedure files (log SHA-256 `13196758c06f54db671a3b0c11e049e52f81d729dab322d76a90e60812271d81`).

**Audit script v3.** The changes from v1 and v2 are documented in the script header and are not silent:
- Struck-through `~~…~~` text counts as history, not active text.
- Probes check the recorded meaning, not v1's literal strings.
- G0-01 checks that every decision outside the approval set is byte-identical to the pre-edit register.
- G0-03 carries forward the manual G0-03 review by line-content hash.
- New checks: G0-08, G0-09 and G0-13.

| ID | Requirement | Exit | Log SHA-256 | Status | Result |
|---|---|---|---|---|---|
| G0-12 | Document hashes (inspection baseline, not a freeze) | 0 | `aa4af0f76973463d97dd11b75563b3e2b59a5d3d7f1bcbc89eb4eac0ab649da6` | **PASS** (recorded) | Design `1bc0f6c99aef102559a610ccd79dd21f5f18597b92b699a79ae5ec6185c153f7`; register `14aa11440faa66c78ee75a7fd88b9fe14a6c25971239b347e4da9c6f0af3b27a`; I14 `3bfed1178ef519f278f603149ad3a99af8bebe1de055a9744a15614be5f791a8`; I15 `e7298eae2cf795587638e9103705c698e692b25cf08c97a5142cde4c953829e4` |
| G0-01 | Approvals recorded with scope; every other status unchanged | 0 | `38aee80e2ff39db3c815a5288f964771d658f2f3d8b761e63a3b46bed0db2a23` | **PASS** | D4, D5, D26, D7, D8, D21, D24 and D27 recorded as approved, with scope, dependencies and earlier status kept; CA-X and D21-RC rows PENDING; verbatim rows present; 22 other status rows byte-identical to pre-edit; all 9 earlier recorded rows preserved |
| G0-02 | D11/D18/G4 block identical in both documents | 0 | `4bec5d8f2128c51d91e8cf1d34645272335215252e47102df3c6249d509a8446` | **PASS** | Identical (block SHA-256 `34595bb8…a5a5`, unchanged) |
| G0-03 | No superseded rule presented as active | 0 | `ae541b44db8f60914d78fa6c9d1b3f601ec3f6533b1a9c233257573ee0482af7` | **PASS** | 0 unmarked active hits. 18.1 item 3 and §14 E16 are corrected. The T13 "T1–T12" dependency was rewritten after a dry run of this probe flagged it |
| G0-04 | 13 D18 parameters unapproved and inactive; no PRODUCTION profile | 0 | `677ebfc894957ff9206294a63bca3f4a2ef0bb445186a75722e461fc6ed795b4` | **PASS** | Unchanged |
| G0-05 | DC1–DC13 written into the documents | 0 | `34ba582daadbc8b8f1327e9bfee8f76459d00b757ce699b53e101ae5ac1c067f` | **PASS** | 13 of 13. `pyproject.toml` and `.github/` unchanged |
| G0-08 | CA-X register row with its covered and separate parts | 0 | `1f55f21e6da9a51a462a89b0b513eb97f61e1b389e4af8ea6805960e1b93320b` | **PASS** | Row exists. The CA-X **decision** remains pending (G0-10) |
| G0-09 | I14 and I15 drafted | 0 | `94f567b455ecd7b0298bf5be881a45e7be8b176a684ddb8950ac7f9ed29bd385` | **PASS** (drafts) | Not yet reviewed by you. I14's D23 parts are PENDING |
| G0-13 | D5/D24 consistency (8 checks) | 0 | `59a6b42bae80515622821aa464de4f893692ee76f053e18460d45d0426ae45d9` | **PASS** | All 8 checks pass |
| G0-10 | Every pending decision decided, deferred or given a fallback | — | — | **BLOCKED** | Awaiting your decisions: D25, D22, D28, D10 refinement + F2, D11 R1–R4, D20, D23, D14, D16, D19, CA-X, D21-RC entries, and the leaver-exit kill-switch question |
| G0-11 | Evidence-dependent items resolved or given a fallback | — | — | **BLOCKED** | D9 methodology (TB4), D25-BE (TB5), D28 calendar source (TB6), D12 |
| G0 frozen reference | Frozen design reference | — | — | **BLOCKED** | Needs your decision (hashes are recorded, but nothing is frozen or committed) |

**Note on the process.** The audits were dry-run before evidence capture. The only finding (G0-03, the T13 dependency cell) was corrected in the documents first. Dry runs are not evidence. The executed results are the runs listed above.
