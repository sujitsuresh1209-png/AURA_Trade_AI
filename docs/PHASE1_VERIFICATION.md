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

**Verdict: PHASE 1 NOT APPROVED.** Of the 24 probable missing corporate actions found
on 2026-12-03, 21 are resolved from official NSE files and SETCO is explained by a
dividend. SHRIRAMFIN's split is among the resolved ones: it is NSE's own share-capital
record. Three critical errors remain unexplained. All three are drops on the first session
after a long suspension, and nothing reachable records what happened in between:

- BESTAGRO, 2024-04-10;
- GRAUWEIL, 2026-04-20;
- LANCER, 2026-08-17.

BESTAGRO is newly detected. NSE's corporate-actions export, the one complete source, has
not been provided, so its import path is NOT VERIFIED. See the
[Status summary](#status-summary) and
[What is needed to approve Phase 1](#what-is-needed-to-approve-phase-1).

## Status summary

| Validation | Status | Where |
|---|---|---|
| Price ingestion, file formats, holidays, publication times, data integrity | **PASS** | sections 1–5 |
| Raw prices remain unchanged by adjustment | **PASS** | 6c |
| Split adjustments | **PASS** | 6, 6c |
| Bonus adjustments | **PASS** | 6, 6c |
| Dividend total-return adjustments | **PASS** | 6, 6c |
| Rights TERP adjustments | **NOT VERIFIED** | 6, 6c |
| Demerger adjustments | **NOT VERIFIED** | 6, 6c |
| Multiple actions on one ex-date | **PASS** | 6c |
| Revised or withdrawn actions not duplicated | **PASS** | 6c |
| Share capital (MCAP) reconciliation | **PASS** (0 mismatches; ETFs and dates before 2024-02-01 not covered) | 6b |
| SHRIRAMFIN 2025-01-10 | **PASS** (split 10→2 from NSE's MCAP; series continuous) | 6a |
| Corporate-action completeness | **FAIL** (3 unexplained errors; capital reductions not adjusted) | 6a, 6b |
| NSE corporate-actions export (CF-CA) import path | **NOT VERIFIED** (no genuine file) | 6c |
| NIFTY 50 membership and backtest gate | **PASS** | 7, 8 |
| Quality report 2023 | **PASS** (0 errors) | 9 |
| Quality report 2024 | **FAIL** (BESTAGRO) | 9 |
| Quality report 2025 | **PASS** (0 errors) | 9 |
| Quality report 2026 | **FAIL** (GRAUWEIL, LANCER) | 9 |
| Tests from a clean clone, and CI | **PASS** | 10 |

## Data used

| Item | Value |
|---|---|
| Verification run | 2026-12-03, cloud session, local PostgreSQL database `aura_real` |
| Price source | NSE archive `nsearchives.nseindia.com`, legacy `cm{DD}{MON}{YYYY}bhav.csv.zip` and UDiFF `BhavCopy_NSE_CM_0_0_0_{YYYYMMDD}_F_0000.csv.zip` |
| Corporate-action source | NSE's daily book-closure file `Bc{DDMMYY}.csv` inside the official `PR{DDMMYY}.zip` bundle (`nsearchives.nseindia.com/archives/equities/bhavcopy/pr/`) |
| Face values (rights issue price) | NSE `EQUITY_L.csv` (`nsearchives.nseindia.com/content/equities/`), downloaded 2026-12-03 |
| Index constituents | `ind_nifty50list.csv` from niftyindices.com, valid on 2026-12-03 |
| Index change history | NSE Indices press releases (`www.niftyindices.com/Press_Release/…`), 132 PDFs read, listed in `reference/nifty50_changes.csv` |
| Share capital (face value, issue size) | NSE's `MCAP{DDMMYYYY}.csv` in the same PR bundle. It is present in every bundle from 2024-02-01 (704 sessions to 2026-12-03, 1,878,986 rows). It is absent from all 246 bundles of 2023 and the 22 of January 2024, which were all downloaded and checked |
| Announcements | NSE's `An*.txt`, `Bm*.txt` and `etf*.csv` files in the PR bundles, read for the dates of each unexplained event |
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
| Rights | **NOT VERIFIED** (computed, mostly not checkable) | The issue price is face value + premium, with the face value taken from the next split's "from" value or else from NSE's equity list. 155 of 171 rights now have an issue price (5 of them are priced at or above the market and need no adjustment). Where the effect is large enough to check against prices, **23 agree and 2 disagree** (GANGAFORGE 2026-07-02 and PRAXIS 2023-05-30, both small caps). For GANGAFORGE, MCAP shows the share count growing 2.5× on the ex-date, exactly 3:2, but the close moved only 1.05×. `get_prices` refused this stock until defect 18 was fixed. 19 rights stay unresolved (no issue price, or issue price at or above the market) and are not adjusted. 127 are below 1.2× and cannot be told apart from a normal day's move. The 4 NIFTY 50 rights (GRASIM, TATACONSUM, UPL, ADANIENT) give factors of 1.004–1.042, each consistent with the observed move |
| Demergers | **NOT VERIFIED** (method consistent with NSE Indices) | NSE runs a Special Pre-Open Session on a demerger's ex-date. The press releases (e.g. Siemens, Tata Motors, Raymond) say so, and NSE Indices value the spun-off entity at the previous close minus the discovered price. The ex-date open is that price. RELIANCE 2023-07-20: open 2,580, so the spun-off value is 2,841.85 − 2,580 = 261.85 (the widely reported JFS price, not found in a downloaded official document). 36 demerger ratios agree with the price move and 13 are too small to check |
| Ex-date when the Bc file gives only a record date | **PASS** (old assumption **refuted** and replaced) | For the 6,008 actions where NSE published both dates: when the record date is a trading session, ex = record in 5,493 of 5,641 cases (97.4%); the other 148 have ex one session earlier, clustered on settlement holidays and Muhurat or special sessions (e.g. 2023-08-16, 2024-09-16, 2024-11-01, 2025-09-05). When the record date is not a session (367 cases), ex = the last session before it in 357. So "ex = record date (T+1)" is wrong for 8.5% of actions. Now the ex-date comes from any Bc file that publishes it. Only 31 actions never have one (27 mergers or capital reductions, 2 consolidations, 1 demerger, 1 other); these fall back to the record date and are marked `needs_review` |
| **Completeness of the Bc file** | **FAIL** (the Bc file alone is incomplete) | The Bc file does not list every corporate action. The Bc files around 2025-01-10 have rows for other companies' splits but none for **SHRIRAMFIN**, a NIFTY 50 member. Section 6a covers each of the 24 drops found on 2026-12-03, and section 6b covers what other sources were added and what still cannot be detected |

**PREVCLOSE is not adjusted by NSE.** At about 98% of share-count ex-dates in 2023–2026,
the bhavcopy's PREVCLOSE is the previous raw close. For example, WIPRO on 2024-12-03 had
PREVCLOSE 584.55 and close 291.65. Phase 1 code had assumed the opposite: it cross-checked
ratios and adjusted rights and demergers from an "exchange-adjusted PREVCLOSE". That
assumption came from synthetic data only. The real data refuted it, and the code now uses
the raw price move (see defects 7 and 8).

### 6a. The 24 probable missing actions, one by one

On 2026-12-03, the quality run listed 24 `probable_unrecorded_action` errors: falls of
more than 40% with no recorded action. Each was checked against official NSE files.

**Sources:**
- **MCAP:** NSE's daily face value and issue size, in the PR bundle from 2024-02-01.
- **Announcements:** NSE's `An*.txt`, `Bm*.txt` and `etf*.csv` files in the PR bundles.
- **Bhavcopy ISIN:** the ISIN column of the bhavcopy.

Rows from announcements are in `reference/corporate_actions_supplement.csv`. Each row
quotes its evidence.

| Date | Symbol | Finding | Evidence | Now held as |
|---|---|---|---|---|
| 2023-03-02 | 360ONE | bonus 1:1 + split 2→1 (4×) | An160223: "Record date for the purpose of Bonus & Split/Subdivision is 02-Mar-2023"; ISIN INE466L01020 → …038 | supplement, applied |
| 2023-08-01 | KAMOPAINTS | bonus 1:1 | An300623: record date 01-Aug-2023; An280623 ratio 1:1 | supplement, applied |
| 2023-08-03 | NINSYS | bonus 4:5 (1.8×) | An200623: ratio 4:5; no record-date announcement found, ex-date from the price move | supplement, `needs_review` (applied: prices confirm) |
| 2024-01-11 | ESSENTIA | bonus 1:1 | An010124: record date 11-Jan-2024; An281123 ratio 1:1 | supplement, applied |
| 2024-01-29 | DOLPHIN | split 10→1 | An081223: "subdivision of 4000458 equity shares of 10 each into 40004580 equity shares of 1 each"; new ISIN on 29-Jan | supplement, `needs_review` (applied) |
| 2024-02-02 | HDFCNIFBAN, HDFCSENSEX | ETF unit split 1:10 | new ISIN; ~10× fall while same-index ETFs moved < 1% (e.g. AXISBNKETF 1.002×, SENSEXIETF 0.994×) | supplement, `needs_review` (applied) |
| 2024-03-01 | AUTOIETF, LOWVOLIETF, NV20IETF, PVTBANIETF | ETF unit split 1:10 | same evidence (AUTOBEES 0.979×, KOTAKLOVOL 0.991×, NV20BEES 0.989×, NPBET 0.981×) | supplement, `needs_review` (applied) |
| 2024-04-18 | SBGLP | split 10→1 | MCAP face value 10 → 1, issue size ×10; price 9.82× | MCAP action, applied |
| 2024-05-31 | DAVANGERE | split 10→1 | MCAP 10 → 1, ×10; price 10.0× | MCAP action, applied |
| 2024-06-14 | KAMOPAINTS | split 5→1 | MCAP 5 → 1, ×5; price 4.85× | MCAP action, applied |
| 2024-11-08 | MOTISONS | split 10→1 | MCAP 10 → 1, ×10; price 9.85× | MCAP action, applied |
| 2024-11-12 | WEL | split 10→1 | MCAP 10 → 1, ×10; price 9.93× | MCAP action, applied |
| 2024-11-29 | RPEL | bonus 1:1 | MCAP issue size exactly ×2.000, face value unchanged; price 1.97× | MCAP action (inferred bonus), applied |
| **2025-01-10** | **SHRIRAMFIN** | **split 10→2 (5×)** | **MCAP09012025 → MCAP10012025: face value 10.00 → 2.00, issue size 376,058,777 → 1,880,293,885 (exactly 5×); ISIN INE721A01013 → …047; price 4.96×** | **MCAP action, applied** |
| 2025-02-07 | AGIIL | split 10→5 | MCAP 10 → 5, ×2; price 1.98× | MCAP action, applied |
| 2025-04-24 | NAVKARURB | bonus 3:2 (2.5×) | MCAP issue size ×2.5, face value unchanged; price 2.42× | MCAP action (inferred bonus), applied |
| 2025-05-09 | NAVKARURB | split 2→1 | MCAP 2 → 1, ×2; price 1.93× | MCAP action, applied |
| 2026-06-02 | SETCO | **not a share-count action** | interim dividend Rs 13 (Bc), ex-date 02-Jun: 28.62 − 13 = 15.62 vs close 15.93; MCAP share count unchanged | reported as `large_dividend_drop` (info); a true price fall, removed only in total-return mode |
| 2026-04-20 | **GRAUWEIL** | **unresolved** | No trade from 2023-10-25 until 2026-04-20 (908 days). Not in any bhavcopy series or MCAP file during the gap. No announcement found in the PR bundles. Same ISIN | **error** |
| 2026-08-17 | **LANCER** | **unresolved** | No trade from 2023-04-28 until 2026-08-17 (1,207 days). 149.70 → 11.07 (13.5×), same ISIN. MCAP now shows face value 5 and 353,263,718 shares, but there is no MCAP before the suspension to compare with. No announcement found | **error** |

**SHRIRAMFIN's adjusted series (real data):**

| Date | Raw close | Factor | Adjusted |
|---|---|---|---|
| 2025-01-09 | 2,809.85 | 0.2 | 561.97 |
| 2025-01-10 | 532.00 | 1.0 | 532.00 |

The day-on-day move is −5.3%, a real fall, and the series follows the stock across its
ISIN change.

**Errors exposed by the stricter checks, and their resolution:**

- **HDFC ETF splits hidden by truncated Bc rows.** Bc rows whose purpose NSE cut off
  ("FV SPLT FRM RS 299.92 TO", no new value) used to hide five HDFC ETF splits on
  2023-10-20, plus HDFCNIFIT and HDFCPVTBAN on 2024-02-02. A split with no ratio now
  explains nothing (defect 15). All seven were 1:10 unit splits, proved the same way as
  above (same-index ETFs moved < 1%), and are in the supplement.
- **BESTAGRO, 2024-04-10: new error, unresolved.** The stock last traded on 2023-07-26 at
  1,163.50. It returned 259 days later with NSE PREVCLOSE 667.40 and close 675.05, so
  NSE had adjusted the previous close by 1.743× for an action no reachable file records.
  The old check compared only with PREVCLOSE and missed it (defect 16).

**Recorded on two dates, applied once.** Some consolidations were recorded by Bc and
MCAP on different dates: VERTOZ (Bc ex 2025-06-25, next trade 2025-07-11), SHEKHAWATI
(Bc 2024-08-28, next trade 2024-09-10) and CCAVENUE (Bc record date 2026-10-13, no
ex-date, next trade 2026-10-19). Trading was suspended between the two dates. Each is now
matched as one event, not applied twice (defect 14).

### 6b. Completeness beyond price-based detection

The price check cannot show completeness. It only sees falls of more than 40%, and a 1:4
bonus (20%) or a 1:2 bonus (33%) moves less than that. These sources and checks were
added:

| Source / check | What it detects | Coverage | Real-data result |
|---|---|---|---|
| **MCAP reconciliation** (`aura reconcile share-capital`) | every change in face value or issue size between sessions, in both directions: changes with no recorded action, and recorded actions with no change | equities from 2024-02-01; ETFs are not in MCAP | 4,797 changes: see the breakdown below |
| `isin_change_unexplained` (warning) | a new ISIN with no recorded split, bonus or consolidation | all years, all series | 313 ISIN changes per symbol and series (2023: 64, 2024: 106, 2025: 71, 2026: 72); 6 unexplained, all in 2025–2026 (below) |
| `probable_unrecorded_action` (error), now also against the last traded close | falls > 40%, including across suspensions | all years | 3 errors (section 9) |
| `duplicate_action_across_sources` (error) | the same event from two sources | all | 0 |

**The 4,797 MCAP changes:**

- **Matched by a recorded action (276).** The multiplier agrees within 2%; for a split
  with ESOP allotments, the face-value ratio agrees.
- **Matched by NSE's adjusted PREVCLOSE (1).** UEL bonus 17:25, 2025-05-30: issue size
  grew only 1.36×, but PREVCLOSE 270.65 = 454.65 / 1.68. This fits shareholders waiving
  part of their entitlement.
- **Added as `nse_mcap` actions (10).** These are the MCAP rows in section 6a.
- **Recorded share-count actions with no MCAP change (0).**
- **Recorded share-count actions on ETFs, which are not in MCAP (22).**
- **Rights, mergers and other recorded actions (78).** The issue size grew near one of
  these.
- **Issue size grew ≥ 1.2× with no recorded action and no matching price move (121,
  `info`).** These are QIPs, preferential and merger allotments. They do not change the
  price per share, so they need no adjustment. They are listed so a missed bonus would
  still be visible.
- **Mismatches (0). Face-value changes without price confirmation (0).**

**The 6 `isin_change_unexplained` warnings:**

- **HDFCLIQUID, 2025-02-28.** "CHANGE IN ATTRIBUTE"; the price did not move.
- **Five relistings after a capital reduction:** SUMEETINDS 2025-06-19, EASTSILK
  2025-08-18, BURNPUR 2026-08-11, MBECL 2026-09-01 and MELSTAR 2026-11-04.
  - MCAP shows the share count cut 5–20×, for example SUMEETINDS 103,642,389 → 5,265,136.
  - NSE resets the base price (PREVCLOSE 10.00 or 1.00).
  - The Bc files record only "CAPITAL REDUCTION", which is kept as `needs_review` and is
    not adjusted.
  - Price series across these dates are not comparable. This is listed as an unresolved
    limitation.

**What still cannot be detected:**

| Period / instrument | Share-count change smaller than 40% (e.g. 1:2 or 1:4 bonus) missing from Bc |
|---|---|
| 2024-02-01 onward, equities | detected by MCAP (issue size) |
| 2023-01-01 to 2024-01-31, equities | detected only if the ISIN changed (face-value change); **a bonus with no ISIN change and a move under 40% is not detectable** without NSE's export |
| ETFs, any date | detected only if the ISIN changed or the move exceeded 40% |
| Suspended stocks | an action during a suspension shows up as a jump on resumption; without MCAP from before the suspension the ratio cannot be determined (BESTAGRO, GRAUWEIL, LANCER) |

### 6c. Adjustment pipeline end to end

Two kinds of evidence were used:

- **Tests** run actions resolved from Bc text through `adjust_prices`, using real
  bhavcopy prices (`tests/test_adjustment_pipeline.py`, `tests/test_share_capital.py`).
- **Real-data runs** use `get_prices` on the real database for all 550 securities that
  have a split, bonus, consolidation, rights issue or demerger.

| Item | Status | Evidence |
|---|---|---|
| Raw prices remain unchanged | **PASS** | An md5 over all 2,271,647 rows of `eod_prices_raw` (`b0dec29e…`) is identical before and after `get_prices` in split and total-return modes for 16 securities with complex histories, including SHRIRAMFIN, CGCL, LAL, 360ONE, UEL, GANGAFORGE, VERTOZ, CCAVENUE and NAVKARURB. `adjust_prices` does not modify its input (test on CGCL's real prices). Adjustment never writes to the database |
| Split-adjusted prices correct | **PASS** | 202 Bc splits agree with the price move (section 6). 550 securities adjusted, 0 failures. The only remaining moves beyond 40% in a split-adjusted close are the unresolved BESTAGRO and LANCER, plus UEL 2024-05-27 (below). SHRIRAMFIN is continuous (section 6a) |
| Bonus adjustments correct | **PASS** | 182 Bc bonuses agree with prices. The MCAP issue size matches all recorded bonuses since 2024-02 except UEL, which NSE's PREVCLOSE explains |
| Dividend total-return adjustments correct | **PASS** | HDFCBANK 2024-05-10 hand-check: factor 0.986528 = 1 − 19.50 / 1447.50, with real prices in a test. Dividends needing review are no longer applied (defect 17) |
| Rights TERP adjustments correct | **NOT VERIFIED** | The formula is tested on ADROITINFO's real prices: rights 3:2, issue price 15, TERP 20.78, factor 0.7056. Prices agree for 23 and disagree for 2 (section 6). There is no independent TERP figure to compare with |
| Demerger adjustments correct | **NOT VERIFIED** | The Special Pre-Open price method is tested on RELIANCE's real prices: 2,580 / 2,841.85. UEL's demerger on 2024-05-22 (`needs_review`, no ex-date) cannot be valued: there was no trade until 05-27, when the price **rose** 3.7×. It is left unadjusted and listed |
| Multiple actions on one ex-date | **PASS** | CGCL 2024-03-05 split 2→1 + bonus 1:1 (real prices, combined 4×, MCAP issue ×4.000). 360ONE 2023-03-02 (4×). LAL 2024-03-28 (split 10× + bonus 1.545×, MCAP issue ×15.45) |
| Revised and withdrawn actions not duplicated | **PASS** | HAL's revised ex-date, POWERMECH's relisting and withdrawn listings each give one adjustment (tests built from the real Bc patterns). Events held by two sources are applied once, and the quality run reports 0 duplicates across sources. VERTOZ, SHEKHAWATI and CCAVENUE are matched to MCAP as one event each |
| NSE export (CF-CA) path | **NOT VERIFIED** | Validation, read-only parsing and reconciliation are tested on hand-written CSV text. **No genuine export was available** |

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

Run on 2026-12-04 after the fixes and the new sources (`aura quality --start … --end …`
for each calendar year). No threshold was changed and no warning was suppressed.

| Range | Result | Errors | Warnings | Info |
|---|---|---|---|---|
| 2023 | **PASSED** (exit 0) | 0 | 302 | 144 |
| 2024 | **FAILED** (exit 1) | 1 `probable_unrecorded_action` | 376 | 179 |
| 2025 | **PASSED** (exit 0) | 0 | 288 | 115 |
| 2026 (to 12-03) | **FAILED** (exit 1) | 2 `probable_unrecorded_action` | 326 | 136 |

On 2026-12-03 the four years had 24 errors (all `probable_unrecorded_action`). Section 6a
gives the resolution of each.

**Remaining errors (3), as the report prints them:**

- **2024-04-10 BESTAGRO:** close 675.05 vs last traded close 1163.5 (NSE previous close
  667.4) (1.72×). First session after 259 days without trading (last traded 2023-07-26).
- **2026-04-20 GRAUWEIL:** close 68.16 vs previous close 115.6 (1.7×). First session after
  908 days (last traded 2023-10-25).
- **2026-08-17 LANCER:** close 11.07 vs previous close 149.7 (13.5×). First session after
  1,207 days (last traded 2023-04-28).

**Warnings, by check:**

| Check | 2023 | 2024 | 2025 | 2026 | What they are |
|---|---|---|---|---|---|
| `extreme_move` | 169 | 251 | 195 | 197 | Moves beyond 20% with no recorded action: real events such as the ADANIENT fall in Feb 2023, first sessions of new listings, and rights-entitlement (`-RE`) symbols |
| `corporate_action_needs_review` | 71 | 72 | 46 | 39 | Mergers, capital reductions, withdrawn listings, amounts that can't be parsed, demergers, and supplement rows inferred from prices |
| `missing_days` | 61 | 53 | 44 | 87 | Symbols absent from sessions within their trading life (suspensions or series moves) |
| `isin_change_unexplained` | 0 | 0 | 3 | 3 | HDFCLIQUID, plus five relistings after a capital reduction (section 6b) |
| `unrecorded_corporate_action` | 1 | 0 | 0 | 0 | TVVISION 2023-10-12: NSE adjusted PREVCLOSE (1.569×) with no Bc listing |

**Info, by check:**

| Check | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|
| `missing_days` (short gaps) | 142 | 85 | 72 | 92 |
| `archive_reupload` (section 4) | 2 | 47 | 0 | 1 |
| `share_capital_action_supplied` | — | 6 | 4 | 0 |
| `share_capital_issue_change_unexplained` | — | 41 | 38 | 42 |
| `share_capital_partial_entitlement` (UEL) | — | 0 | 1 | 0 |
| `large_dividend_drop` (SETCO) | 0 | 0 | 0 | 1 |

### 10. Tests and CI: PASS

- **Fresh clone and install.** A fresh clone of `claude/funny-tesla-tho6av` at `99171ac`
  was installed in a clean virtual environment with `pip install -e ".[dev]"`. Then
  `pytest --cov=aura` ran against an empty PostgreSQL test database: **162 passed, 87% line
  coverage**.
- **GitHub Actions.** The `tests` workflow succeeded for `99171ac` (run 47285639411), as
  for every earlier commit of this verification.
- **New tests for the adjustment pipeline.**
  - `tests/test_adjustment_pipeline.py` (13 tests) uses real prices: CGCL, HDFCBANK,
    ADROITINFO, RELIANCE, GANGAFORGE.
  - `tests/test_share_capital.py` (12 tests) uses real MCAP values: SHRIRAMFIN, VERTOZ,
    UEL, CCAVENUE.
  - `tests/test_nse_export.py` (10 tests) tests the format only and says so in its header.
- **Regression tests built from real data.** Many tests reproduce genuine NSE lines or
  prices. They test behaviour; they are not evidence of real-data validation, which is
  recorded in sections 1–9.
- **Diff review.** The commits hold code, tests, docs and `reference/` CSVs only. Every
  supplement row cites the NSE file it comes from. No downloaded data, generated reports,
  logs, `.env` or credentials are tracked. No synthetic data is presented as a real-data
  result.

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
14. **One consolidation, two dates.** When NSE suspends trading around a consolidation, the Bc ex-date falls in the gap and MCAP shows the change on the next session (VERTOZ, SHEKHAWATI, CCAVENUE). Matching now spans the gap, so these are not added a second time.
15. **Actions that resolve to nothing explained price falls.** A split with no ratio (a Bc purpose NSE truncated) or an `other` action silenced `probable_unrecorded_action`. It hid seven HDFC ETF unit splits.
16. **Falls across a suspension were missed.** The check compared only with PREVCLOSE, which NSE resets after a long suspension. It now also compares with the last traded close (BESTAGRO).
17. **Dividends needing review were applied** in total-return mode. They no longer are.
18. **The already-adjusted guard refused rights and demergers** (GANGAFORGE). It now raises only for splits, bonuses and consolidations, where a wrong ratio is unambiguous.
19. **The export parser skipped rows with no ex-date.** They now use the record date and are marked `needs_review`; a row with no date at all is listed as unusable, never dropped silently.
20. **`ingest_corporate_actions` could write into the real data directory** when called without settings (it did so once from a test; the file was deleted and the database checked: no synthetic rows). Settings are now required.

## Limitations

- **The corporate-action record is not proven complete** (sections 6a and 6b).
  - The Bc file misses actions.
  - MCAP covers equities only, and only from 2024-02-01.
  - Before that date, a bonus or split that moved the price by less than 40% and did not change the ISIN cannot be detected.
  - ETFs are covered only through ISIN changes and large moves.
  - The absence of errors in 2023 and 2025 does not prove those years complete.
- **NSE's corporate-actions export** (`CF-CA-equities.csv`) would close most of this gap. It cannot be reached from this environment, so its import path is **NOT VERIFIED**.
- **Capital reductions are not adjusted.** SUMEETINDS, EASTSILK, BURNPUR, MBECL and MELSTAR relisted with fewer shares and a reset base price. A backtest across those dates compares unlike prices.
- **Rights and demergers rest on a method, not independent figures** (section 6).
  - 19 rights have no usable issue price and are not adjusted.
  - UEL's 2024 demerger is not adjusted.
- **Some supplement rows rest on price evidence, and are held as `needs_review`.** NINSYS's ex-date and the ETF unit splits are inferred from the price move and the new ISIN, because no ex-date announcement was found.
- **NIFTY 50 history starts on 2023-01-01.** Earlier dates are refused until the change list is extended from older press releases.
- **No third-party price source was used.** Prices were cross-checked against NSE's own separate price file (`Pd*.csv`), which is independent of the bhavcopy parser but not of NSE.
- **The holiday list was not read from NSE's holiday page** (unreachable). Holidays are verified from price continuity instead.
- **The default ingest skips weekends.** Special weekend sessions are found by the continuity check and must be fetched with `--include-weekends`; seven were found this way.

## What is needed to approve Phase 1

1. **Download NSE's corporate-actions export.** On a computer whose browser can open
   `www.nseindia.com`, export Equity → Corporate Actions for 2023-01-01 to 2026-12-03
   (`CF-CA-equities.csv`). Save it as `data/manual/CF-CA-equities.csv`, or attach it to
   this conversation.
2. **Load and reconcile it.** The file is validated first and archived unchanged. Rows
   already held are not inserted again, and conflicts are stored as `needs_review`.

   ```bash
   aura ingest corporate-actions data/manual/CF-CA-equities.csv
   ```

   ```bash
   aura reconcile share-capital
   ```

   Read `reports/ca_export_validation.txt` and `reports/ca_export_reconciliation.csv`.
   This also verifies the export path against a genuine file.
3. **Resolve the three remaining errors.** For each of BESTAGRO, GRAUWEIL and LANCER,
   either:
   - the export records the action; or
   - an NSE notice shows the stock resumed trading with price discovery and no share-count
     change. That would explain the error, and it would be recorded as such.

   If neither is available, the error stays.
4. **Decide on capital reductions** (the five relistings in section 6b): adjust them as a
   consolidation using the export's ratio, or exclude the affected dates from backtests.
5. **Re-run `aura quality` for each year.** Each must report 0 errors, or each remaining
   error must be explained by an official document.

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
aura ingest mcap --start 2024-02-01 --end 2026-12-03
```

```bash
aura ingest corporate-actions-supplement reference/corporate_actions_supplement.csv
```

```bash
aura reconcile share-capital
```

```bash
aura quality --start 2023-01-01 --end 2023-12-31
```

Repeat `aura quality` for 2024, 2025 and 2026 (to 2026-12-03).
