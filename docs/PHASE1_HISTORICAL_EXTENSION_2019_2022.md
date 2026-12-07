# Phase 1 Historical Extension 2019–2022: Sealed Holdout Dataset

**Status: built, audited and SEALED. Not evaluated.**
**Verdict: CONDITIONAL PASS** (section 14).

> **No models, backtests or strategy evaluations were run on 2019–2022.**
>
> Nothing in this work trained, validated, tuned or ran XGBoost, GRU, LSTM, MLP, Transformer or any other model on 2019–2022. Nothing produced a prediction for the period, compared predictions with its returns, or computed returns, Sharpe ratios, drawdowns, win rates or rankings from it. The quality checks below report only counts, dates, symbols and flags. No price levels or return summaries appear in this report.

Code commit: `77018d5686387080f367da4843d4d59c43eb0da4`. This is the commit recorded in the sealed manifest. This report and the README note are in a later documentation-only commit on `claude/funny-tesla-tho6av`.

---

## 1. Scope and what did not change

| Item | Status |
|---|---|
| New period | 2019-01-01 .. 2022-12-31, NIFTY 50 universe |
| Storage | `data/sealed/phase1_2019_2022/` (gitignored under `/data/`) and a separate PostgreSQL database, `aura_sealed_2019_2022` |
| Accepted Phase 1 ranges (from 2023-01-02) | **Unchanged** |
| `aura_real` database | **Unchanged**: 2023-01-02..2026-12-03, 2,271,647 raw price rows, 0 source files before 2023, no sealed marker. Checked read-only after the build. |
| Phase 2 engine, Phase 2.1 accounting and costs, portfolio constraints, execution assumptions | Not modified |
| Phase 2 consumed holdout, Phase 3 folds, results and reports | Not modified. The 2019–2022 dates are not in any fold. |
| `config/*.yaml` research ranges | Not modified. Loading them with a 2019–2022 range is rejected (section 9). |
| Broker, Phase 4/5, Transformer, ensemble, TFT, PatchTST | Not started |

No database was reset, no data deleted, and no destructive migration run. The sealed database was created empty and the ordinary schema initialiser was used, which is additive.

## 2. Sources and provenance

Every raw file is stored unmodified with its URL, download time (UTC) and SHA-256. The inventory below is copied into `manifest.json`.

| Source | URL pattern | Stored under | Files |
|---|---|---|---|
| NSE CM bhavcopy (legacy `cmDDMONYYYYbhav.csv.zip`) | `nsearchives.nseindia.com/content/historical/EQUITIES/YYYY/MON/…` | `raw/nse/bhavcopy/` (+ `.meta.json`) | 993 sessions; 468 calendar dates without a file (section 5) |
| NSE PR bundles (Bc corporate-action file, An announcements) | `nsearchives.nseindia.com/archives/equities/bhavcopy/pr/PRddmmyy.zip` | `raw/nse/pr/`, `raw/nse/pr_bc/` | 1,010 OK, 55 weekdays not found (all holidays or no-session days) |
| NSE corporate-actions JSON (the same rows as the CF-CA export; verified equal for March 2024, 69 = 69 rows) | `www.nseindia.com/api/corporates-corporateActions?index=equities&from_date=…&to_date=…` | `raw/nse/ca_api/` | 49 monthly files, 9,200 rows |
| NSE daily index file `ind_close_all` | `nsearchives.nseindia.com/content/indices/ind_close_all_DDMMYYYY.csv` | `raw/nse/indices/` | 993 |
| NSE trading-holiday master | `www.nseindia.com/api/holiday-master?type=trading&year=YYYY` | `raw/nse/holidays/` | 4 (2019–2022) |
| NSE Indices press releases | `www.niftyindices.com/Press_Release/<file>.pdf` | `raw/niftyindices/press_release/` (+ pdftotext extracts) | 94 |
| NIFTY 50 composition snapshot at 2022-12-31 | Derived read-only from the accepted Phase 1 membership on 2023-01-02 | `reference/nifty50_snapshot_2022-12-31.csv` (+ README) | 1 |

**Ingestion.** The existing Phase 1 pipeline did all ingestion: the bhavcopy parser, the Bc parser, the CA export reconciler, the index-level reader, the membership loader, the quality checks and the adjustment gate. It ran with `AURA_DATABASE_URL`, `AURA_DATA_DIR` and `AURA_REFERENCE_DIR` pointed at the sealed store. There is no second price-access path. The only new fetch code is `aura.data.nse_ca_api`, which writes JSON that is converted to the existing CF-CA export format and then loaded by the existing export reader.

**Code changes needed for legacy files** (all tested):
- The 2020-07-13 bhavcopy prints `TIMESTAMP` as `13-JUL-20`. The parser now accepts a DD-Mon-YY date only when every row in the file agrees on it.
- The 2019-04-04 index file contains a zero close for "Nifty 50 Futures TR Index". This would invalidate the whole file under the existing rules. That single row is excluded through an explicit, audited exception list (`reference/index_row_exceptions.csv`). The listed row must exist, and the drop is reported in `rejected_rows`. Every other row of that file, including Nifty 50, loads normally.

## 3. Point-in-time membership

**Method.** The composition at 2022-12-31 was taken from the accepted membership on 2023-01-02. No change took effect between those dates; the first 2023 change is effective 2023-07-13. The composition was then walked back through every NIFTY 50 change effective in 2019–2022.

Every NSE Indices press release dated 2018-11-01..2023-01-31 whose title concerns index changes was downloaded and read: 94 PDFs. Releases not downloaded were checked by title; all were methodology, sector, debt or SME notices.

**Changes** (`reference/nifty50_changes.csv`; effective and publication dates kept separate, source cited on every row):

| Effective | Published | Remove | Add | Source |
|---|---|---|---|---|
| 2019-03-29 | 2019-02-25 | HINDPETRO | BRITANNIA | `ind_prs25022019.pdf` |
| 2019-09-27 | 2019-08-28 | IBULHSGFIN | NESTLEIND | `ind_prs28082019.pdf` |
| 2020-03-19 | 2020-03-16 | YESBANK | SHREECEM | `ind_prs16032020.pdf` (accelerated; first announced in `ind_prs18022020.pdf` for 2020-03-27) |
| 2020-07-31 | 2020-07-02 | VEDL | HDFCLIFE | `ind_prs02072020_1.pdf` (Vedanta's proposed delisting) |
| 2020-09-25 | 2020-08-20 | INFRATEL, ZEEL | DIVISLAB, SBILIFE | `ind_prs20082020.pdf` |
| 2021-03-31 | 2021-02-23 | GAIL | TATACONSUM | `ind_prs23022021.pdf` |
| 2022-03-31 | 2022-02-24 | IOC | APOLLOHOSP | `ind_prs24022022_1.pdf` |
| 2022-09-30 | 2022-09-01 | SHREECEM | ADANIENT | `ind_prs01092022.pdf` |

That is 8 events and 18 rows. The count of 50 members was not assumed: it was checked.

| Check | Result |
|---|---|
| Membership intervals, distinct securities | 59, 59 |
| Members per session | exactly 50 on all 993 sessions |
| Daily table rows (`membership/membership_daily.csv`) | 49,650 (date, security_id, symbol, ISIN, has_price_row) |
| Member-sessions without a price row | **0** |
| Size warnings from the existing loader | 0 |

**ISIN and symbol changes.** A member's ISIN changed while it was in the index in five cases. Each is tracked by date in the security master and keeps the same `security_id`:

| Security | Date | Cause |
|---|---|---|
| HDFCBANK | 2019 | Face-value split |
| EICHERMOT | 2020 | Face-value split |
| TATASTEEL | 2022 | Face-value split |
| BAJAJFINSV | 2022 | Face-value split |
| YESBANK | 2020-03-16 | INE528G01027 → INE528G01035, under the RBI reconstruction scheme. No share-count action is recorded. |

No member changed its trading symbol while in the index. The removed INFRATEL is kept under the symbol it traded with at the time.

## 4. Prices

| Check | Result |
|---|---|
| Sessions loaded | 993 (2019-01-01 .. 2022-12-30) |
| Raw price rows (all series) | 1,764,098 |
| Duplicate (date, symbol, series) keys | 0 |
| Rows outside the period | 0 |
| OHLC validation | Existing Phase 1 row checks. Rows failing them are rejected at parse time and logged per file. |
| Missing NIFTY 50 member-sessions | 0 |
| Fabricated or forward-filled observations | None. The pipeline has no fill step; missing rows stay missing. |
| Raw vs adjusted | Only raw series are stored. Adjusted series exist only through the gateway, which refuses this store (section 9). |
| Index levels | 993 sessions, 86,845 rows, 1 row excluded (section 2), 0 points-change continuity breaks |

## 5. Trading calendar

The calendar was rebuilt from bhavcopy presence and day classification. It was validated against the NSE trading-holiday master for each year (`audit/calendar_vs_official.csv`).

| Category | Count / dates |
|---|---|
| Sessions | 993 |
| Weekday official holidays (no session, as listed) | 54 |
| Weekend dates also on the holiday list | 19 |
| Weekend sessions | 2019-10-27 (Muhurat), 2020-11-14 (Muhurat), 2020-02-01 (Union Budget, Saturday) |
| Weekday Muhurat sessions | 2021-11-04, 2022-10-24 |
| No-file dates | 468: 467 verified (weekend or listed holiday) and 2022-12-31 (Saturday at the boundary, classed `unverified_non_trading_day`) |
| **Unexplained differences from the official lists** | **0** |

## 6. Corporate actions: collection and reconciliation

| Source | Files | Parsed actions |
|---|---|---|
| Bc files in the PR bundles | 1,010 | 6,013 (127 superseded, 780 withdrawn, 1,030 needs_review) |
| CA export (via the JSON API) | 49 months, 9,200 rows | 5,109 |

**Reconciliation of Bc against the export:**

| Outcome | Count |
|---|---|
| matched | 4,785 |
| export_only | 267 |
| held_only | 336 |
| value_conflict | 35 |
| ex_date_conflict | 1 |

Per-row results are in `audit/ca_export_reconciliation.csv`.

NSE published no MCAP file before 2024. As a result, 77–78 rights issues in 2019–2022 have no NSE issue-price record and stay `needs_review`. Only three of them concern NIFTY 50 members (section 7).

## 7. Corporate-action audit

`audit/corporate_action_audit.csv` covers 411 share-count events (split, bonus, consolidation, rights, demerger) in the period. For each event it records:
- security, ex-date, record date, announcement date (`known_by`) and effective date;
- type, ratio and source;
- verification status, method and uncertainty.

**NIFTY 50 members, verified and parsed (13).** For each, the ratio was cross-checked between Bc and the export, and share conservation and continuity were checked by the existing gate:
- bonuses: WIPRO, NTPC, UPL, GAIL (2), HCLTECH, POWERGRID, IOC, BAJAJFINSV;
- splits: HDFCBANK, EICHERMOT, TATASTEEL, BAJAJFINSV.

**NIFTY 50 members, restricted.** These are **not adjusted**. The existing Phase 1 policy applies unchanged: an unresolved event blocks adjusted-price access across its ex-date.

| Security | Ex-date | Event (NSE purpose text) | Reason restricted | Mode affected |
|---|---|---|---|---|
| BHARTIARTL | 2019-04-23 | RIGHTS 19:67 @ PRM RS 215 | Rights: no verified issue-price adjustment factor | split and total |
| RELIANCE | 2020-05-13 | RIGHTS 1:15 PARTLY PAID | Partly-paid rights: factor not verifiable | split and total |
| BRITANNIA | 2019-08-22 | SCH OF AGMT – BONUS DEBT | Bonus debentures: not a share-count event; value effect unverified | split and total |
| BRITANNIA | 2021-05-25 | SCH OF AGMT – BONUS DEBT | as above | split and total |
| BHARTIARTL | 2021-09-27 | RIGHTS 1:14 @ PRM RS 530 | Rights: no verified factor | split and total |
| NTPC | 2020-02-14 | Dividend, no amount (held_only) | Amount unverified | total-return only |
| NESTLEIND | 2020-05-14 | Dividend Rs 61 (held_only, needs_review) | Not confirmed by the export | total-return only |
| NESTLEIND | 2022-04-07 | Dividend Rs 65 (held_only, needs_review) | Not confirmed by the export | total-return only |

**YESBANK, 2020-03-06.** The quality run flags a probable unrecorded action here. The An announcement of 2020-03-06 records the RBI moratorium and the supersession of the board, with no share-count action, so this is a genuine market move rather than a missing adjustment. It is **not** adjusted and **not** listed as a discontinuity. YESBANK left the index on 2020-03-19.

## 8. Data-quality audit and exclusions

The existing quality run (`audit/data_quality_20261207_071534.md`) returned **FAILED: 188 errors, 3,252 warnings, 451 info.** The dataset is **not** declared clean because downloads succeeded.

| Severity | Check | Count | NIFTY 50 member relevance |
|---|---|---|---|
| error | probable_unrecorded_action | 188 | 1: YESBANK 2020-03-06, explained in section 7. The other 187 are non-member securities, outside the universe. |
| warning | corporate_action_needs_review | 1,085 | 106 member events. The share-count ones are restricted (section 7); the rest are dividends and other events. |
| warning | extreme_move | 2,013 | 32 member-sessions, flagged and kept, not altered |
| warning | action_source_conflict | 40 | 5 member dividend-amount conflicts |
| warning | isin_change_unexplained | 11 | 1: YESBANK (explained in section 3) |
| warning | missing_days | 100 | Non-member securities |
| warning | unrecorded_corporate_action | 2 | Non-members |
| warning | unverified_non_trading_day | 1 | 2022-12-31 (boundary Saturday) |
| info | missing_days, archive_reupload, large_dividend_drop | 451 | Informational |

**Excluded or restricted records, with reasons:**

| Record | Reason | Effect |
|---|---|---|
| 2019-04-04 `ind_close_all`: "Nifty 50 Futures TR Index" row | Zero close (invalid source row) | Row dropped through the explicit exception list; rest of file kept |
| 2022-12-31 | No file; Saturday at the boundary; not on the official list, so not verified | Not a session |
| 8 member corporate actions in section 7 | Unresolved or unverified | Adjusted access refused across each ex-date (gate windows below) |
| 187 non-member probable unrecorded actions; non-member missing days | Outside the NIFTY 50 universe | Documented; no member impact |
| 55 PR bundles not found | All on holidays or non-session weekdays | None |

**Gate eligibility** (`audit/eligibility_*`). Every one of the 993 sessions passes the per-session checks. The full 2019–2022 range is nonetheless **refused** for adjusted access, because of the restricted events above.

The contiguous windows the gate would accept:
- **split mode** (6): 2019-01-01..2019-04-22, 2019-04-23..2019-08-21, 2019-08-22..2020-05-12, 2020-05-13..2021-05-24, 2021-05-25..2021-09-24, 2021-09-27..2022-12-30;
- **total-return mode** (9): additionally broken at 2020-02-14, 2020-05-14 and 2022-04-07.

These windows are a property of the data. They are **not** an approved evaluation range, and they are inaccessible regardless because of the seal (section 9).

## 9. Sealing and access boundary

**`aura.sealed` module:**
- `SEALED_DATASETS = {"phase1_2019_2022": (2019-01-01, 2022-12-31)}`.
- `APPROVED_EVALUATION_PROTOCOLS = {}`. Access can only be opened by a code change adding an approved protocol id. No flag, environment variable or config can open it.

**Read guards.** Every price read passes through one of two choke points, both guarded:
- `pipeline._prices_for_security`, which serves `get_prices` and the adjusted-price gateway;
- `backtest_data.load_backtest_data`, used by the Phase 2/3 runners.

Each raises `SealedDataError` if:
- the requested range overlaps the sealed period;
- any row actually returned falls inside it (this catches open-ended requests);
- the connected database is marked as a sealed store (table `sealed_dataset`);
- `AURA_REFERENCE_DIR` points at a sealed reference directory (`SEALED_REFERENCE` marker).

**Write guards.** `repository.upsert_prices`, `upsert_index_levels` and `record_source_file`, plus the bhavcopy and index-level range ingesters, refuse sealed dates unless the target database is the marked sealed store. Sealed rows therefore cannot leak into `aura_real` or the test database.

**Configuration.** The ordinary Phase 2 and Phase 3 config loaders (`load`, `load_phase3`) reject any range overlapping 2019–2022.

**Separation.** The sealed data has its own database (`aura_sealed_2019_2022`), its own directory and its own reference directory. The accepted `reference/nifty50_changes.csv` and accepted ranges are untouched. Nothing is merged.

**CLI:**
- `aura sealed mark --dataset` refuses to mark a non-empty database.
- `aura sealed verify --root` checks the manifest.

## 10. Manifest and checksums

`data/sealed/phase1_2019_2022/manifest.json` and `manifest.json.sha256`:

| Field | Value |
|---|---|
| dataset_id | `phase1_2019_2022` |
| coverage | 2019-01-01 .. 2022-12-31 (993 sessions) |
| source_inventory | 7 sources (section 2) |
| files | 5,292 files, 566,215,760 bytes, each with a SHA-256 |
| database_schema_version / manifest schema | 6 / 1 |
| ingestion_version | aura 0.1.0 (Phase 1 pipeline) at the commit below |
| audit_status | CONDITIONAL PASS |
| evaluation_status | NOT EVALUATED: no evaluation protocol approved |
| sealed_at_utc | 2026-12-07T07:41:53+00:00 |
| git_commit | `77018d5686387080f367da4843d4d59c43eb0da4` |
| **manifest SHA-256** | `a6f0c4278fd8a326269aba9a5b29b037728c065cc6e34cafdfe17c73090a4624` |

`aura sealed verify --root data/sealed/phase1_2019_2022` reports *manifest intact*.

The data, manifest and audit files are all under `/data/` and excluded from Git. Only code, tests, `reference/index_row_exceptions.csv` (header only), this report and the README note are committed.

## 11. Tests

All synthetic tests use generated data. The real-data tests check integrity only: they read no price values and compute no returns.

`tests/test_sealed.py` has 29 tests, covering:
- legacy 2019 bhavcopy parsing and two-digit-year timestamps;
- symbol and ISIN mapping across the YESBANK-style ISIN change;
- membership walk-back and change-file consistency, with separate publication and effective dates;
- calendar comparison against the official holiday list (Muhurat, Budget Saturday, weekend holidays, unexplained gaps);
- duplicate, OHLC and missing-session detection;
- index row exceptions;
- manifest round-trip and tamper detection;
- API-to-export conversion;
- sealed-access refusal on the read guards and the marked database;
- write refusal of sealed rows into an ordinary database;
- sealed-reference refusal;
- rejection of 2019–2022 by the `load` and `load_phase3` configs.

Corporate-action processing, share conservation and continuity, and unresolved-event restriction are covered by the existing Phase 1 suites, which run unchanged.

`tests/test_real_sealed.py` (realdata) checks:
- the store is marked and refuses price access;
- all dates are in the period and there are no duplicates;
- 993 sessions with 50 members each, 59 securities and a Nifty 50 level on every session;
- the manifest verifies.

| Run | Result |
|---|---|
| Full suite (`pytest`) | **388 passed, 49 skipped** |
| Real-data suite (`-m realdata`, accepted and sealed DBs) | **49 passed** |
| `ruff check .` | 59 findings, equal to the pre-existing baseline (no new findings) |
| Architecture test (engine never reads raw price tables) | PASS |

## 12. Future evaluation protocol (documented only, not implemented, not run)

A one-time evaluation of the sealed period may happen only after a separate protocol is approved. It must meet all of these conditions:

1. **Freeze first.** Before any access, freeze:
   - model weights or model specification;
   - feature set;
   - target definition;
   - trading rules and thresholds;
   - Phase 2.1 costs, portfolio constraints and execution assumptions.

   All must come from work on 2023–2026 only.
2. **Record a config hash.** Record the SHA-256 of the frozen configuration and artefacts, together with the git commit, before the seal is opened.
3. **Use a separate evaluator.** Run a dedicated evaluator that is unlocked by adding exactly one approved protocol id to `APPROVED_EVALUATION_PROTOCOLS`. It must verify the manifest SHA-256 (`a6f0c427…4624`) first. The ordinary Phase 2 and Phase 3 runners stay blocked.
4. **One evaluation only.** No re-runs after seeing results, and no tuning, threshold changes or feature selection in response.
5. **Respect the restrictions.** Restricted corporate-action windows stay restricted, and no event is adjusted to make the period usable. Any request to resolve the section 7 events is separate Phase 1 data work, done before the freeze and without looking at performance.
6. **Report it as a backward historical holdout.** The report must state that:
   - models trained on 2023–2026 and tested on 2019–2022 run in **reversed chronological order**, so the result is not a forward out-of-sample test and may be affected by regime differences and survivorship in the opposite direction;
   - a **separate forward validation period**, after the end of the accepted data, is still required before any claim of live tradability.

## 13. Known limitations

- **Restricted events.** Eight member corporate actions remain restricted (section 7). Adjusted-price access across them is refused, so any future use of the period is limited to the gate windows unless those events are resolved with verifiable sources.
- **No MCAP before 2024.** Rights issue prices for the period are not available from that source.
- **Bc and export disagreements.** 35 value conflicts and 1 ex-date conflict remain in the reconciliation. None affects a member's share-count event.
- **Snapshot provenance.** The 2022-12-31 composition comes from the accepted Phase 1 membership. Its correctness rests on that accepted data and on the absence of any NIFTY 50 change between 2022-09-30 and 2023-07-13, which was checked against the press-release archive.
- **Unresolved quality errors.** 187 probable unrecorded actions on non-member securities are left unresolved. They do not affect the NIFTY 50 universe.

## 14. Verdict

**CONDITIONAL PASS**

**PASS:**
- membership reconstructed from official circulars (50 members on all 993 sessions);
- complete member price coverage;
- calendar matches the official lists with 0 unexplained differences;
- corporate actions collected from two NSE sources and reconciled;
- restricted events enforced by the existing gate;
- the sealed store is separate and guarded on read, write and config;
- manifest intact;
- accepted data unchanged;
- all tests pass.

**Conditions:**
- the quality run reports FAILED, with errors that are explained or outside the universe;
- eight member events are restricted, so the full range is not adjusted-access eligible;
- the dataset stays sealed until a separate evaluation protocol is approved.

**No stop condition was triggered:**
- membership was reconstructable;
- unverifiable corporate actions are restricted, not adjusted;
- prices are complete for the universe;
- gateway restrictions are preserved;
- the sealed data is separable;
- the accepted database was not put at risk.

No models, backtests, prediction runs or performance calculations were run on 2019–2022.

**2019–2022 HISTORICAL DATA EXTENSION COMPLETE — SEALED HOLDOUT NOT EVALUATED.**
