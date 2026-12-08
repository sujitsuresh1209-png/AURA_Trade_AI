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

---

## RUN-20261208-03: Revision 17, D25 core approval recorded (`evidence/G0/RUN-20261208-03/`)

**Authority:** your message of 2026-12-08, "AURA Trade AI — Record D25 Approval and Complete Documentation Corrections". It covers documentation and read-only audits only. It is not G1 approval.

**Commit:** `ef8d87d` (no commit made).

**What changed:**
- design, register, I14 and I15 only, using `scripts/apply17.py` (all-or-nothing anchored edits);
- section 30 is `scripts/sec30.md`;
- the verbatim source is your message, `scripts/user_msg.txt`.

**Inputs preserved in the run folder:**
- `pre_edit/docs/` holds the Revision 16 copies:
  - design `1bc0f6c9…3f7`;
  - register `14aa1144…b27a`;
  - I14 `3bfed117…1a8`;
  - I15 `e7298eae…9e4`;
  - this register before this section, `7a7226a6…44d`.
- `scripts/` holds:
  - `apply17.py` `d0fe059e2f097386113741f9bb8df27ac0140d4dd47356526a3fa38f1af97550`;
  - `sec30.md` `829cf126252854a2c082591284d819174ed7c4b698b4e4118ae317419fa04a7b`;
  - `user_msg.txt` `5353eabf5c9d0b1d921f2a3a0b80fb77e0439cce1400101834329f1f74d50a2f`;
  - `g0_audit_v4.py` `eb98297f5c0c06e1317a21466276e90195beae080f2a292bba928278cddd2e2c`.
- `scripts/__pycache__/` is a byproduct of a syntax check (`py_compile`) of the audit script. It is not evidence. It was not deleted, because deleting files is outside this authorisation.
- `DOC-DIFF/log.txt` holds the complete unified diff of all four documents, plus line counts (log SHA-256 `db436f367d6d029cebf0428aaaf4b7ad7b82d921031f60c5990c77afc5bcc456`).

**Audit script v4.** Its changes from v3 are documented in its header. The G0-12 log still prints the "(v3)" label, because that function was not changed.

| ID | Requirement | Exit | Log SHA-256 | Status | Result |
|---|---|---|---|---|---|
| G0-12 | Document hashes (inspection baseline, not a freeze) | 0 | `7c764caded597023e281aa318333d1a9f2dbe0924287df6b3a95fa6e858125df` | **PASS** (recorded) | Design `d8707da30ae8f1ed6165bc3a97a3db5d351a19e539556d9fac4d28e0e9ea1f50`; register `ab3397f328f54a6794828798d227646dbb19fb0afd615b4aa319db865801ad42`; I14 `04cabf20a6f96cab4b59b826dd371eb10e549bf26030aea442b6d1d903f4690b`; I15 `54df801c870df47ed0dabfb572a3e05d4186f71bf2635f507de3d5e324362920` |
| G0-14 | Current documents = Revision 16 copies + exactly the declared edits | 0 | `72bfde4eecdf2ae2030a4542a0daec2c7ea77990cfd5ab32578b9d21ecba5b7b` | **PASS** | `apply17.py --dry-run` on `pre_edit/` reproduces all four SHA-256 values |
| G0-01 | Approvals recorded (now with D25); every other status unchanged | 0 | `78aaccccab2d287a2a6d522cf1420969c05d77c9b1fc0fdf608f2f58d63d6bec` | **PASS** (96 checks) | D25 row: approved scope, exclusions, preserved rules, earlier status kept. D25 approval sentence and scope items 1–10 verbatim. Of 32 status rows, 29 are byte-identical to Revision 16; D8 and D24 differ only by the declared annotation |
| G0-15 | D25 audit list (X/Y, BE, D21, D24/K = 5, no authority inferred, D25-DC1–DC6) | 0 | `1748d7e23ca3bd9aaa1db7ccb50d8a1062417d040c6066ce08f972b6177e80a0` | **PASS** (26 checks) | D18 block byte-identical; no added line calls X/Y approved; no active line calls BE exits approved; 17.7, 29.3, 3.3 and the D21, D21-RC, CA-X, D5 and D26 rows byte-identical; 29.2 differs only by its one annotation; D25-DC1–DC6 present |
| G0-16 | No active statement that D25 (core) is still pending | 0 | `f2b68fbc6f8dbcfa95146a19629951b7c304a015906caa9a29f5fd7e217505dc` | **PASS** | 0 active. One hit is in the register's Revision 5 change log (history) |
| G0-17 | Repository scope: documentation only | 0 | `cfc5cac75f5460abec95c4f4220a68c12be1addae59f45e87a5ddb833274fd86` | **PASS** | HEAD unchanged; `git diff HEAD` empty; nothing staged; all 150 working-tree entries are untracked files under `docs/`; sealed URL unset; no forward package |
| G0-02 | D11/D18/G4 block identical in both documents | 0 | `4bec5d8f2128c51d91e8cf1d34645272335215252e47102df3c6249d509a8446` | **PASS** | Identical; block SHA-256 `34595bb8…a5a5` unchanged |
| G0-03 | No superseded rule presented as active | 0 | `9f6988ddbdf27b17b94d31b8c6710cddca65480be24ebf2c304deeb060af03f7` | **PASS** | 0 unmarked active hits |
| G0-04 | 13 D18 parameters unapproved and inactive; no PRODUCTION profile | 0 | `677ebfc894957ff9206294a63bca3f4a2ef0bb445186a75722e461fc6ed795b4` | **PASS** | Unchanged (log identical to RUN-20261208-02) |
| G0-05 | DC1–DC13 (Revision 16) still present | 0 | `34ba582daadbc8b8f1327e9bfee8f76459d00b757ce699b53e101ae5ac1c067f` | **PASS** | 13 of 13 |
| G0-08 | CA-X row | 0 | `1f55f21e6da9a51a462a89b0b513eb97f61e1b389e4af8ea6805960e1b93320b` | **PASS** | The CA-X decision is still pending |
| G0-09 | I14 and I15 drafts | 0 | `94f567b455ecd7b0298bf5be881a45e7be8b176a684ddb8950ac7f9ed29bd385` | **PASS** (drafts) | I14's D23 parts are still PENDING; no signing procedure |
| G0-13 | D5/D24 consistency (8 checks) | 0 | `59a6b42bae80515622821aa464de4f893692ee76f053e18460d45d0426ae45d9` | **PASS** | All 8 checks pass (log identical to RUN-20261208-02) |
| G0-RV | Earlier evidence re-verified | 0 | `444cf719e1171031d4ced57b821a1b064038cad06ad5f94b252dabb6a807d80c` | **PASS** | 28 of 28 `SHA256SUMS` files verify (G0 RUN-01, G2 RUN-01, G0 RUN-02) |
| G0-10 | Every pending decision decided, deferred or given a fallback | — | — | **BLOCKED** | D25 core is now decided. Still awaiting: D22, D28, D10 refinement + F2, D11 R1–R4, D20, D23, D14, D16, D19, CA-X, the D21-RC entries, the leaver-exit kill-switch question, and the BE-close point (design 30.4) |
| G0-11 | Evidence-dependent items resolved or given a fallback | — | — | **BLOCKED** | D9 methodology (TB4), D25-BE (TB5), D28 calendar source (TB6), D12 |
| G0 frozen reference | Frozen design reference | — | — | **BLOCKED** | Needs your decision |

**Notes on the process:**
- Before evidence capture, the audits were dry-run. Dry runs are not evidence.
- The dry runs flagged two lines:
  - G0-15 a4: the "explicitly not approved" item in 30.5;
  - G0-15 b1: the register dependency note naming D25-BE.
- Both lines were already negative in context. They were reworded so that each says so on the line itself. The check was not weakened.
- A stale "D25 … pending" in the design 10 test plan (G2-MEM-07/08) was found by the G0-16 scan and annotated.
- All edits were re-applied from the pre-edit copies, so G0-14 reproduces them exactly.

---

## RUN-20261208-04: Revision 18, D25-DC1 evidence precedence approval recorded (`evidence/G0/RUN-20261208-04/`)

**Authority:** your message of 2026-12-08, "AURA Trade AI — Revision 18 authorisation: D25-DC1 documentation update only". It covers documentation only. It is not G1 approval.

**Commit:** `ef8d87d` (no commit made).

**What changed:** design, register and I15 only, using `scripts/apply18.py` (all-or-nothing anchored edits). The verbatim source is `scripts/user_msg.txt`. I14 is unchanged.

**Inputs preserved:**
- `pre_edit/docs/` holds the Revision 17 copies:
  - design `d8707da3…1f50`;
  - register `ab3397f3…ad42`;
  - I14 `04cabf20…690b`;
  - I15 `54df801c…2920`;
  - this register before this section, `78dc9657…f386`.
- `scripts/` holds:
  - `apply18.py`;
  - `r18_audit.py`, the focused audits R18-01 to R18-06;
  - `user_msg.txt`.
- `scripts/` also holds reference copies of the Revision 17 inputs: `apply17.py`, `sec30.md`, `g0_audit_v4.py` and `user_msg_r17.txt`. The regression audits ran from the RUN-20261208-03 copy of `g0_audit_v4.py`, not from this one.
- `DOC-DIFF/log.txt` holds the exact unified diff (log SHA-256 `1c7b6b0fed781edce29b50ad320e6e766197d26bdcde3a6ff222ba933a8c9f12`).

| ID | Requirement | Exit | Log SHA-256 | Status | Result |
|---|---|---|---|---|---|
| R18-01 | Current = Revision 17 + exactly the declared edits | 0 | `c9b99424d8612e7ba9789a77189fa67b7b1105fd04348632c15ecc9a6059cc5d` | **PASS** | Design `ef44ab6575cd244f060038ad02801176edbd74477f3b94f2ea087b474ab44037`; register `62288778c6ec5255fadda6bbec4330157089de386ac268d3f252f6722dc832df`; I15 `9c129b73c460492108d7360dde58c6f3e56c7a23b4fd43db6ed6656c4bd52524` reproduced; I14 byte-identical |
| R18-02 | Approval recorded verbatim with date; other rows unchanged | 0 | `55181931411538a33a58e0c0ec16835c13a2a7a8e3b77d35d242e68a14292477` | **PASS** | One new recorded row; the earlier rows are unchanged; 31 of 31 status rows other than D25 byte-identical; the D25 row = Revision 17 + one declared sentence |
| R18-03 | D25-DC1 marked approved; step wording unchanged; one order everywhere | 0 | `326f01339db9d37e838f7e514d6dbcd3a18e23f86c2da7a0d4cd635366ec6301` | **PASS** | The five 18.1 step lines are byte-identical; all 3 arrow sequences follow the approved order; test-plan and I15 references updated; identifier mapping not claimed as approved |
| R18-04 | X/Y, BE, the BE-close question, D21, D24, D5/D26, D29, D23/I14 preserved | 0 | `059b45de88c398d5912f459a40c0d02f8d4490c0e7890f161cf309ea9735035b` | **PASS** | D18 block identical; design 3.3, 17.3, 17.7, 26.2, 26.3, 29.2, 29.3, 30.4 and 30.5 identical; 9 register rows identical; added lines on D23/I14 all say pending or not yet entered |
| R18-05 | No stale "precedence proposed / pending / review" reference | 0 | `33e164e1222af44e7ed0044a536bc9a41731effa150188ffa0823b78632e8db1` | **PASS** | 0. Verbatim recorded-decision rows are excluded as history |
| R18-06 | Repository scope | 0 | `8d71dfb6a92590bd8de4a916c068604c8da99407d2493e2b1f5e1400967efc77` | **PASS** | HEAD unchanged; `git diff HEAD` empty; nothing staged; untracked `docs/` only; sealed URL unset |
| G0-02, G0-03, G0-04, G0-05, G0-13, G0-16 (v4 regression) | As in RUN-20261208-03 | 0 | `4bec5d8f…8446`, `9f6988dd…03f7`, `677ebfc8…95b4`, `34ba582d…067f`, `59a6b42b…45d9`, `b39f2b77…9ce7` | **PASS** | D18 identical; 0 unmarked hits; D18 unapproved; DC1–DC13 13/13; D5/D24 8/8; 0 stale D25-pending |
| G0-RV | Earlier evidence re-verified | 0 | `77bb50067ad5291b026c3f7b003b582de1e82ed712606a1bc4d27be089e8fb88` | **PASS** | 43 of 43 `SHA256SUMS` (RUN-01 G0 and G2, RUN-02, RUN-03) |

**Notes on the process:**
- The trial runs flagged three items. All were defects in the new audit script, not in the documents:
  - the register's D25 class list was read as a precedence claim;
  - the 30.5 section end-marker was wrong;
  - your verbatim Revision 17 quote was read as a stale reference.
- The script was fixed, and the fixes are visible in `r18_audit.py`. Trial runs are not evidence.
- `PYTHONDONTWRITEBYTECODE=1` was set, so no cache files were written.

---

## RUN-20261208-05: Revision 19, D25-DC1 conflict-classification split approval recorded (`evidence/G0/RUN-20261208-05/`)

**Authority:** your message of 2026-12-08, "AURA Trade AI — Revision 19: D25 conflict-classification approval". It covers documentation only. It is not G1 approval.

**Commit:** `ef8d87d` (no commit made).

**What changed:** design, register and I15 only, using `scripts/apply19.py` (`f5abe4059626cfe4f7431147a3f4b20993c4fdae0841d89b7308c9867219a2e8`; all-or-nothing anchored edits). The verbatim source is `scripts/user_msg.txt` (`a1cd956da78d46c1b625609646ecd68044a7c4acee89e4f981c61387e1b0f375`). I14 is unchanged.

**Inputs preserved:**
- `pre_edit/docs/` holds the Revision 18 copies:
  - design `ef44ab65…4037`;
  - register `62288778…32df`;
  - I14 `04cabf20…690b`;
  - I15 `9c129b73…2524`;
  - this register before this section, `ead2e5a3…458d`.
- `scripts/r19_audit.py` (`5931ee93babf96c958011df79cac1d92f392df2ba201207c5f2d73292af40060`) holds the focused audits R19-01 to R19-06, adapted from `r18_audit.py`.
- `DOC-DIFF/log.txt` holds the exact unified diff (log SHA-256 `fd490957554f381e09d5e1dea8841699f62c313b22b7af44648fd2c9b392884b`).

| ID | Requirement | Exit | Log SHA-256 | Status | Result |
|---|---|---|---|---|---|
| R19-01 | Current = Revision 18 + exactly the declared edits | 0 | `6d5b907c7699e1df5b20f413eb79fc014526ae2176e56f95df160a72b5564d31` | **PASS** | Design `d140eff83bde10012ff302cb4d27c1ee3701f23bd2840f8087c1d0272abdf3b9`; register `60f950a7aea0236a813aa54618d9a31711ebdb2593b0efc8cb2a695e8dc581c5`; I15 `985661d8c7769547f15fc2bca7e9db0037d5d07180309ebe1bec334bd7177106` reproduced; I14 byte-identical |
| R19-02 | Approval recorded verbatim with date; other rows unchanged | 0 | `51927b38eb309b5c40f1a9e42a82e1fbc7e70eb3ac34ad382b4e6aae9302543f` | **PASS** | One new recorded row; earlier rows unchanged; 31 of 31 status rows other than D25 byte-identical; the D25 row = Revision 18 + one declared sentence |
| R19-03 | Split marked approved; precedence and rule text unchanged; references consistent | 0 | `e7a5033762e64b0e812dba76c887e804ef09755a6817911bd1c5d49cf0341d38` | **PASS** | Step lines and conflict-rule text byte-identical; no-silent-resolution rule stated; 4 arrow sequences in the approved order; every stated split correct; test-plan, 19.1, 30.2 and I15 references updated |
| R19-04 | Preserved items (X/Y, BE, the BE-close question, D21, D24, D5/D26, D29, D23/I14, section 31) | 0 | `b53159d8a21cdefbdd7a75607f6f7f0448df5ac5d7b50dbacd98f58586c2d34b` | **PASS** | D18 block identical; design 3.3, 17.3, 17.7, 26.2, 26.3, 29.2, 29.3, 30.4, 30.5 and 31 identical; 9 register rows identical; added lines on D23/I14 all say pending or not yet entered |
| R19-05 | No stale "split proposed / pending / to confirm" reference | 0 | `363a315529385162a1dada024c60286c981c8d4f368ad61fcf03ec78d5e7c720` | **PASS** | 0 |
| R19-06 | Repository scope | 0 | `86fb7b03c863b51639596a55b0d890a11ec63c02b74fd6d262e0595dd57e0e00` | **PASS** | HEAD unchanged; `git diff HEAD` empty; nothing staged; untracked `docs/` only; sealed URL unset |
| G0-02, G0-03, G0-04, G0-05, G0-13, G0-16 (v4 regression, from the RUN-20261208-03 script) | As before | 0 | `4bec5d8f…8446`, `9f6988dd…03f7`, `677ebfc8…95b4`, `34ba582d…067f`, `59a6b42b…45d9`, `6c236992…9369` | **PASS** | D18 identical; 0 unmarked hits; D18 unapproved; DC1–DC13 13/13; D5/D24 8/8; 0 stale D25-pending |
| G0-RV | Earlier evidence re-verified | 0 | `f9f838206d35efe7a00a8bca41b9323984b89bab52bfb5afbc4e95e2f7a3d262` | **PASS** | 57 of 57 `SHA256SUMS` (RUN-01 G0 and G2, RUN-02, RUN-03, RUN-04) |

**Note on the process:**
- The trial run of R19-05 flagged the Revision 6 intro of design section 18 ("This section governs where it conflicts with…"). That line is not about the conflict split.
- The pattern was narrowed to conflict-split terms. The change is visible in `r19_audit.py`. Trial runs are not evidence.
- `PYTHONDONTWRITEBYTECODE=1` was set.
