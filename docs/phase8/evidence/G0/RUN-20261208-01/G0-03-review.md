# G0-03 review: classification of the 26 hits the automated probe left unmarked

- **Inputs:** `G0-03/log.txt`, the automated probe (exit 1, 26 unmarked hits), and `G0-03-context/log.txt`, which gives each line with its section and the nearest supersession marker.
- **Documents:** design SHA-256 `7cf89f9b…689c2` (G0-12).
- **Method:** I read each line in its section. The probe's keyword heuristic can't tell a historical or analysis line from an active rule, so each hit is classified by hand below. No document was changed.

| Line (design) | Classification | Reason |
|---|---|---|
| 325 | Historical evidence | §1.13 inspection findings: describes what the PR bundle contains |
| 510 | Covered by a section banner | §4.1, under the banner at 505 ("post-session row is … audit only") |
| 517, 525, 526, 528 | Covered by a section banner | §4.2, under the banner at 514 ("rules 1–4 … are superseded") |
| 559 | Covered by a section banner | §4.3, under the banner at 556 ("the three lines below are replaced") |
| 1123 | Active and correct | T5 *failure* row: forbids any use of `bh` for a fill |
| 2199, 2202 | Historical analysis | §22.3 D29 investigation: assesses the old rules as look-ahead |
| 2223 | Active and correct | §22.3 item e: forbids `bh` in the fill decision |
| 2297, 2357 | Evidence / cross-check | §23.2: `PREV_CL_PR` as the base price in the recomputation, which D29-R keeps as a cross-check only |
| 2994 | Supersession list | §26.3 "Superseded wording (kept, marked)" |
| 3042, 3050–3053, 3055 | Correction log | §27 TB8 correction table: lists what was marked |
| **1620** | **ACTIVE AND SUPERSEDED: FAIL** | §18.1 (D25) full-exit evidence, item 3: "Band evidence (section 4) using the row's official `PREV_CL_PR`". Unmarked, and contradicts D29-T/D29-R. This is correction **DC5** |
| **1283** | **ACTIVE AND SUPERSEDED: FAIL (new finding)** | §14 row E16: "Fixed-band limits use NSE's `PREV_CL_PR`". D29-R takes limits from `PricRg` (26.3), with `PREV_CL_PR` only in the cross-check. E3 in the same table is marked withdrawn; E16 isn't. Proposed correction **DC13** |
| 1208 | Scope wording, not a band rule | T13 "Dependencies T1–T12" next to "CI green on 3.12". Already covered by **DC7** (scope) and **DC9** (CI versions) |

**Result:** G0-03 **FAIL**. Two superseded rules are still presented as active: design 18.1 item 3 and design §14 E16. Correcting them needs your separate authorisation for documentation edits.
