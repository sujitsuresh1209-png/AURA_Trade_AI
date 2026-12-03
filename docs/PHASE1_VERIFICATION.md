# Phase 1 verification against genuine NSE data

This document records what was checked against **genuine NSE data**, how it was checked,
and what was found. Each check has one of three statuses:

- **PASS**: verified against genuine NSE data.
- **FAIL**: a real-data test exposed a defect that is not yet resolved.
- **NOT VERIFIED**: not tested against genuine data. Synthetic tests alone never count
  as PASS.

Defects that real data exposed and that have since been fixed (with a regression test)
are listed in [Defects found and fixed](#defects-found-and-fixed). A check is marked PASS
only after the fix was re-run on the real data.

**Verdict: PHASE 1 NOT APPROVED.** Corporate actions are incomplete: 24 probable share-count
actions are missing from the only official source this environment can reach, including a
split in a NIFTY 50 member (SHRIRAMFIN, 2025-01-10). This needs manual input; see
[What is needed to approve Phase 1](#what-is-needed-to-approve-phase-1).

## Data used

| Item | Value |
|---|---|
| Verification run | 2026-12-03, cloud session, local PostgreSQL database `aura_real` |
| Price source | NSE archive `nsearchives.nseindia.com`, legacy `cm{DD}{MON}{YYYY}bhav.csv.zip` and UDiFF `BhavCopy_NSE_CM_0_0_0_{YYYYMMDD}_F_0000.csv.zip` |
| Corporate-action source | NSE's daily book-closure file `Bc{DDMMYY}.csv` inside the official `PR{DDMMYY}.zip` bundle (`nsearchives.nseindia.com/archives/equities/bhavcopy/pr/`) |
| Face values (rights issue price) | NSE `EQUITY_L.csv` (`nsearchives.nseindia.com/content/equities/`), downloaded 2026-12-03 |
| Index constituents | `ind_nifty50list.csv` from niftyindices.com, valid on 2026-12-03 |
| Index change history | NSE Indices press releases (`www.niftyindices.com/Press_Release/…`), 132 PDFs read, listed in `reference/nifty50_changes.csv` |
| Not reachable | `www.nseindia.com` returns HTTP 403 (Akamai) to scripted clients from this environment, so NSE's corporate-actions export and holiday page could not be used |

None of the data, caches or reports are committed. `/data/`, `/reports/` and `/logs/` are
git-ignored.

## Results

### 1. Price ingestion: PASS

```bash
aura ingest bhavcopy --start 2023-01-01 --end 2026-12-03
```

```bash
aura ingest bhavcopy --start <first> --end <last> --include-weekends
```

The second command ran for each weekend that the continuity check flagged.

| Measure | Result |
|---|---|
| Date range | 2023-01-01 to 2026-12-03 |
| Trading sessions loaded | 972 (2023-01-02 to 2026-12-03) |
| Files downloaded | 972. Legacy: 374 files, 2023-01-02 to 2024-07-05. UDiFF: 598 files, 2024-07-08 to 2026-12-03. Each count includes the special weekend sessions in its range |
| Rows / symbols (EQ, BE, BZ series) | 2,271,647 / 3,529 |
| Failed downloads | 0 |
| Dates with no file | 66: 59 weekdays plus 7 weekend days probed next to special sessions. All 66 are `holiday_verified` (section 3) |
| Special weekend sessions found | 7: Sun 2023-11-12 (Muhurat), Sat 2024-01-20, Sat 2024-03-02, Sat 2024-05-18, Sat 2025-02-01 (Budget), Sun 2026-02-01, Sun 2026-11-08 |

### 2. File formats and parser: PASS

```bash
aura inspect bhavcopy cm01DEC2023bhav.csv.zip BhavCopy_NSE_CM_0_0_0_20241202_F_0000.csv.zip --show RELIANCE
```

| File | Format | Rows | EQ rows | Issues |
|---|---|---|---|---|
| cm01DEC2023bhav.csv.zip | legacy | 2,622 | 1,797 | 0 |
| BhavCopy_NSE_CM_0_0_0_20241202_F_0000.csv.zip | udiff | 2,937 | 1,968 | 0 |

**Independent cross-check.** For the same two days, NSE's separate price file (`Pd*.csv`
in the PR bundle) was compared field by field with the parsed bhavcopy: open, high, low,
close, previous close and volume. There were **0 mismatches across 1,797 + 1,968 symbols**.
The switch from legacy to UDiFF between 2024-07-05 and 2024-07-08 was detected from the
file header with no manual setting. All 972 genuine files parsed.

### 3. Missing files vs holidays (PREVCLOSE continuity): PASS

```bash
aura build calendar
```

```text
Calendar verified: 66 holiday_verified, 972 trading
```

- Every consecutive pair of loaded sessions has a PREVCLOSE match rate of **1.000**, with
  1,676–2,732 EQ stocks compared per pair.
- On the first weekday-only run, 7 pairs broke continuity, with match rates of
  4.6–8.6%. All 7 spanned a weekend, and fetching those weekends found the 7 special
  sessions listed above. After loading them there were 0 breaks.
- Two weekdays (2024-01-22 and 2024-05-20) had been `missing_suspected`. They became
  `holiday_verified` once the Saturday sessions before them were loaded. Both match real
  closures: the Ram Mandir special holiday and the Mumbai election holiday.
- No missing file was classified as a holiday without continuity evidence.

**Thresholds.** The real distribution is bimodal: 1.000 for genuinely adjacent sessions,
and below 9% when a session is missing. The agreed thresholds (match ≥ 90% of at least
20 stocks, over all EQ stocks) separate the two by a wide margin, so **no change is
proposed** to them or to the stock-selection rule.

### 4. Publication times (EOD availability): PASS, default changed with evidence

```bash
aura report publication-times
```

```text
972 files with a server timestamp; assumed availability 23:59 IST
  same-day publication: earliest 15:01, median 16:41, 90th percentile 17:32, latest 23:34
  published later than assumed: 50 (of which not on the trade date: 50)
```

**Original publication vs archive re-uploads.** 922 files carry a Last-Modified time on the
trade date itself; these are original publications. The other 50 were rewritten later, so
their original time is unknown:

- 2 legacy files rewritten on 2023-08-11 (trade dates 2023-07-31 and 2023-08-01)
- 47 UDiFF files rewritten on 2024-10-31 between 12:43 and 13:31 IST (trade dates 2024-08-05 to 2024-10-11)
- 1 file rewritten on 2026-04-29 (trade date 2026-04-23)

The quality report now lists these as `archive_reupload` (info), not as late publication.

**The 18:00 IST assumption did not hold.** With 18:00, 23 same-day original files were
published later, for example:

| Trade date | Published (IST) |
|---|---|
| 2023-11-12 | 20:48 (Muhurat) |
| 2024-01-20 | 20:36 |
| 2024-02-19 | 23:03 |
| 2024-11-01 | 21:25 |
| 2025-09-19 | 22:19 |
| 2026-01-09 | 23:34 |

Median by year: 2023 17:32, 2024 17:31, 2025 16:33, 2026 16:34.

**Change made:** the default `AURA_EOD_AVAILABLE_TIME` is now **23:59 IST**. It remains
configurable. With 23:59, no original same-day publication is late. The "act no earlier
than the next session" rule is unaffected, because every original publication observed was
on the evening of the trade date.

### 5. Duplicates, missing values, impossible prices, truncated files: PASS

```bash
aura quality --start 2023-01-01 --end 2023-12-31
```

The same command ran for 2024, 2025 and 2026-01-01..2026-12-03. Running a year at a time
limits memory use.

Across all 2,271,647 rows, these checks raised **0 issues**: duplicate rows, missing
values, OHLC sanity (low ≤ open/close ≤ high, prices > 0) and truncated days. The full
results are in section 8.

### 6. Corporate actions

```bash
aura ingest corporate-actions-archive --start 2022-12-01 --end 2026-12-03
```

```text
987 NSE book-closure files in range; 994 cached files resolved into 7009 equity actions
(7007 earlier rows replaced), 56 superseded listings dropped, 46 withdrawn without
relisting, 215 need manual review (listed in the data quality report).
```

The 994 files are 987 weekday files plus 7 special-session files. There were 59 weekday
holidays with no bundle.

| Check | Status | Evidence |
|---|---|---|
| Parsing of the official Bc file | **PASS** after fixes | All 1,354 distinct equity PURPOSE strings were run through the parser. Every one that mentions a dividend, split, bonus, consolidation, rights or demerger produces an action, or an `other` / `needs_review` item. None is silently dropped |
| Splits, bonuses, consolidations vs real prices | **PASS** | Each was compared with the raw move on its ex-date, prev close / close (or / open when an intraday move hides it). **Splits: 202 agree, 0 disagree.** **Bonuses (incl. same-day bonus + split): 182 agree, 0 disagree**, 3 too small to tell (below 1.2×). Consolidations: 4 agree with the raw price; for 2 of them NSE's own PREVCLOSE is inconsistent (SHEKHAWATI 2024-08-28, VERTOZ 2025-06-25) |
| NIFTY 50 names | **PASS** | All 14 share-count events for 2023–2026 constituents agree with the price move: WIPRO 1:1 (2024-12-03), RELIANCE 1:1 (2024-10-28), HDFCBANK 1:1 (2025-08-26), BAJFINANCE split + 4:1 (2025-06-16), NESTLEIND split (2024-01-05) and bonus (2025-08-08), DRREDDY, KOTAKBANK, BPCL, POWERGRID, BSE, TECHM, TRENT, and the TATAMOTORS demerger |
| Dividends: parsing | **PASS** | All 6,253 parsed dividend amounts were compared with an independent extraction of every number in the PURPOSE text. This found 2 genuine misparses ("RE 0.75 RE 0.75", "RS-1.5"), now fixed. The remaining differences are artefacts of the independent extractor |
| Dividends: total-return factor | **PASS** (hand-checked) | HDFCBANK, ex 2024-05-10, Rs 19.50: 1 − 19.50 / 1447.50 (raw close 2024-05-09) = **0.986528**. `get_prices(adjust="total")` applies exactly 0.986528 |
| Rights | **NOT VERIFIED** (computed, mostly not checkable) | The issue price is face value + premium, with the face value taken from the next split's "from" value or else from NSE's equity list. 155 of 171 rights now have an issue price (5 of them are priced at or above the market and need no adjustment). Where the effect is large enough to check against prices, **23 agree and 2 disagree** (GANGAFORGE 2026-07-02 and PRAXIS 2023-05-30, both small caps). 127 are below 1.2× and cannot be told apart from a normal day's move. The 4 NIFTY 50 rights (GRASIM, TATACONSUM, UPL, ADANIENT) give factors of 1.004–1.042, each consistent with the observed move |
| Demergers | **NOT VERIFIED** (method consistent with NSE Indices) | NSE runs a Special Pre-Open Session on a demerger's ex-date. The press releases (e.g. Siemens, Tata Motors, Raymond) say so, and NSE Indices value the spun-off entity at the previous close minus the discovered price. The ex-date open is that price. RELIANCE 2023-07-20: open 2,580, so the spun-off value is 2,841.85 − 2,580 = 261.85 (the widely reported JFS price, not found in a downloaded official document). 36 demerger ratios agree with the price move and 13 are too small to check |
| Ex-date when the Bc file gives only a record date | **PASS** (old assumption **refuted** and replaced) | For the 6,008 actions where NSE published both dates: when the record date is a trading session, ex = record in 5,493 of 5,641 cases (97.4%); the other 148 have ex one session earlier, clustered on settlement holidays and Muhurat or special sessions (e.g. 2023-08-16, 2024-09-16, 2024-11-01, 2025-09-05). When the record date is not a session (367 cases), ex = the last session before it in 357. So "ex = record date (T+1)" is wrong for 8.5% of actions. Now the ex-date comes from any Bc file that publishes it. Only 31 actions never have one (27 mergers or capital reductions, 2 consolidations, 1 demerger, 1 other); these fall back to the record date and are marked `needs_review` |
| **Completeness of the Bc file** | **FAIL** | The Bc file does not list every corporate action. The new `probable_unrecorded_action` check (section 8) finds **24 drops of more than 40%** that are not a listing's first session and have no recorded action within 7 days, e.g. **SHRIRAMFIN 2025-01-10: 2,809.85 → 532.00 (5.28×), a NIFTY 50 member**, whose split appears in none of the 994 files. The rest are 360ONE, WEL, DAVANGERE, AGIIL, LANCER and other equities, plus 7 ETF unit splits. Smaller unrecorded actions (below a 40% move) cannot be detected from prices |

**PREVCLOSE is not adjusted by NSE.** At about 98% of share-count ex-dates in 2023–2026,
the bhavcopy's PREVCLOSE is the previous raw close. For example, WIPRO on 2024-12-03 had
PREVCLOSE 584.55 and close 291.65. Phase 1 code had assumed the opposite: it cross-checked
ratios and adjusted rights and demergers from an "exchange-adjusted PREVCLOSE". That
assumption came from synthetic data only. The real data refuted it, and the code now uses
the raw price move (see defects 7 and 8).

### 7. NIFTY 50 membership: PASS

```bash
aura build securities
```

```bash
aura ingest index --snapshot data/manual/ind_nifty50list.csv --as-of 2026-12-03 --changes reference/nifty50_changes.csv
```

```bash
aura build membership --coverage-start 2023-01-01
```

```text
Membership rebuilt for NIFTY 50
  Verified window: 2023-01-01 to 2026-12-03 (snapshot date); dates outside it are refused
  Change events used: 26; membership intervals: 63; distinct stocks: 62
  Size warnings: 4 (4 explained by official announcements, 0 unexplained)
  2023-07-20 .. 2023-09-07: 51 members  EXPLAINED by ind_prs17072023.pdf + ind_prs05092023.pdf: Jio Financial Services (Reliance demerger) included then excluded
  2025-01-06 .. 2025-02-10: 51 members  EXPLAINED by ind_prs30122024.pdf + ind_prs06022025_1.pdf: ITC Hotels (DUMMYITC; ITC demerger) included then excluded
  2025-10-14 .. 2025-11-17: 51 members  EXPLAINED by ind_prs07102025.pdf + ind_prs13112025.pdf: TML Commercial Vehicles (DUMMYTATAM/TMCV; Tata Motors demerger) included then excluded
  2025-12-05 .. 2026-02-24: 51 members  EXPLAINED by ind_prs28112025.pdf + ind_prs20022026_1.pdf: Kwality Wall's (DUMMYHDLVR/KWIL; HUL demerger) included then excluded
```

**All four 51-member periods are explained.** Each is a spun-off entity that NSE Indices
included in NIFTY 50 at zero price on its parent's demerger date and excluded later, as
the cited press releases state. There are no unexplained warnings.

**Every official change reproduced.** The point-in-time constituent list was compared with
each official change on its effective date (`universe` on the day before and the day of):

| Effective date | Change |
|---|---|
| 2023-07-13 | +LTIM −HDFC |
| 2023-07-20 | +JIOFIN (51) |
| 2023-09-07 | −JIOFIN |
| 2024-03-28 | +SHRIRAMFIN −UPL |
| 2024-09-30 | +BEL +TRENT −DIVISLAB −LTIM |
| 2025-01-06 | +ITCHOTELS (51) |
| 2025-02-10 | −ITCHOTELS |
| 2025-03-28 | +JIOFIN +ZOMATO −BPCL −BRITANNIA |
| 2025-09-30 | +INDIGO +MAXHEALTH −HEROMOTOCO −INDUSINDBK |
| 2025-10-14 | +TMCV (51) |
| 2025-11-17 | −TMCV |
| 2025-12-05 | +KWIL (51) |
| 2026-02-24 | −KWIL |
| 2026-09-30 | +BSE −WIPRO |

The reviews of March 2023, September 2023 and March 2026 made no NIFTY 50 changes. On
2023-01-02 the list has 50 names, including HDFC, UPL, DIVISLAB, BPCL, BRITANNIA,
HEROMOTOCO and INDUSINDBK.

**Security master.**

- **Renames and ISIN changes resolve correctly:** ZOMATO→ETERNAL (2025-04-09), TATAMOTORS→TMPV (2025-10-24), LTIM→LTM (2026-02-27), HDFC (ends 2023-07-12) and HDFCBANK (separate security).
- **No wrong merges:** all 37 securities that combine more than one symbol and more than one ISIN were reviewed. Each chain is a real rename or a face-value ISIN change.
- **Spun-off entities enter the index before they list:** JIOFIN, ITCHOTELS, TMCV and KWIL join NIFTY 50 on the demerger date but first trade weeks later (2023-08-21, 2025-01-29, 2025-11-12 and 2026-02-16). Until then they have no tradable price. Phase 2 must treat them as untradable members, not substitute prices.

### 8. Backtest membership gate: PASS

```bash
aura check universe --start 2023-01-01 --end 2026-12-03
```

| Command | Exit | Result |
|---|---|---|
| `aura check universe --start 2023-01-01 --end 2026-12-03` | 0 | passes, listing each size period |
| `aura check universe --start 2022-12-01 --end 2023-06-30` | 1 | `membership unknown before 2023-01-01` |
| `aura check universe --start 2026-01-01 --end 2026-12-31` | 1 | `membership unknown after 2026-12-03, the date of the latest constituent snapshot` |
| `aura check universe --start 2023-01-01 --end 2026-12-03 --exceptions /nonexistent.csv` | 1 | `unexplained membership size in requested range: 2023-07-20..2023-09-07: 51 members; …` (all four) |

`universe()` also raises for 2022-12-30 and 2026-12-04.

### 9. Full data-quality report on the real data: FAIL

| Range | Result | Errors | Warnings | Info |
|---|---|---|---|---|
| 2023 | FAILED (exit 1) | 3 `probable_unrecorded_action` | 298 | 144 |
| 2024 | FAILED (exit 1) | 14 `probable_unrecorded_action` | 374 | 132 |
| 2025 | FAILED (exit 1) | 4 `probable_unrecorded_action` | 289 | 72 |
| 2026 (to 12-03) | FAILED (exit 1) | 3 `probable_unrecorded_action` | 323 | 93 |

**Errors (24):**

- **2023:** 360ONE 03-02 (4.02×), KAMOPAINTS 08-01 (1.92×), NINSYS 08-03 (1.71×).
- **2024:**
  - Equities: ESSENTIA 01-11, DOLPHIN 01-29 (9.81×), SBGLP 04-18 (8.98×), DAVANGERE 05-31 (9.34×), KAMOPAINTS 06-14 (4.75×), MOTISONS 11-08 (9.54×), WEL 11-12 (10.2×), RPEL 11-29 (2.11×).
  - ETF unit splits: HDFCNIFBAN, HDFCSENSEX (02-02); AUTOIETF, LOWVOLIETF, NV20IETF, PVTBANIETF (03-01).
- **2025:** **SHRIRAMFIN 01-10 (5.28×)**, AGIIL 02-07 (1.98×), NAVKARURB 04-24 and 05-09.
- **2026:** GRAUWEIL 04-20, SETCO 06-02, LANCER 08-17 (13.5×).

**Warnings, by check:**

| Check | 2023 | 2024 | 2025 | 2026 | What they are |
|---|---|---|---|---|---|
| `extreme_move` | 171 | 258 | 199 | 197 | Moves beyond 20% with no recorded action: real events such as the ADANIENT fall in Feb 2023, first sessions of new listings, and rights-entitlement (`-RE`) symbols |
| `corporate_action_needs_review` | 65 | 63 | 46 | 39 | Mergers, capital reductions, withdrawn listings, amounts that can't be parsed, demergers |
| `missing_days` | 61 | 53 | 44 | 87 | Symbols absent from sessions within their trading life (suspensions or series moves). Info: 142, 85, 72 and 92 shorter gaps |
| `unrecorded_corporate_action` | 1 | 0 | 0 | 0 | TVVISION 2023-10-12: NSE adjusted PREVCLOSE (1.569×) with no Bc listing |

**Info:** `archive_reupload` 2 (2023), 47 (2024) and 1 (2026); see section 4.

### 10. Tests and CI: PASS

- **Fresh clone and install.** A fresh clone of `claude/funny-tesla-tho6av` at `cea4bbf`
  was installed in a clean virtual environment with `pip install -e ".[dev]"`. Then
  `pytest --cov=aura` ran against an empty PostgreSQL test database: **119 passed, 90% line
  coverage**.
- **GitHub Actions.** The `tests` workflow succeeded for `cea4bbf`
  (run 47140771002) and for every commit of this verification: `e949805`, `9c1a88d`,
  `246de53` and `5a6011f`.
- **Regression tests built from real data.** Many of the new tests reproduce genuine NSE
  lines or prices, for example the HAL ex-date revision, the POWERMECH relisting, the
  WIPRO bonus prices, the RELIANCE Special Pre-Open price, SHRIRAMFIN's unrecorded split,
  ISO-dated Bc rows and the SURYAROSNI comma. They test behaviour; they are not evidence of
  real-data validation, which is recorded in sections 1–9.
- **Diff review.** The diff from `e949805` holds code, tests, docs and
  `reference/nifty50_size_exceptions.csv` only. No downloaded data, generated reports,
  logs, `.env` or credentials are tracked.

## Defects found and fixed

Each defect was exposed by genuine data, fixed, covered by a regression test (most built
from the real lines or prices) and re-run on the real data.

1. **`.gitignore` excluded the package.** The unanchored `data/` pattern also matched `src/aura/data/`, so the data package was never committed and every CI run failed. Fixed in `e949805` with root-anchored patterns, then verified from a fresh clone.
2. **NSE abbreviations misparsed.** Real Bc purposes are abbreviated (`FVSPLT FRM RS 10 TO RE 1`, `INTDIV`, `RGHTS`, `CNSLDATN`, `DIVSPDV`…). Splits were read as `other` and left unadjusted.
3. **Unparsed actions silenced the warning.** An unparsed `other` action suppressed the unrecorded-action warning. Now only resolvable share-count actions explain a price jump.
4. **Bc date format changed.** From the 13 Oct 2025 file, NSE writes ISO dates. Every action after that date was dropped, including HDFCAMC's bonus, CAMS's split and the HUL demerger.
5. **Unquoted comma.** One PURPOSE contained an unquoted comma (`DIV - RS 2,50 PER SH`), which made the whole file unreadable. It is now read, and the ambiguous amount is flagged.
6. **Ex-date revisions and withdrawals created duplicates.**
   - Ex-dates revised in later files gave two actions (e.g. HAL's split 2023-09-29 → 2023-09-28).
   - Listings that NSE withdrew and relisted gave double adjustments (POWERMECH, INOXWIND, VSTIND, SARVESHWAR).
   - Cancelled listings were applied (APTECHT, AKSHAR, KBCGLOBAL).
   - Now each action is resolved across all files. An unconfirmed `needs_review` share-count action is applied only if prices confirm it.
7. **Ex-date fallback.** Assuming ex-date = record date (T+1) was wrong for 8.5% of actions; see section 6.
8. **PREVCLOSE is not exchange-adjusted.** The ratio cross-check never fired, and rights and demergers were left unadjusted. The code now checks against the raw price move, uses the Special Pre-Open price for demergers, and uses TERP with the face value for rights.
9. **Other parser gaps.**
   - `FV SPLT FRM RS 10 TO 1` (no currency) was not parsed.
   - NCRPS preference-share bonuses were treated as equity bonuses (TVSMOTOR, SIYSIL).
   - Two dividend amount forms were misparsed.
   - Typo'd purposes with amounts were silently dropped.
10. **Unrecorded share-count actions were only warnings.** SHRIRAMFIN's 5.28× drop passed as `extreme_move`. The new `probable_unrecorded_action` check makes it an error.
11. **Archive re-uploads looked like late publication.** Re-uploads are now separated from original publications, and `available_at` follows the configured time.
12. **Weekend sessions blamed on the wrong day.** The `missing_suspected` message named the weekday holiday, not the special Saturday session. It now points to the weekend retry. This was safe before, because an error was raised.
13. **Membership after the snapshot date.** Queries past the snapshot returned today's members; they now raise.

## Limitations

- **Corporate actions come from the Bc file, which is incomplete** (section 6). NSE's corporate-actions export on `www.nseindia.com` is the complete source, but it cannot be reached from this environment. The `aura ingest corporate-actions FILE` path that reads that export is **NOT VERIFIED**: no genuine export was available.
- **Unrecorded share-count actions are not detected below a 40% move**, for example a 1:2 bonus (33%) or a 1:4 bonus (20%). Only a complete source closes that gap.
- **Rights and demergers rest on a method, not independent figures** (section 6).
- **NIFTY 50 history starts on 2023-01-01.** Earlier dates are refused until the change list is extended from older press releases.
- **No third-party price source was used.** Prices were cross-checked against NSE's own separate price file (`Pd*.csv`), which is independent of the bhavcopy parser but not of NSE.
- **The holiday list was not read from NSE's holiday page** (unreachable). Holidays are verified from price continuity instead.
- **The default ingest skips weekends.** Special weekend sessions are found by the continuity check and must be fetched with `--include-weekends`; seven were found this way.

## What is needed to approve Phase 1

1. **Download NSE's corporate-actions export.** On a computer whose browser can open `www.nseindia.com`, export Equity → Corporate Actions for 2023-01-01 to 2026-12-03 (`CF-CA-equities.csv`) and save it as `data/manual/CF-CA-equities.csv`.
2. **Load it:**

   ```bash
   aura ingest corporate-actions data/manual/CF-CA-equities.csv
   ```

   This also verifies the export parser against a genuine file.
3. **Re-run `aura quality` for each year.** It must report 0 `probable_unrecorded_action` errors, or each remaining one must be explained (e.g. ETF unit splits outside the NIFTY 50 scope).
4. **Re-check SHRIRAMFIN's split-adjusted series** across 2025-01-10.

## Commands to reproduce

```bash
aura db init
```

```bash
aura ingest bhavcopy --start 2023-01-01 --end 2026-12-03
```

```bash
aura build calendar
```

```bash
aura ingest corporate-actions-archive --start 2022-12-01 --end 2026-12-03
```

```bash
aura build securities
```

```bash
aura ingest index --snapshot data/manual/ind_nifty50list.csv --as-of 2026-12-03 --changes reference/nifty50_changes.csv
```

```bash
aura build membership --coverage-start 2023-01-01
```

```bash
aura check universe --start 2023-01-01 --end 2026-12-03
```

```bash
aura report publication-times
```

```bash
aura quality --start 2023-01-01 --end 2023-12-31
```
