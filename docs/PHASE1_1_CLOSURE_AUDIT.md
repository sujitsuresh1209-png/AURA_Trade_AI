# Phase 1.1 Closure Audit: 2019–2022 Sealed Historical Extension

**Scope:** an audit-only review of the 2019–2022 extension.
- Data and sealed manifest: commit `77018d5`.
- Report: commit `c23069b`.
- Original report: [PHASE1_HISTORICAL_EXTENSION_2019_2022.md](PHASE1_HISTORICAL_EXTENSION_2019_2022.md).
- Companion protocol design: [PHASE3_FUTURE_EVALUATION_PROTOCOL.md](PHASE3_FUTURE_EVALUATION_PROTOCOL.md).

> **No model evaluation was performed.**
>
> This audit did not:
> - run a model, backtest, prediction, strategy evaluation or tuning step on 2019–2022;
> - compute any return, ranking or profitability figure from the period;
> - open, unseal or modify the sealed data, the sealed database or the manifest.
>
> Every check reads metadata only: dates, symbols, membership, corporate-action records, issue labels and gate outcomes. No price level or return appears in this document or in the committed window list.

**Closure verdict: the CONDITIONAL PASS stands.**

The two conditions are now fully explained:
1. **Quality run.** All 188 quality errors are accounted for. None is a data error affecting the 59-security NIFTY 50 universe.
2. **Blocked events.** The eight blocked corporate actions are documented. They remain blocked by policy, and so does the full-range adjusted access they prevent.

The dataset remains **sealed**.

---

## 1. The 188 quality errors (condition A)

Quality run 2 (`audit/data_quality_20261207_071534.md`) reports **FAILED: 188 errors**. All 188 come from one check, `probable_unrecorded_action`. That check flags a close more than 40% below the reference close (NSE's previous close, or the last traded close) with no recorded split, bonus, consolidation, rights issue or demerger within 7 days.

I investigated every error against:
- the NSE Bc files;
- the corporate-actions export;
- the NSE announcement files (`An*.txt` in the PR bundles);
- the ETF NAV file;
- the membership tables.

| Group | Errors | Securities | Scope | Finding |
|---|---|---|---|---|
| YESBANK 2020-03-06 | 1 | 1 | **NIFTY 50 member on that date** | Genuine market event: RBI moratorium and board supersession (section 2) |
| One-tick moves at the price floor | 171 | 9 (VISESHINFO 65, UVSL 39, RAJRAYON 27, MVL 13, KSERASERA 13, ATNINTER 9, BLUECHIP 3, NAKODA 1, WINSOME 1) | Outside universe | Every case is the same one-tick fall at the bottom of the price grid (from the second price step to the first, tick Rs 0.05), in illiquid BE/BZ/EQ stocks. These are real trades: no share-count event can be inferred from a one-tick change. |
| ETF unit splits and issuances recorded in a form the parser cannot apply | 11 | AXISGOLD, AXISNIFTY, HDFCMFGETF, HDFCNIFETF, HDFCSENETF, GOLDSHARE, UTINEXT50, BSLGOLDETF, QGOLDHALF, SETFGOLD, ICICIMOM30 | Outside universe | NSE Bc **does** record each one on the same date, e.g. `FVSPLTFRM RS 100 TO RE 1`, `ADD ISSUANCE 9:1`. The text is stored as `other` or `split`, needs_review, with no usable ratio. These are recorded but unapplied corporate actions, not missing data. |
| Schemes of arrangement | 2 | KPIT (2019-01-24), IIFL (2019-05-30) | Outside universe | Bc records `SCHEME OF ARRANGEMENT` on the same date, stored as `other`/needs_review (demerger-type schemes). |
| Unexplained | 3 | JETAIRWAYS (2019-06-18), EBANK (2020-03-27), PVP (2021-07-22) | Outside universe | No share-count record. EBANK traded for the first time in 43 days, and that close is consistent with the NAV the AMC published for those dates (`etf270320.csv`, An files). PVP resumed trading after 632 days, under an NSE/BSE resumption order (An220721). JETAIRWAYS has only a "change in directors" announcement that day. **Left as errors:** the sources do not prove the absence of an action. |

**Do any of these affect the 59-security NIFTY 50 dataset?**
- **No data error affects it.** Only one of the 188 errors (YESBANK) involves any of the 59 securities on any date, and it is a genuine market event.
- None of the other 187 symbols was a NIFTY 50 member at any time in 2019–2022. This was checked against the daily membership table, not assumed.
- The universe-related warnings are the 106 needs_review events, 32 extreme moves, 5 source conflicts and 1 ISIN change reported in the original report. The classifier below reproduces each of those counts exactly.

Nothing was deleted, suppressed or re-graded. The raw quality verdict is still **FAILED, 188 errors.**

## 2. YESBANK 2020-03-06: why this is a market event, not a data error

| Test | Evidence | Result |
|---|---|---|
| Official announcement | NSE announcement file `An060320.txt` (PR bundle `PR060320.zip`): *"Supersession of the Board of Directors & Appointment of Administrator by Reserve Bank of India and Yes Bank Limited placed under Moratorium (Intimation under Regulation 30 of SEBI LODR)"* | A material adverse event, announced before the session |
| Share-count action | No split, bonus, consolidation, rights or demerger for YESBANK in the Bc files or the export within ±60 days | None exists that could explain the drop |
| Exchange adjustment | The exchange-adjustment check (NSE's PREVCLOSE differing from the prior close) raised nothing for YESBANK | NSE did not treat it as a capital event |
| Price path | Extreme-move warnings on 2020-03-05, 03-06, 03-09, 03-11, 03-16 and 03-17 | A multi-day repricing episode, not a single share-count step that would leave a stable ratio |
| ISIN change 2020-03-16 | INE528G01027 → INE528G01035 under the RBI reconstruction scheme. No share-count action recorded; same `security_id`. | Ten days later and outside the 7-day search window. It does not explain 03-06. |
| Membership | Member until 2020-03-18; removed effective 2020-03-19 (`ind_prs16032020.pdf`) | In universe on the day |

**Conclusion.** This is a genuine market repricing. It must stay **unadjusted** (adjusting it would invent a split) and **not** be listed as a discontinuity, which matches the Phase 1 policy. It is now recorded as a sourced annotation in `reference/genuine_market_events.csv`. The quality error itself remains in the run.

## 3. Quality-checker change: classification by scope and nature

**Justification.** A single FAILED verdict mixes four different things:
- errors that could corrupt the NIFTY 50 universe;
- errors in unrelated securities;
- genuine market moves;
- recorded-but-unapplicable corporate actions.

Reviewers had to separate these by hand, which is how a real in-universe error could be overlooked.

**Change.** `src/aura/data/quality_scope.py` and the CLI command `aura check quality-scope`. This is a classification layer added on top of the existing checks. **The checks, severities, thresholds and the raw verdict are unchanged.**

| Label | Values |
|---|---|
| scope | `member_on_date`, `universe_security_other_date` (e.g. before inclusion: matters for feature lookbacks), `outside_universe`, `market_wide` |
| nature | `data_quality` (unexplained, the default); `unresolved_corporate_action` (a corporate-action review check, or a share-count/other action recorded within 7 days that cannot be applied); `minimum_tick_move`; `genuine_market_event` (**only** through a sourced annotation); `informational` |

**Safeguards that preserve detection of genuine unrecorded actions:**
1. Nothing is removed and no severity changes. The raw result stays FAILED whenever any error exists.
2. A genuine market event is never inferred. It must be annotated per (symbol, date, check), with a non-empty source and reason.
3. Only price-move checks (`probable_unrecorded_action`, `extreme_move`) can be annotated. Structural errors such as duplicates or OHLC failures cannot.
4. A recorded share-count action near the date outranks an annotation. The issue is classified as an unresolved corporate action, and the conflict is reported.
5. An annotation inside the run's range that matches no issue is reported as stale. Both stale and conflicting annotations make the universe result NOT CLEAN.
6. The **universe result** is CLEAN only if no error on the index's securities remains, other than annotated market events. `minimum_tick_move` and `unresolved_corporate_action` **never** clear an error on an index security.
7. Dividends under review do not count as an "explaining" recorded action.

**Result on sealed run 2** (read-only; output in `reports/phase1_1/`, gitignored because the issue details quote prices):

| Errors by nature | Count | Scope |
|---|---|---|
| minimum_tick_move | 171 | outside_universe |
| unresolved_corporate_action | 13 | outside_universe |
| data_quality (unexplained) | 3 | outside_universe |
| genuine_market_event (annotated) | 1 | member_on_date (YESBANK) |

**Raw result: FAILED (188).** **Universe result: CLEAN** (1 error on index securities, annotated; 0 blocking; no annotation problems).

The same command on the accepted database's latest run (run 36: 2 errors, both outside the universe) gives FAILED raw and CLEAN for the universe. The annotation file does not affect 2023–2026 runs.

**Tests:** `tests/test_quality_scope.py`, 17 synthetic tests. They cover:
- scope labels;
- nothing removed and the raw verdict unchanged;
- an annotation clears only its own issue;
- **a genuine unrecorded 2:1 split in the universe stays `data_quality` and blocking**;
- tick-move boundaries (only 0.10 → 0.05; not 0.15 → 0.05, 0.20 → 0.10 or 2 → 1);
- a tick move on an index security still blocks;
- a recorded unapplicable action is classified as unresolved, while under-review dividends and actions more than 7 days away are not;
- an annotation conflicting with a recorded action is refused;
- stale annotations are reported (in range) or ignored (out of range);
- corporate-action checks are classified as unresolved;
- annotation file validation (non-annotatable check, missing source, duplicates, missing columns);
- the committed annotation file is valid and sourced;
- end to end with the real `check_unexplained_price_jumps` output format.

## 4. The eight blocked corporate actions (condition B)

No ratio, issue price, value or reschedule was assumed. Nothing below was applied: these are findings for a possible future data-maintenance step that needs its own approval (section 8).

| # | Event | Available information (source) | Missing information | Why it stays blocked | Effect on access |
|---|---|---|---|---|---|
| 1 | **BHARTIARTL rights, ex 2019-04-23** (record 2019-04-24, first listed 2019-04-12) | Ratio 19:67, premium Rs 215 (Bc `RIGHTS 19:67@PRM RS 215`; export *"Rights 19:67 @ Premium Rs 215 Per Share"*, matched). Record-date notice and "Synopsis of proposed Rights Issue" (An110419, An150419). | Issue price, which needs the **face value** (not present in any ingested source for 2019; MCAP starts in 2024). Payment structure (fully or partly paid). | Phase 1 policy: a rights adjustment (TERP) needs a verified issue price. A ratio plus premium alone is not enough, and inferring the face value would be an assumption. | Split and total: no window may span 2019-04-23. Breaks split-1/split-2 and total-1/total-2. |
| 2 | **BHARTIARTL rights, ex 2021-09-27** (record 2021-09-28) | Ratio 1:14, premium Rs 530 (Bc and export, matched). Record-date notice (An230921). Rights entitlements `AIRTEL-RE` traded 2021-10-05..2021-10-14 (series BE). | Face value, hence the issue price. The partly-paid structure and the call schedule are not stated in any ingested text. | As event 1. A partly-paid structure has no verified adjustment method in Phase 1. | Split and total: breaks split-5/split-6 and total-7/total-8. |
| 3 | **RELIANCE rights, ex 2020-05-13** (record 2020-05-14) | Ratio 1:15; **issue price Rs 1,257** (An040520, board decision 2020-04-30); export premium Rs 1,247, consistent with face value Rs 10; Bc says `PARTLY PAID`. Partly-paid shares traded as `RELIANCEPP` (series E1) in the raw bhavcopies; that series is not ingested. | A verified adjustment factor for a **partly-paid** rights issue: what the ex-date price adjustment should be when only part of the issue price is payable on application. No official factor (e.g. an index-provider adjustment) has been ingested. | Using the standard TERP with the full issue price, or with the first instalment, would be a methodological assumption the policy forbids. | Split and total: breaks split-3/split-4 and total-4/total-5. |
| 4 | **BRITANNIA bonus debentures, ex 2019-08-22** (record 2019-08-23) | 1 debenture per 1 share held, under a scheme of arrangement (export *"Bonus - 1 Debenture For 1 Equity Share Held"*; Bc `SCH OF AGMT- BONUS DEBT1:`). Coupon 8% p.a. (An090819). | Face value or fair value of the debenture, from the scheme document (not ingested). The equity share count does **not** change. | Parsed as type `bonus`, needs_review, so it blocks as a share-count event. Applying it as a 1:1 bonus would **wrongly halve** the price history. Its true effect is a value distribution, which is unquantified. | Split and total: breaks split-2/split-3 and total-2/total-3. |
| 5 | **BRITANNIA bonus debentures, ex 2021-05-25** (record 2021-05-27) | 1:1 unsecured, non-convertible, redeemable debentures plus a Rs 12.50 dividend under the scheme. The dividend is parsed and matched in both sources. NCLT approval (An110521); record date (An180521); "Details on the issue of Bonus Debentures" (An240521, attachment not ingested). | The debenture value, as for event 4. | As event 4. | Split and total: breaks split-4/split-5 and total-6/total-7. |
| 6 | **NTPC interim dividend, ex 2020-02-14** (record 2020-02-17) | Bc listed "INTERIM DIVIDEND" with no amount from 2020-01-29, and stopped listing it after 2020-02-07. **An100220: the board meeting of 2020-02-07 "has not considered the payment of interim dividend".** The interim dividend actually paid was Rs 0.50, ex 2020-03-26, which is parsed and applied. | Nothing material: the official source says this dividend **did not happen**. | The listing has no amount and is marked needs_review (withdrawn listing). Policy does not drop a recorded event without an approved data change, even when the evidence says it was cancelled. | Total-return only: breaks total-3/total-4. Split mode is unaffected. |
| 7 | **NESTLEIND dividend Rs 61, ex 2020-05-14** | Bc listed it from 2020-03-27 to 2020-04-09 (book closure 18–19 May). It then disappeared, and was **relisted from 2020-05-29 with ex-date 2020-06-11** (book closure 13–19 June) for the same Rs 61. The 2020-06-11 event is parsed and applied. The export has no row for either date. | An official notice of the change of record date (e.g. a postponed AGM). No Nestlé announcement exists in the ingested An files. | The Bc history strongly suggests a re-dated listing. Without an official notice the earlier listing remains needs_review (the reconciler did not supersede it because the purpose text differs: `PR SH` vs `PER SH`). | Total-return only: breaks total-5/total-6. |
| 8 | **NESTLEIND dividend Rs 65, ex 2022-04-07** | Bc listed it from 2022-03-07; **relisted from 2022-03-15 with ex 2022-04-21**. From 2022-04-20 it appears combined as `INTDIV-RS 25/DIV-RS 65` (Rs 90, ex 2022-04-21, parsed and applied). The export has no row. | Official confirmation that the 2022-04-07 listing was re-dated. | As event 7. | Total-return only: breaks total-8/total-9. |

**Assessment.** Events 1–5 genuinely need missing information:
- a face value or issue price;
- a partly-paid adjustment method;
- a debenture valuation.

The restrictions are correct, and they are what prevents invented adjustments.

Events 6–8 are probably **non-events**: a cancelled dividend and two re-dated listings whose real ex-dates are already applied. They block only total-return access. They could be resolved in a separate, approved data-maintenance step:
- event 6 on the strength of An100220;
- events 7–8 once an official record-date notice is obtained.

Resolving them would merge total-return windows (total-3 with total-4; total-5 with total-6; total-8 with total-9), but would not change the split-mode windows. This audit does **not** make that change.

## 5. Evaluation windows (condition C)

The machine-readable list is [`docs/phase1_1/evaluation_windows_2019_2022.json`](phase1_1/evaluation_windows_2019_2022.json). For each window it gives:
- the dates and adjustment basis;
- the session count;
- every eligible symbol;
- membership changes inside the window;
- the bounding (excluded) events;
- the needs_review events inside the window that do not restrict it;
- the remaining restrictions;
- the gate results.

**Independent verification** (read-only connection to the sealed store; no prices read or returned):
- The existing backtest gate `check_universe` was run on each window **on its own**, covering membership, price coverage, listed discontinuities and verified adjustments for that mode. **15 of 15 PASS.**
- Each window is **maximal**: extending it by one session in either direction is refused by the gate. The exceptions are the dataset edges, 2019-01-01 and 2022-12-30.
- The full range 2019-01-01..2022-12-30 is **refused** in both modes (`UnverifiedAdjustmentError`).
- For every window, **sealed price access is refused** (`guard_price_access`). The windows are not open for use.

| Window | Basis | Start | End | Sessions | Securities | Excluded (bounding) events | Membership changes inside |
|---|---|---|---|---|---|---|---|
| split-1 | split | 2019-01-01 | 2019-04-22 | 76 | 51 | BHARTIARTL rights 2019-04-23 | 2019-03-29 HINDPETRO→BRITANNIA |
| split-2 | split | 2019-04-23 | 2019-08-21 | 82 | 50 | BHARTIARTL rights 2019-04-23 (start); BRITANNIA debentures 2019-08-22 | — |
| split-3 | split | 2019-08-22 | 2020-05-12 | 176 | 52 | BRITANNIA debentures 2019-08-22 (start); RELIANCE rights 2020-05-13 | 2019-09-27 IBULHSGFIN→NESTLEIND; 2020-03-19 YESBANK→SHREECEM |
| split-4 | split | 2020-05-13 | 2021-05-24 | 258 | 54 | RELIANCE rights 2020-05-13 (start); BRITANNIA debentures 2021-05-25 | 2020-07-31 VEDL→HDFCLIFE; 2020-09-25 INFRATEL, ZEEL→DIVISLAB, SBILIFE; 2021-03-31 GAIL→TATACONSUM |
| split-5 | split | 2021-05-25 | 2021-09-24 | 86 | 50 | BRITANNIA debentures 2021-05-25 (start); BHARTIARTL rights 2021-09-27 | — |
| split-6 | split | 2021-09-27 | 2022-12-30 | 315 | 52 | BHARTIARTL rights 2021-09-27 (start) | 2022-03-31 IOC→APOLLOHOSP; 2022-09-30 SHREECEM→ADANIENT |
| total-1 | total | 2019-01-01 | 2019-04-22 | 76 | 51 | BHARTIARTL rights 2019-04-23 | 2019-03-29 |
| total-2 | total | 2019-04-23 | 2019-08-21 | 82 | 50 | BHARTIARTL rights (start); BRITANNIA debentures 2019-08-22 | — |
| total-3 | total | 2019-08-22 | 2020-02-13 | 120 | 51 | BRITANNIA debentures (start); NTPC dividend 2020-02-14 | 2019-09-27 |
| total-4 | total | 2020-02-14 | 2020-05-12 | 56 | 51 | NTPC dividend (start); RELIANCE rights 2020-05-13 | 2020-03-19 |
| total-5 | total | 2020-05-13 | 2020-05-13 | **1** | 50 | RELIANCE rights (start); NESTLEIND dividend 2020-05-14 | — |
| total-6 | total | 2020-05-14 | 2021-05-24 | 257 | 54 | NESTLEIND dividend (start); BRITANNIA debentures 2021-05-25 | 2020-07-31; 2020-09-25; 2021-03-31 |
| total-7 | total | 2021-05-25 | 2021-09-24 | 86 | 50 | BRITANNIA debentures (start); BHARTIARTL rights 2021-09-27 | — |
| total-8 | total | 2021-09-27 | 2022-04-06 | 132 | 51 | BHARTIARTL rights (start); NESTLEIND dividend 2022-04-07 | 2022-03-31 |
| total-9 | total | 2022-04-07 | 2022-12-30 | 183 | 51 | NESTLEIND dividend 2022-04-07 (start) | 2022-09-30 |

"(start)" means the window begins on that event's ex-date, so it does not span the event.

**Remaining restrictions:**
1. **Seal.** Every window stays inaccessible until a protocol is approved.
2. **Split windows** carry no total-return adjustment, so cash dividends are not adjusted.
3. **total-5 is a single session**, unusable for any holding period or feature lookback.
4. **Lookback.** Windows are adjustment-consistent only within their bounds. A model whose features look back N sessions loses the first N sessions of each window, unless it uses data from before the window start, which would span the bounding event and is not permitted.
5. **YESBANK** (a member until 2020-03-18) has an unadjusted genuine repricing inside split-3 and total-4. It is correct data, but any future evaluation must treat it as a real move.
6. The needs_review events inside windows do not restrict the window, but are listed per window for transparency: mostly dividends in split mode, plus share-count items of non-restricting status.

## 6. Sealed-holdout integrity

| Requirement | Check performed | Result |
|---|---|---|
| Not accessed by model evaluation | No model, backtest or prediction command was run in this audit. The sealed DB holds only Phase 1 data tables (no experiment or result tables). The only files under `reports/` and `models/` newer than the seal are this audit's classification outputs (`reports/phase1_1/`). | **PASS** |
| Phase 2/3 configurations cannot reach sealed dates | `experiments/phase2.toml` and `phase3.toml` load unchanged (only 2023–2026 dates). Variants with sealed dates are refused by the accepted-range whitelist (`load`, `load_phase3`), and `ACCEPTED_RANGES` has no overlap with the sealed period (`test_ordinary_configurations_reject_sealed_ranges`). On `aura_real`, `get_prices` for 2020, `load_backtest_data` for 2021, and a range straddling 2022/2023 are all **refused** (`SealedDataError`). | **PASS** |
| No hidden flag or ordinary configuration can bypass the seal | `APPROVED_EVALUATION_PROTOCOLS == {}` (asserted by a test). The only environment variable `aura.sealed` reads is `AURA_REFERENCE_DIR`, and it can only **add** a refusal. No code outside tests assigns to the protocol table (the one `monkeypatch` is inside `tests/test_sealed.py`). Opening access requires a code change. | **PASS** |
| Separate database and folder isolated | `aura_sealed_2019_2022` carries the `sealed_dataset` marker (phase1_2019_2022, 2019-01-01..2022-12-31). `aura_real` has no marker and **0** price rows before 2023. The sealed reference directory carries `SEALED_REFERENCE`. No audit output was written into the sealed folder (that would also break manifest verification). | **PASS** |
| SHA-256 manifest intact | `aura sealed verify` reports *manifest intact*. `manifest.json.sha256` = `a6f0c4278fd8a326269aba9a5b29b037728c065cc6e34cafdfe17c73090a4624`, unchanged. | **PASS** |
| Original 2023–2026 database unchanged | Fingerprint (row counts of every table, the eod date range, and an MD5 over date/symbol/series/close of every raw price row, kept only in the session scratchpad) taken before and after the audit: **identical**. `eod_prices_raw` has 2,271,647 rows, 2023-01-02..2026-12-03. | **PASS** |
| Sealed database unchanged by the audit | Same fingerprint method on the sealed DB, before and after: **identical**. All audit connections were read-only. | **PASS** |

**Tests run.** Restricted to access-restriction and data-integrity suites, as instructed:

| Suite | Result |
|---|---|
| `test_sealed.py`, `test_quality_scope.py`, `test_backtest_gate_architecture.py`, `test_validation_and_calendar.py`, `test_membership.py`, `test_discontinuities.py`, `test_event_verification.py` | **97 passed** |
| `test_real_sealed.py` (realdata, sealed store: marker, refusal, period bounds, duplicates, 50 members × 993 sessions, manifest) | **4 passed** |
| `ruff check .` | 59 findings, equal to the baseline (the new module and tests are clean) |

CI on GitHub runs the full synthetic suite on push. It has no access to any real or sealed data.

## 7. Changes made

| File | Change |
|---|---|
| `src/aura/data/quality_scope.py` | **New.** Scope and nature classification, sourced annotations, universe verdict. The raw verdict is untouched. |
| `src/aura/cli.py` | **New command** `aura check quality-scope --run-id N [--annotations F] --out DIR`. Read-only connection; writes only to `--out`. |
| `reference/genuine_market_events.csv` | **New.** One sourced annotation: YESBANK 2020-03-06. |
| `tests/test_quality_scope.py` | **New.** 17 synthetic tests. |
| `docs/phase1_1/evaluation_windows_2019_2022.json` | **New.** Machine-readable window list (no prices). |
| `docs/PHASE1_1_CLOSURE_AUDIT.md`, `docs/PHASE3_FUTURE_EVALUATION_PROTOCOL.md` | **New.** |

**Not changed:**
- the sealed data, sealed database, sealed reference or manifest;
- the accepted ranges;
- the Phase 2 engine and Phase 2.1 costs;
- the Phase 2/3 results and reports;
- strategy thresholds and rules;
- any existing quality check, threshold or severity.

## 8. Remaining risks and open items

1. **Restricted events 1–5 need external documents** (face values, the Reliance and Bharti partly-paid terms, the Britannia scheme documents) before they could ever be resolved. Until then, the full 2019–2022 range cannot be used as one adjusted series.
2. **Events 6–8 are probable non-events.** Resolving them is a data change to a sealed store. It would need explicit approval, a new manifest version and a re-run of the gate.
3. **Three unexplained errors outside the universe** (JETAIRWAYS, EBANK, PVP) remain open. They have no effect on NIFTY 50 work.
4. **Partly-paid and entitlement series** (`RELIANCEPP` E1, `AIRTEL-RE`) are not part of the ingested universe. Any future treatment of events 2–3 must decide on them explicitly.
5. **Windows are short and fragmented.** In split mode the longest window is 315 sessions. Any future evaluation must account for lookback burn-in per window (see the protocol document).
6. The classifier's tick rule assumes the Rs 0.05 tick used throughout 2019–2022. It is a label only and can never clear a universe error.
7. One stray output directory, `/tmp_real_scope`, outside the repository holds a read-only classification of the accepted DB's run 36. A typo produced it, and the container's safety check blocked its automatic removal. It contains no sealed data and can be deleted.

**SEALED HOLDOUT PRESERVED — NO MODEL EVALUATION PERFORMED.**
