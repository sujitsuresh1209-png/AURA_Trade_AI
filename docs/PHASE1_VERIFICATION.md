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

**Verdict: RESTRICTED APPROVAL RECOMMENDED for the NIFTY 50 research universe only.**
Phase 1 is not approved for the market as a whole, and this document does not claim that
the whole market-data system is validated. Approval itself is the user's decision.

The user's decisions of 2026-12-05 (section 6e):

1. **Accepted:** the enforced exclusions of BESTAGRO, GRAUWEIL, LANCER, the 13
   capital-reduction relistings and UEL's unvalued demerger. They stay documented as
   excluded. Their quality errors are not suppressed: the 2024 and 2026 quality reports
   still FAIL (section 9).
2. **Required before approval, now done:**
   - PRAXIS and GANGAFORGE investigated;
   - all 180 rights issues accounted for individually;
   - every NIFTY 50 constituent with an unverified rights issue or demerger identified;
   - every unverified or unresolved event restricted in code;
   - the eligibility check run for every session from 2023-01-02 to 2026-12-03.

**NIFTY 50 result (section 8a).**
- All 972 sessions pass the per-session checks: verified membership; a price for every
  listed member; no member inside a listed discontinuity.
- Four demerged companies were index members before they listed (106 sessions). They are
  reported as not tradable, not as missing data.
- Five member events are unverified: GRASIM and ADANIENT rights; ITC, TATAMOTORS and
  HINDUNILVR demergers. `get_prices` and the backtest gate refuse any range that spans one
  of them.
- The full 2023-2026 range is therefore **refused**. Six ranges are accepted, and the gate
  re-checked each of them.

**Restrictions that come with this recommendation:**
- the NIFTY 50 universe only;
- backtests confined to the ranges the gate accepts;
- demerger and rights adjustments stay NOT VERIFIED unless independently validated.

A broader universe needs further validation (section 6e, Limitations).

## Status summary

| Validation | Status | Where |
|---|---|---|
| Price ingestion, file formats, holidays, publication times, data integrity | **PASS** | sections 1–5 |
| NSE export file validation (headers, encoding, dates, 9,283 rows, duplicates, series, coverage) | **PASS** | 6d step 1 |
| NSE export reconciliation (Bc, MCAP, announcements, ETF evidence; source attribution; no double adjustment) | **PASS** | 6d step 2 |
| Export import into a clean database | **PASS** (full rebuild from raw files: identical raw prices, actions, adjusted series and errors) | 10 |
| Raw prices remain unchanged by adjustment | **PASS** | 6c, 10 |
| Split adjustments | **PASS** | 6, 6d step 4 |
| Bonus adjustments | **PASS** | 6, 6d step 4 |
| Dividend total-return adjustments | **PASS** | 6, 6d step 4 |
| Rights TERP adjustments | **NOT VERIFIED** as a whole. All 180 accounted for: 61 verified (26 by prices, 35 by the company's announcement), 11 need no adjustment, 108 unverified or unresolved and **restricted in code** | 6e |
| Demerger adjustments | **NOT VERIFIED** as a whole. RELIANCE 2023 verified by the JIOFIN listing price; 52 others unverified or unresolved and **restricted in code**; 3 have no effect | 6e |
| Capital reductions | **Excluded** (13 insolvency relistings, enforced) | 6d |
| Multiple actions on one ex-date | **PASS** | 6c, 6d step 4 |
| Revised or withdrawn actions not duplicated | **PASS** | 6c, 6d step 4 |
| ISIN changes | **PASS** (every change explained or excluded) | 6d step 4 |
| Share capital (MCAP) reconciliation | **PASS** (0 mismatches; ETFs and dates before 2024-02-01 not covered) | 6b |
| BESTAGRO 2024-04-10, GRAUWEIL 2026-04-20, LANCER 2026-08-17 | **FAIL** (unexplained by NSE records; excluded from backtests, enforced) | 6d step 3 |
| HDFCLIQUID ISIN change, 19 earlier unresolved rights, UEL demerger | **Resolved** (UEL excluded) | 6d step 3 |
| Corporate-action completeness | **NOT VERIFIED** beyond NSE's own records. For equities 2023-01-02 to 2026-11-30, the export and Bc are reconciled with every difference classified; ETFs rely on Bc and ISIN changes | 6b, 6d |
| NIFTY 50 membership and backtest gate | **PASS** (no index member crosses a listed break) | 7, 8, 6d |
| Quality report 2023 | **PASS** (0 errors) | 9 |
| Quality report 2024 | **FAIL** (BESTAGRO, excluded) | 9 |
| Quality report 2025 | **PASS** (0 errors) | 9 |
| Quality report 2026 | **FAIL** (GRAUWEIL, LANCER, excluded) | 9 |
| PRAXIS 2023 and GANGAFORGE rights discrepancies | **Investigated**: inputs confirmed, the market did not move by TERP; both restricted | 6e |
| No unverified or unresolved adjustment can enter a backtest silently | **PASS** (enforced in `get_prices` and the backtest gate; regression tests) | 6e, 8a |
| NIFTY 50 eligibility, every session 2023-01-02 to 2026-12-03 | **PASS** per session (972 of 972). Full range **refused** (5 unverified events); 6 accepted ranges | 8a |
| Every normal backtest entry point uses the enforced restrictions | **PASS**: one entry point, `load_backtest_data`; bypasses fail an architecture test | 8b |
| Integration tests on the genuine database (accepted range, GRASIM, ITC, TATAMOTORS, discontinuity, not yet listed, after-end actions, six ranges) | **PASS** (24 of 24) | 8b |
| Tests from a clean clone, and CI | **PASS** (224 tests, 87% coverage; CI green; lint unchanged, new files clean) | 10 |

## Data used

| Item | Value |
|---|---|
| Verification run | 2026-12-03, cloud session, local PostgreSQL database `aura_real` |
| Price source | NSE archive `nsearchives.nseindia.com`, legacy `cm{DD}{MON}{YYYY}bhav.csv.zip` and UDiFF `BhavCopy_NSE_CM_0_0_0_{YYYYMMDD}_F_0000.csv.zip` |
| Corporate-action source | NSE's daily book-closure file `Bc{DDMMYY}.csv` inside the official `PR{DDMMYY}.zip` bundle (`nsearchives.nseindia.com/archives/equities/bhavcopy/pr/`) |
| Corporate-actions export | NSE's `CF-CA-equities.csv` (Equity → Corporate Actions, 01-01-2023 to 03-12-2026), downloaded by the user and provided on 2026-12-04; SHA-256 `c7ef167c…8073`, 9,283 rows. Kept unchanged in `data/manual/` and archived in `data/raw/nse/ca_export/` |
| Face values (rights issue price) | NSE's MCAP files: the face value on the last MCAP session before the ex-date, or walked back from the first MCAP session through recorded splits (`aura.data.face_value`). `EQUITY_L.csv` and the export give only today's face value and are not used for pricing |
| Index constituents | `ind_nifty50list.csv` from niftyindices.com, valid on 2026-12-03 |
| Index change history | NSE Indices press releases (`www.niftyindices.com/Press_Release/…`), 132 PDFs read, listed in `reference/nifty50_changes.csv` |
| Share capital (face value, issue size) | NSE's `MCAP{DDMMYYYY}.csv` in the same PR bundle. It is present in every bundle from 2024-02-01 (704 sessions to 2026-12-03, 1,878,986 rows). It is absent from all 246 bundles of 2023 and the 22 of January 2024, which were all downloaded and checked |
| Announcements | NSE's `An*.txt`, `Bm*.txt` and `etf*.csv` files in the PR bundles, read for the dates of each unexplained event |
| Not reachable | `www.nseindia.com` returns HTTP 403 (Akamai) to scripted clients from this environment. The corporate-actions export was therefore downloaded by the user; the holiday page could not be used. BSE data was not used |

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
| 2026-04-20 | **GRAUWEIL** | **unresolved** | No trade from 2023-10-25 until 2026-04-20 (908 days). Not in any bhavcopy series or MCAP file during the gap. No announcement found in the PR bundles. Same ISIN. **Update 2026-12-04:** a BSE-listed stock permitted to trade on NSE; NSE's top-losers file lists the move as −41.04% (section 6d) | **error**, excluded from backtests |
| 2026-08-17 | **LANCER** | **unresolved** | No trade from 2023-04-28 until 2026-08-17 (1,207 days). 149.70 → 11.07 (13.5×), same ISIN. MCAP now shows face value 5 and 353,263,718 shares, but there is no MCAP before the suspension to compare with. No announcement found. **Update 2026-12-04:** permitted to trade (BSE-listed); NSE top-losers file −92.61%; no export row (section 6d) | **error**, excluded from backtests |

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
  NSE had reset the previous close by 1.743× (the old check compared only with
  PREVCLOSE and missed it, defect 16). **Update 2026-12-04:** BESTAGRO was a BSE-listed
  stock permitted to trade on NSE; the export and Bc record no action in the gap, and the
  2026 split and bonus are a later, separate event. Excluded from backtests (section 6d).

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

- **HDFCLIQUID, 2025-02-28.** "CHANGE IN ATTRIBUTE": a change from a daily-dividend plan
  (NAV fixed at Rs 1000) to a growth plan; the price did not move. Resolved (section 6d).
- **Five relistings after a capital reduction:** SUMEETINDS 2025-06-19, EASTSILK
  2025-08-18, BURNPUR 2026-08-11, MBECL 2026-09-01 and MELSTAR 2026-11-04.
  - MCAP shows the share count cut 5–20×, for example SUMEETINDS 103,642,389 → 5,265,136.
  - NSE resets the base price (PREVCLOSE 10.00 or 1.00).
  - The Bc files record only "CAPITAL REDUCTION", which is kept as `needs_review` and is
    not adjusted.
  - Price series across these dates are not comparable. **Now excluded:** listed in
    `reference/price_discontinuities.csv` with eight more relistings found under new
    symbols, and enforced by `get_prices` and the backtest gate (section 6d).

**What still cannot be detected:**

| Period / instrument | Share-count change smaller than 40% (e.g. 1:2 or 1:4 bonus) missing from Bc |
|---|---|
| 2024-02-01 onward, equities | detected by MCAP (issue size) |
| 2023-01-01 to 2024-01-31, equities | **now covered by NSE's export** (section 6d), reconciled with Bc; before the export, only ISIN changes and moves over 40% were detectable |
| ETFs, any date | detected only if the ISIN changed or the move exceeded 40% |
| Stocks only permitted to trade on NSE (BSE-listed) | an action taken while NSE trading was off is recorded only by BSE (BESTAGRO, GRAUWEIL, LANCER: excluded) |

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
| Rights TERP adjustments correct | **NOT VERIFIED** | The formula is tested on ADROITINFO's real prices: rights 3:2, issue price 15, TERP 20.78, factor 0.7056. With MCAP-backed face values, prices agree for 26 of 28 checkable rights (section 6d). There is no independent TERP figure to compare with |
| Demerger adjustments correct | **NOT VERIFIED** | The Special Pre-Open price method is tested on RELIANCE's real prices: 2,580 / 2,841.85. UEL's demerger on 2024-05-22 cannot be valued: there was no trade until 05-27, when the price **rose** 3.7×. It is excluded from backtests (section 6d) |
| Multiple actions on one ex-date | **PASS** | CGCL 2024-03-05 split 2→1 + bonus 1:1 (real prices, combined 4×, MCAP issue ×4.000). 360ONE 2023-03-02 (4×). LAL 2024-03-28 (split 10× + bonus 1.545×, MCAP issue ×15.45) |
| Revised and withdrawn actions not duplicated | **PASS** | HAL's revised ex-date, POWERMECH's relisting and withdrawn listings each give one adjustment (tests built from the real Bc patterns). Events held by two sources are applied once, and the quality run reports 0 duplicates across sources. VERTOZ, SHEKHAWATI and CCAVENUE are matched to MCAP as one event each |
| NSE export (CF-CA) path | **PASS** | Run on the genuine 9,283-row export, into the working database and into a clean one (sections 6d and 10) |

### 6d. NSE corporate-actions export (CF-CA-equities.csv)

The user downloaded NSE's export (Equity → Corporate Actions) and provided it as
`data/manual/CF-CA-equities.csv`. The original upload was named
`CF-CA-equities-01-01-2023-to-03-12-2026.csv`.

```bash
aura ingest corporate-actions data/manual/CF-CA-equities.csv
```

#### Step 1: file validation: PASS

| Check | Result |
|---|---|
| File | 1,160,260 bytes, SHA-256 `c7ef167c803b2bc7d8a2f788a14066d2d9b88dded380c31108b14c9d15dc8073` |
| Unchanged | The upload, `data/manual/CF-CA-equities.csv` (read-only) and the archived copy `data/raw/nse/ca_export/c7ef167c803b2bc7_CF-CA-equities.csv` have the same SHA-256. The parser re-hashes the file after reading it |
| Encoding | UTF-8 with a byte-order mark |
| Header | `SYMBOL, COMPANY NAME, SERIES, PURPOSE, FACE VALUE, EX-DATE, RECORD DATE, BOOK CLOSURE START DATE, BOOK CLOSURE END DATE`. All required columns are present. The ND START/END DATE and ACTUAL PAYMENT DATE columns are absent, and none of them is needed |
| Date format | `DD-Mon-YYYY` (e.g. `02-Jan-2023`); `-` marks a blank. 0 dates fail to parse |
| Record count | **9,283 data rows**, as stated |
| Ex-dates | 2023-01-02 to 2026-11-30; no row has a blank ex-date. The record date is blank (`-`) on 2,744 rows, which use book-closure dates instead |
| Series | EQ 8,663; GS 323 (government securities); IV 235 (InvITs); RR 62 (REITs). No BE or BZ rows: the export lists actions under EQ even while a stock trades in BE |
| Coverage by month | Every month from 2023-01 to 2026-11 has rows. The lowest months are 2024-04 and 2025-12 (34 each). Yearly: 2023 2,586; 2024 2,692; 2025 1,927; 2026 2,078 |
| Missing periods | **None found.** The file name says the range runs to 03-12-2026, but the last ex-date is 30-Nov-2026. The Bc files list no price-affecting action with an ex-date of 1–3 December 2026, so this is not a gap. The export does not cover ETFs (it is an equities export) |
| Exact duplicates | 1: JAMNAAUTO "Annual General Meeting/Dividend - Rs 1.10 Per Share", 21-Jul-2023, on lines 791 and 806. Line 806 is kept as `exact_duplicate`, and the dividend is applied once |
| Revisions inside the file | The export keeps a superseded record next to its revision. AXITA's interim dividend appears on 13-Nov-2023 (first record date) and on 17-Nov-2023 (the revised date, NSE notice An101123). NORBTEAEXP has two EGM rows on one date, which do not affect prices. The export has no withdrawal records |
| Face-value column | **Today's face value, not the one on the ex-date.** SHRIRAMFIN's 2023 dividend rows show 2, but the face value was 10 until the split of 2025-01-10. ABINFRA's rights row shows 1, but MCAP shows 10 on the rights ex-date. The column is stored for reference and never used |
| Symbols | **Today's symbols.** For example, Tata Motors' 2023–2025 rows are under TMPV, and the Bc files use TATAMOTORS. Each row is translated to the symbol traded on its ex-date through the security master (`symbol_at_ex_date`) |

Every row is stored in `ca_export_rows`, with its line number and disposition, so none is
dropped silently:

| Disposition | Rows |
|---|---|
| `actions` (produced one or more actions) | 6,905 |
| `no_price_effect` (AGMs, EGMs, buybacks, interest payments on equity rows) | 1,757 |
| `non_equity_series` (GS, IV, RR) | 620 |
| `exact_duplicate` | 1 |
| `unusable` | 0 |
| **Total** | **9,283** |

EGM wordings with typos are recognised: "Extra Oridinary General Meeting" (CROWN),
"Extra Annual General Meeting" (GBGLOBAL), "Extra- Ordinary General Meeting".

#### Step 2: reconciliation with the Bc files, MCAP, announcements and ETF evidence: PASS

Each export action was compared with the actions already held. Those come from the Bc
files (7,004 actions), the MCAP share-capital actions (10) and the supplement taken from
announcements and ETF evidence (19). Rules:

- **Matching.** Actions match by security (not symbol), action type and value.
- **Dates.** The ex-dates may differ by up to 3 days, or fall before the same first
  trading session for share-count events.
- **Dividends.** These are compared as the total per security and ex-date.
- **Order.** Matching runs in stages (exact, same session, same value, nearby) over all
  records, so a stale record cannot take another record's match.

Source attribution:

- Every held action keeps its `source`.
- Every export row records `reconciliation`, `held_source` and `held_ex_date`.
- An event already held is not inserted again.
- The adjuster applies one source per event: for share-count events, one source per first
  session and type; for dividends, the export's confirmed total replaces the other
  sources' rows on that date.

| Outcome | Count | What happens |
|---|---|---|
| `matched` | 6,796 | Already held; the export confirms it. Nothing inserted |
| `export_only` | 80 | New event, inserted from the export: 74 dividends, 4 rights (LLOYDSENGG, KEEPLEARN, ESSENTIA, BHANDARI; face value from MCAP) and 2 demergers (TVSHLTD 2023-08-24, DALMIASUG 2025-10-31; `needs_review`) |
| `matched_unadjusted_record` | 2 | Capital reductions held from Bc under another date: EASTSILK (export 22-Nov-2024, Bc 30-Nov-2024) and MELSTAR (export 16-Aug-2024, Bc 30-Aug-2024). The export row is attributed to the Bc record and not stored again. Neither record is ever applied |
| `held_only` | 58 | Held, not in the export. 43 ETF splits (the export is equity-only); consolidations KAUSHALYA, SHEKHAWATI and CCAVENUE (confirmed by MCAP); 5 demergers of companies that never traded after the ex-date (TATACOFFEE, UMANGDAIRY ×2, WIMPLAST, GUJGASLTD); dividends NOVARTIND, DTIL, BCG, VIDHIING, COASTCORP and UDAYJEW; and SKIPPER's superseded Rs 194 rights row |
| `export_completes_held` | 3 | Bc text had no readable amount: 3MINDIA 2024-07-05 (Rs 525 + 160 = 685), ANURAS, MARATHON |
| `held_restated` | 2 | The Bc file lists one dividend twice, before and after a share-count change: INDIAGLYCO Rs 10 and Rs 5 across the 10→5 split, and KOTYARK Rs 5 and Rs 0.4545 across a 10:1 bonus. Only the export's single row is applied |
| `confirms_held_needs_review` | 2 | NINSYS bonus 4:5 (2023-08-03; previously inferred from prices) and SOBHA rights 6:47 |
| `matched_same_session` | 1 | DOLPHIN split 10→1. Export ex-date 25-Jan-2024; no trade on 25 or 26 January; the announcement-based record is dated 29-Jan, the first session. Applied once |
| `value_conflict` | 4 | PLASTIBLEN, TRIVENI and SIYSIL: the export amount is blank ("Rs  Per Share"), so the Bc amount is used. FACT 2025-09-19: Bc Rs 0.20 vs export Rs 0.39 (below) |
| `ex_date_conflict` | 1 | MASFIN Rs 3. Export 22-Jan-2024, a market holiday; Bc revised the ex-date to 23-Jan. The Bc row is applied |
| `export_only_beside_matched` | 2 | Stale records next to a matched one of the same security: AXITA 13-Nov-2023 (superseded) and DVL Rs 3 on 12-Sep-2023, which is Dhunseri Tea's (DTIL's) dividend filed under DVL. Stored as `needs_review`, not applied |

Conflicts are stored as `needs_review` and never applied unless prices confirm them. The
quality report lists each as `action_source_conflict` (2023: 3, 2024: 2, 2025: 1).

The export also exposed errors in the Bc files. A Bc relisting with identical text but a
new date had been kept as a second event: PRECAM 18→19 Jul 2024 (17 Jul was a holiday),
LLOYDSENT 22→25 Aug 2025, DIAMINESQ 25→28 Aug 2025 and AXITA 13→17 Nov 2023. The Bc
rebuild now drops the old listing (defect 21). After the fixes, the Bc rebuild gives
7,004 actions, 63 superseded listings, 46 withdrawn and 201 for review. The export added
95 actions, 10 of them `needs_review`. The database now holds 7,128 actions: Bc 7,004,
export 95, announcements 19, MCAP 10.

#### Step 3: the unresolved cases

| Case | Resolution | Evidence | Status |
|---|---|---|---|
| **BESTAGRO 2024-04-10** | **Not a recorded corporate action; excluded from backtests.** Best Agrolife was a BSE-listed company *permitted to trade* on NSE: MCAP category "Permitted" on 2024-04-10. NSE trading stopped after 2023-07-26 and resumed on 2024-04-10, with NSE's base price (PREVCLOSE 667.40) against a last NSE close of 1,163.50. The ISIN stayed INE052T01013, the face value 10 and the issue size 23,644,740. No action is recorded for the gap in the Bc files or the export. NSE's announcement bulletins hold no BESTAGRO filing before 2024-04-10: its filings went to BSE. The export's split 10→1 and bonus 1:2 of **16-Jan-2026** are a separate, later event. They match Bc and MCAP (issue size 354,671,100 = 23,644,740 × 10 × 1.5) and were not used to explain 2024 | bhavcopies, Pd/Pr files, MCAP10042024, An bulletins 2023-01..2026-12, Bc, export | **Excluded** (`unexplained_suspension_jump`) |
| **GRAUWEIL 2026-04-20** | **Not a corporate action on NSE; excluded.** Grauer & Weil is also "Permitted". It had no NSE trade from 2023-10-25 (close 115.60) to 2026-04-20. NSE kept PREVCLOSE 115.60 (no reset) and **NSE's own top-losers file lists the move as −41.04%** (`gl20042026.csv`), so NSE treats it as a price change. The ISIN (INE266D01021) is unchanged and the face value is 1. NSE's bulletins hold no Grauer & Weil filing at all in 2023–2026 | gl/pd/mcap 20-Apr-2026, bulletins, Bc, export | **Excluded** (`unexplained_suspension_jump`) |
| **LANCER 2026-08-17** | **No NSE record of an action; excluded.** No export row exists for any symbol of this company, and no other symbol carries ISIN INE359U01028. There was no NSE trade from 2023-04-28 (149.70) to 2026-08-17 (11.07). MCAP category is "Permitted". NSE's top-losers file lists **−92.61%**, and the 52-week high (132.55) is not adjusted. NSE's bulletins have no LANCER filing until a "Listing Ceremony" announcement on 2026-10-16, and EQUITY_L gives the date of listing as 14-OCT-2026. The last Bc action is the 2022-12-16 split 10→5. A split or bonus taken on BSE during the gap would explain a 13.5× fall, but no NSE record shows one | gl/hl/mcap 17-Aug-2026, An161026, EQUITY_L, Bc, export | **Excluded** (`unexplained_suspension_jump`); BSE records would be needed |
| **SUMEETINDS, EASTSILK, BURNPUR, MBECL, MELSTAR** capital reductions | **Excluded; no valid factor.** All five are insolvency resolution plans. Trading stops, the stock relists months later under a new ISIN with a reset base, and new shares go to the resolution applicant (SUMEETINDS: 103,642,389 → 5,265,136 shares, then 105,265,136). The export's EASTSILK (22-Nov-2024) and MELSTAR (16-Aug-2024) entries are reconciled against the Bc records (30-Nov-2024 and 30-Aug-2024) as `matched_unadjusted_record`, not stored again. Eight more relistings were found the same way under new symbols: ANDHRACEMT→ACL, TANTIACONS→TCLCONS, SABTN→SABTNL, VICEROY→VHLTD, UJAAS→UEL, RNAVAL→SWANDEF, NTL→NEUEON, SPENTEX→CLCIND | Bc "CAPITAL REDUCTION", MCAP issue sizes, bhavcopy ISINs | **Excluded** (13 `capital_reduction` rows) |
| **UEL 2024-05-22 demerger** | **Excluded; cannot be valued.** The Bc files and the export both give a demerger with ex-date 22-May-2024; the export row is `matched`, so not duplicated. NSE bulletins: record date 17-May-2024 (An060524), revised to 22-May (An160524). The last trade was 2024-05-21 at 43.80 (BE). The next trade was 2024-05-27, open 153.30 and close 160.95, so the price **rose** 3.7× across a demerger. The issue size stayed 105,301,272. No Special Pre-Open price or official ratio exists to value the spun-off business | Bc, export line, An060524, An160524, MCAP | **Excluded** (`unvalued_demerger`) |
| **19 rights previously unresolved** | **Resolved by MCAP face values.** All 180 rights events now have a face value backed by MCAP (139 from the last MCAP session before the ex-date, 41 walked back from the first MCAP session through recorded splits). 178 have an issue price; 5 of them are priced at or above the last close (5PAISA, GATECH, GATECHDVR, KSHITIJPOL 2026, VCL), so no adjustment is due. **2 have no issue price.** PRAXIS 2026-11-18 ("RIGHTS 5:9", no premium) is not adjusted: MCAP face value 5 > price 4.93, and under Companies Act 2013 s.53 shares cannot be issued below face value, so the issue is at or above the market. QUINT 2026-08-25 is preference shares and warrants, not equity | MCAP, Bc, export | **Resolved** (no rights event left without a decision) |
| **HDFCLIQUID ISIN change 2025-02-28** | **No adjustment needed.** Bc: "CHANGE IN ATTRIBUTE", ex 28-Feb-2025. NSE NAV announcements show Rs 1000 on every day to 27-Feb-2025 (a daily-dividend plan), then 1000.5839 on 4-Mar and 1000.7238 on 5-Mar (a growth plan). The price is continuous (999.99 → open 1000.31) under ISIN INF179KC1HE2 → INF179KC1JG3. Limitation: before the change, income was paid out, not accrued in the price, so the old series understates total return. It is an ETF, not an index member | Bc, An bulletins (NAV), bhavcopy ISIN | **Resolved** |

Also checked:

- **FACT 2025-09-19, dividend (unresolved, immaterial).** Bc gives Rs 0.20 and the export
  Rs 0.39. NSE bulletins show two dividend board meetings (26-May and 13-Aug-2025) and a
  record date of 19-Sep-2025, but no amount. The Bc amount is applied. The difference is
  about 0.02% of the price.
- **TVVISION 2023-10-12.** NSE PREVCLOSE was 2.55, but the previous close was 4.00 and the
  open 4.05. Prices are continuous and no action is recorded, so this is a PREVCLOSE data
  error, not an action. It stays a warning.

#### Step 4: calculations on the real data

| Calculation | Status | Evidence |
|---|---|---|
| Split factors | **PASS** | 427 share-count events (splits, bonuses and consolidations, one per first session): **414 agree** with the raw move, close before ÷ open on the ex-date. Of the other 13, 8 have 2022 ex-dates whose first session is the first day of the price data, so there is no move to compare. The remaining 5 are small bonuses lost in the day's move (1.1–1.33×: AXITA 2024-09-20, ORIENTTECH, OSWALSEEDS, SAKSOFT, SADHNANIQ). For the first four, MCAP shows the exact share-count ratio; SADHNANIQ (2023) predates MCAP |
| Bonus factors | **PASS** | Included above. MCAP issue-size growth matches the factor for **285 of 286** events it covers. The exception is UEL's 17:25 bonus (2025-05-30), where NSE's PREVCLOSE confirms 1.68 (454.65 / 1.68 = 270.63; PREVCLOSE 270.65). MCAP's UEL issue size is itself inconsistent (131.6M → 179.1M → 111.1M) |
| Dividend total-return adjustments | **PASS** | HDFCBANK factor 0.986528 = 1 − 19.50 / 1447.50 (unchanged). The export settled the amounts for 3MINDIA, ANURAS and MARATHON, and replaced the restated Bc rows of INDIAGLYCO and KOTYARK. Unconfirmed conflicts are not applied |
| Rights TERP | **NOT VERIFIED** (method checked where possible) | Issue price = face value on the ex-date (MCAP-backed) + premium; the export's face-value column is never used. Of 173 adjusted rights, 28 are large enough to check against prices (≥ 1.2×): **26 agree, 2 disagree** (PRAXIS 2023-05-30, GANGAFORGE 2026-07-02: MCAP confirms GANGAFORGE's 3:2 issue). 140 are below 1.2× and 5 precede the price data. There is no independent official TERP figure |
| Demerger adjustments | **NOT VERIFIED** (method) | 54 demerger records. 5 belong to companies that never traded after the ex-date, so nothing is applied. 47 are valued: by NSE's Special Pre-Open price (previous close ÷ ex-date open), e.g. RELIANCE 2,841.85 / 2,580, or for AJMERA by NSE's adjusted PREVCLOSE. TVSHLTD 2023-08-24 (export only) is 5,876.30 / 4,855.00 = 1.2104. DALMIASUG 2025-10-31 opened at the previous close, so no value can be measured; it is not adjusted. UEL is excluded (above). No official ratio or value is available to check the 47 |
| Capital reductions | **Excluded** | No valid factor exists for insolvency relistings. All 13 are in the discontinuity list (below) |
| Multiple events on one ex-date | **PASS** | CGCL, 360ONE, LAL (unchanged). BESTAGRO 2026-01-16 split ×10 and bonus ×1.5 = 15×, which matches MCAP. A share-count event held by two sources on one session is applied once. There are 10 such cases on real data: DOLPHIN (export + announcement), NINSYS (export + supplement), SOBHA rights (export + Bc), and 7 HDFC ETF splits on 2023-10-20 and 2024-02-02 (announcement + Bc) |
| Revised and withdrawn events | **PASS** | Bc revisions and withdrawals (63 superseded, 46 withdrawn). Bc relistings with identical text (PRECAM, LLOYDSENT, DIAMINESQ, AXITA): one event. Export stale records (AXITA, DVL): not applied. SKIPPER rights: Rs 194 listed 9–10 Jan, replaced by Rs 193 from 11 Jan; applied once, at 193 |
| ISIN changes | **PASS** | Every ISIN change in the quality report is explained: share-count actions, the HDFCLIQUID attribute change, or a capital-reduction relisting. The 6 `isin_change_unexplained` warnings (2025: HDFCLIQUID, SUMEETINDS, EASTSILK; 2026: BURNPUR, MBECL, MELSTAR) stay warnings; each is resolved above |

#### Enforceable exclusions

`reference/price_discontinuities.csv` (committed) lists each price break that has no
valid adjustment, with its evidence:

- 13 capital reductions;
- 3 unexplained suspension jumps (BESTAGRO, GRAUWEIL, LANCER);
- 1 unvalued demerger (UEL 2024).

The rule is enforced in code:

- `get_prices` raises `PriceDiscontinuityError` for any range that uses prices on both
  sides of a listed break. A range on one side is allowed. Diagnostics must opt out
  explicitly (`allow_discontinuities=True`).
- Correction (audit of 2026-12-05, section 8b): the 13 capital-reduction relistings came
  back under a new ISIN, so the security master already keeps each one as a separate
  security. No single series spans those breaks, and the crossing check is a second line
  of defence for them. It is the active guard for the four breaks within one security:
  BESTAGRO, GRAUWEIL, LANCER and UEL.
- `aura check universe` (`check_universe`) refuses a backtest range in which an index
  member, under its symbol on either side, has a listed break.
- The quality report keeps the three errors as **errors**. It adds a note that the break
  is listed and enforced, and nothing is suppressed.

On the real database no NIFTY 50 member has a listed break. On 2026-12-04,
`aura check universe --start 2023-01-02 --end 2026-12-03` passed (exit 0); since 2026-12-05
it is refused for the unverified events of section 8a. `get_prices` refuses BESTAGRO,
LANCER and UEL over their full histories, and returns BESTAGRO from 2024-04-10 (657
sessions) or to 2023-07-26 (140 sessions).

### 6e. Rights issues and demergers: per-event verification and restriction

The user's decision of 2026-12-05 required more validation of rights and demergers before
approval. Every event now has a verification status, computed in code
(`aura.data.event_verification`) from what the adjustment engine actually does with it.
`aura report events` writes the full list. The run of 2026-12-05 is committed as
`docs/corporate_action_audit.csv`: 180 rights and 56 demergers, one row per held record.

**How an event counts as verified:**

| Status | Rule | Restricted? |
|---|---|---|
| `verified_by_prices` | Rights: the raw price move confirms the TERP factor (existing check: factor ≥ 1.2×, move within half the log factor) | no |
| `verified_by_announcement` | Rights: the company's own "Rights Issue" announcement gives exactly the ratio and issue price used. The announcement must be made 0–120 days before the ex-date, and the shares must be fully paid on application. The announcements are extracted from the PR bundles into `reference/rights_announcements.csv` (136 usable; placeholder approvals with zero terms excluded) | no |
| `verified_by_listing_price` | Demerger: the spun-off company's discovered listing price (open of its first session) × the entitlement is within 10% of the value given by the Special Pre-Open price. Entitlements with evidence are in `reference/demerger_entitlements.csv` | no |
| `no_value_not_adjusted` | Rights whose issue price is at or above the previous close, so nothing is adjusted. Where the issue price is unknown, the face value is used: shares cannot be issued below face value (Companies Act 2013, s.53) | no |
| `no_effect` | No price on one side of the event in the data (before 2023-01-02, or no trading after it) | no |
| `superseded_by_later_listing` | A listing NSE replaced with a later, applied one for the same session (SKIPPER rights 195 → 194; TRENT, BSE, HINDALCO dividends) | no |
| `unverified_not_checkable` | Rights factor below 1.2×, which can't be told apart from a normal day's move, and no matching announcement | **yes** |
| `unverified_partly_paid` | Terms match the announcement, but the shares were partly paid: TERP with the full issue price ignores the deferred calls. The flag is set when any announcement for the symbol mentions partly paid shares within 60 days before to 365 days after; this errs towards restricting | **yes** |
| `unverified_price_disagrees` | The price move contradicts the factor | **yes** |
| `unverified_method_only`, `unverified_listing_disagrees` | Demerger valued by the Special Pre-Open price with no confirming evidence, or contradicted by the listing price | **yes** |
| `unresolved_not_applied` | Could not be applied (no ratio or price; needs review) | **yes** |
| `unresolved_dividend` | Dividend needing review, not applied | **yes**, in total-return mode |

The 10% demerger tolerance is new. No outcome depends on its exact value: the real NIFTY 50
differences are 0.1% and 26–31%.

**PRAXIS 2023-05-30 (rights 13:20 at Rs 10).**
- The terms are the same in Bc and the export: FV 5 + premium 5. The record date of
  30-May-2023 is confirmed by An240523.
- TERP is 15.67 (factor 1.235). The stock fell 28% that day: open 17.75, low 13.25, close
  13.90. TERP lies inside the day's range, but the close moved 1.39× and the open 1.09×, so
  neither confirms 1.235×.
- The inputs are confirmed, but the factor is not.
- **Unverified, restricted.**

**GANGAFORGE 2026-07-02 (rights 3:2 at Rs 1.63).**
- The terms are the same in Bc and the export.
- MCAP issue size went from 134,802,230 to 337,005,575 on the ex-date: exactly 2.5×,
  confirming the ratio.
- The market barely moved: 2.48 → open 2.33, close 2.36 (1.05×) against TERP 1.97 (1.259×).
  It then drifted to about 1.7 over three weeks.
- No company announcement in the PR bundles states the price.
- **Unverified, restricted.**

**All 180 rights, one status each:**

| Status | Events | Notes |
|---|---|---|
| verified_by_prices | 26 | |
| verified_by_announcement | 35 | includes TATACONSUM 2024 (1:26 at 818, An240724) |
| no_value_not_adjusted | 6 | 5PAISA, GATECH, GATECHDVR, KSHITIJPOL 2026, VCL (issue ≥ price); PRAXIS 2026 (s.53) |
| no_effect | 5 | HATSUN, AKG, APCL, RSWM, GAL (December 2022, before the price history) |
| unverified_not_checkable | 96 | includes GRASIM 2024 (factor 1.004; its issue price 1812 appears only in NSE's two records) |
| unverified_partly_paid | 9 | NECCLTD, SOLARA, FUSION, INFIBEAM, SPANDANA, LLOYDSENT, ATL, ADANIENT, OLAELEC |
| unverified_price_disagrees | 2 | PRAXIS 2023, GANGAFORGE |
| unresolved_not_applied | 1 | QUINT (rights to preference shares and warrants; no price) |
| **total** | **180** | 72 unrestricted, 108 restricted |

The seven rights that are not adjusted are the six `no_value_not_adjusted` and QUINT.
SKIPPER's revised listing (195, then 194) is the same event as its applied listing and is
`superseded_by_later_listing`.

**All 56 demergers:**

| Status | Events |
|---|---|
| verified_by_listing_price | 1 (RELIANCE 2023-07-20: value 261.85, JIOFIN listed at 262, +0.1%) |
| unverified_listing_disagrees | 3 (ITC: ITCHOTELS −30.8%; TATAMOTORS: TMCV +28.5%; HINDUNILVR: KWIL −25.9%) |
| unverified_method_only | 47 |
| unresolved_not_applied | 2 (UEL 2024, also a listed discontinuity; DALMIASUG, no price move) |
| no_effect | 3 (TATACOFFEE, UMANGDAIRY, WIMPLAST: no trading after the ex-date) |

For the NIFTY 50 demergers, NSE set each new company's first-session base price at exactly
the value implied by the Special Pre-Open price: JIOFIN 261.85, ITCHOTELS 260.00 (1 per 10
ITC), TMCV 260.75, KWIL 40.20. That confirms the entitlement ratios, but it is not
independent of the Special Pre-Open price, so only the discovered listing price is used as
evidence.

**NIFTY 50 constituents affected** (events inside a member's usable span, 2023-01-02 to
2026-12-03):

| Member | Event | Status | Restricted |
|---|---|---|---|
| RELIANCE | demerger 2023-07-20 (JIOFIN) | verified_by_listing_price | no |
| GRASIM | rights 2024-01-10 (6:179 at 1812, partly paid) | unverified_not_checkable | **yes** |
| TATACONSUM | rights 2024-07-26 (1:26 at 818) | verified_by_announcement | no |
| ITC | demerger 2025-01-06 (ITCHOTELS) | unverified_listing_disagrees | **yes** |
| TATAMOTORS | demerger 2025-10-14 (TMCV) | unverified_listing_disagrees | **yes** |
| ADANIENT | rights 2025-11-17 (3:25 at 1800, partly paid) | unverified_partly_paid | **yes** |
| HINDUNILVR | demerger 2025-12-05 (KWIL) | unverified_listing_disagrees | **yes** |

UPL's rights issue (2024-11-26) falls after UPL left the index (2024-03-28), so a NIFTY 50
backtest can't use it. The other member events in the range are splits and bonuses
(`verified_parsed`; BAJFINANCE's split and bonus are judged together) and three superseded
dividend listings. HDFC's merger (2023-07-13, `other`) and ADANIENT's first call on its
partly paid shares (2025-12-23) adjust no ordinary-share price. HDFC's series ends when it
left the index.

**How the restriction is enforced in code:**
- `get_prices(..., adjust="split" | "total")` raises `UnverifiedAdjustmentError` when the
  returned range spans a restricted event of that security. It has prices both before and
  on or after the event's session. Raw prices (`adjust="none"`) are never refused.
  `allow_unverified=True` exists for diagnostics only.
- Adjustments are now anchored at `end`: an event after `end` is not applied, so it can't
  enter a range that ends before it. Previously every factor up to the latest file was
  applied.
- `check_universe` (and `aura check universe`, default `--adjust total`) refuses a range in
  which any security that is a NIFTY 50 member at some date in the range has a restricted
  event between the range start and its last member date in the range. It also refuses a
  range in which a listed member has no price on a session (`PriceCoverageError`).
- Regression tests:
  - `tests/test_event_verification.py`, 17 tests, uses the real prices and terms of the
    cases above;
  - `tests/test_pipeline_db.py`, 5 new tests, covers the enforcement on the synthetic
    database, marked as synthetic.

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
| `aura check universe --start 2023-01-01 --end 2026-12-03 --adjust none` | 0 | membership and price coverage pass, listing each size period |
| `aura check universe --start 2023-01-01 --end 2026-12-03` (default `--adjust total`) | 1 | `UnverifiedAdjustmentError`: the five unverified member events (section 8a) |
| `aura check universe --start 2023-01-02 --end 2024-01-09` | 0 | an accepted range (section 8a) |
| `aura check universe --start 2022-12-01 --end 2023-06-30` | 1 | `membership unknown before 2023-01-01` |
| `aura check universe --start 2026-01-01 --end 2026-12-31` | 1 | `membership unknown after 2026-12-03, the date of the latest constituent snapshot` |
| `aura check universe --start 2023-01-01 --end 2026-12-03 --exceptions /nonexistent.csv` | 1 | `unexplained membership size in requested range: 2023-07-20..2023-09-07: 51 members; …` (all four) |

`universe()` also raises for 2022-12-30 and 2026-12-04.

### 8a. NIFTY 50 backtest-data eligibility, every session 2023-01-02 to 2026-12-03

```bash
aura check eligibility --start 2023-01-02 --end 2026-12-03
```

Run on 2026-12-05 in both `--adjust total` (default) and `--adjust split`, with identical
results. It writes `reports/eligibility_days_*.csv` (one row per session) and
`reports/eligibility_events_*.csv`.

| Check | Status | Result |
|---|---|---|
| Historical membership correct, every session | **PASS** | 972 of 972 sessions inside the verified window, with 50 members or an officially explained 51 (section 7) |
| Every listed constituent has a price, every session | **PASS** | 0 member-sessions without a price |
| Constituents not yet listed | reported, not tradable | JIOFIN 2023-07-20..2023-08-18 (21 sessions), ITCHOTELS 2025-01-06..2025-01-28 (17), TMCV 2025-10-14..2025-11-11 (19), KWIL 2025-12-05..2026-02-13 (49). NSE Indices carried these demerged companies at a fixed price before they listed. `universe()` marks them `tradable=False` |
| No member inside or across a listed price discontinuity | **PASS** | none of the 17 listed discontinuities belongs to a NIFTY 50 member |
| No unresolved corporate action silently applied | **PASS** | every member event in the range is classified (25 records); none that needs review is applied without confirmation |
| No unverified rights or demerger adjustment enters a backtest | **PASS (enforced)** | 5 restricted member events: GRASIM rights 2024-01-10, ITC demerger 2025-01-06, TATAMOTORS demerger 2025-10-14, ADANIENT rights 2025-11-17, HINDUNILVR demerger 2025-12-05 |
| Exclusions enforced by code, not documentation | **PASS** | `get_prices`, `check_universe` and `universe()`, with regression tests (section 10) |
| Full range 2023-01-02 to 2026-12-03 | **REFUSED** by the gate | spans the 5 restricted events |

**Ranges the backtest gate accepts** (each is the longest from its start that the gate
accepts, and each was re-checked with `check_universe`):

| From | To | Sessions | Ends because of |
|---|---|---|---|
| 2023-01-02 | 2024-01-09 | 253 | GRASIM rights |
| 2024-01-10 | 2025-01-03 | 245 | ITC demerger |
| 2025-01-06 | 2025-10-13 | 192 | TATAMOTORS demerger |
| 2025-10-14 | 2025-11-14 | 22 | ADANIENT rights |
| 2025-11-17 | 2025-12-04 | 14 | HINDUNILVR demerger |
| 2025-12-05 | 2026-12-03 | 246 | end of data |

A backtest that must run across one of these dates needs one of two things: independent
validation of the event (for example GRASIM's letter of offer for the issue price, or
another adjusted-price source for the demergers), or an engine that handles the affected
stock without its adjusted series across the date. Phase 1 provides neither, and the gate
refuses.

### 8b. Backtest-gate security and integration audit (2026-12-05)

**The entry point.** Phase 1 has no backtester; that is Phase 2. Before this audit, a
caller had to combine `universe()`, `get_prices()` and `check_universe()` itself, and
nothing forced it to. In particular, `get_prices(adjust="none")` or `repo.load_prices()`
returned raw prices with no gate.

There is now one entry point for backtest data, `aura.backtest_data.load_backtest_data`
(CLI: `aura backtest-data`). It contains no strategy, cost or simulation logic. It does
three things:

1. It runs `check_universe` for the whole range: membership, price coverage, listed
   discontinuities, and unverified events. It raises before returning anything.
2. It fetches each member's prices through the same restricted path as `get_prices`
   (`_prices_for_security`), with both overrides pinned to `False`. The range runs from
   the start to the member's last membership date in the range, anchored at that date.
3. It returns a `tradable` flag for each session and member, true only if the member has a
   price that day.

It refuses `adjust="none"` and has no override parameter.

**Entry points and how each is restricted.**

| Entry point | Restriction |
|---|---|
| `load_backtest_data`, `aura backtest-data` | The full gate, then the restricted price path. Overrides are pinned to `False`; raw prices are refused |
| `get_prices`, `aura prices` | Discontinuity and unverified-event checks are on by default. The two diagnostic keyword overrides exist only in the Python API and are not exposed by the CLI |
| `check_universe`, `aura check universe` | Membership, coverage, discontinuity and unverified-event checks. Defaults to `--adjust total` |
| `universe`, `backtest_eligibility`, `aura check eligibility` | Read-only reports. They return no adjusted prices |
| Internal raw readers (`repo.load_prices` and others), `adjust_prices` | Called only from the allowlisted functions below |

**How bypasses are blocked.** `tests/test_backtest_gate_architecture.py` parses every module
in `src/aura` and fails if any function not on its allowlist does one of these:
- calls a function that reads price rows or builds adjusted series (`load_prices`,
  `adjust_prices`, `share_count_decisions`, `_prices_for_security` and others);
- queries `eod_prices_raw`;
- passes `allow_unverified` or `allow_discontinuities` at all.

The only keyword uses are the gateway's two literal `False` values. A negative test shows
the scan catches a mock `backtest/engine.py` that reads raw prices, calls `adjust_prices`,
passes `allow_unverified=True` and queries the price table. The CLI help contains no
override. The allowed readers are:
- the restricted path;
- the gate checks;
- the quality, reconciliation, calendar, security-master and audit functions.

None of them returns adjusted prices to a caller.

**Limitation.** Python cannot stop code outside the package (a notebook, say) from calling
a private function directly. The guarantee covers project code, so Phase 2 must live in
the package, where CI checks it.

**Integration tests on the genuine database.** `tests/test_real_backtest_gate.py`, marker
`realdata`, read-only. It is skipped in CI, which has no copy of the NSE data.

```bash
AURA_REAL_DATABASE_URL=postgresql://.../aura_real pytest -m realdata -v tests/test_real_backtest_gate.py
```

Run on 2026-12-05: **24 passed** in 150 s.

| Test | Result |
|---|---|
| Each of the six accepted ranges loads through `load_backtest_data`, in both `total` and `split` modes (12 cases). Every session is present with 50 or 51 members. `tradable` is true exactly when a price exists. Only JIOFIN, ITCHOTELS, TMCV and KWIL are ever untradable. Every series ends with `adj_factor` 1, and no price falls outside the range | PASS |
| Each of the first five ranges, extended by one session, is refused at the entry point (5 cases; the sixth ends at the last session) | PASS |
| GRASIM rights: 2023-06-01..2024-06-28 is refused by `load_backtest_data` and by `get_prices("GRASIM")`, in both modes | PASS |
| ITC demerger: 2024-10-01..2025-03-31 is refused, likewise | PASS |
| TATAMOTORS demerger: 2025-09-01..2025-10-31 is refused, likewise (`get_prices("TMPV")`) | PASS |
| Documented discontinuity: BESTAGRO 2023-01-02..2024-12-31 is refused in raw, split and total modes, and from 2024-04-10 is allowed. UEL is refused. MELSTAR's old and new listings are separate securities, with no series across the break | PASS |
| A member discontinuity (a RELIANCE row injected into a temporary copy of the list) is refused by `load_backtest_data` | PASS |
| Not yet listed: KWIL is untradable on exactly 2025-12-05..2026-02-13 (49 sessions) and tradable from its first session, 2026-02-16. `universe(2023-07-20)` marks JIOFIN untradable, with 50 tradable members | PASS |
| No actions after the end: HDFCBANK up to 2025-08-25 has factor 1 throughout, and up to 2025-08-26 has 0.5 before its bonus. RELIANCE in the first accepted range carries its 2023 demerger factor (2580/2841.85) and not its 2024 bonus | PASS |

**The six accepted ranges at the entry point** (`aura backtest-data`, total mode, on the
genuine database, 2026-12-05):

| Command | Exit | Output |
|---|---|---|
| `aura backtest-data --start 2023-01-02 --end 2024-01-09` | 0 | 253 sessions, 52 member securities, 12,794 price rows; not tradable: JIOFIN 2023-07-20..2023-08-18 (21 sessions) |
| `aura backtest-data --start 2024-01-10 --end 2025-01-03` | 0 | 245 sessions, 53 securities, 12,665 rows; none untradable |
| `aura backtest-data --start 2025-01-06 --end 2025-10-13` | 0 | 192 sessions, 55 securities, 10,096 rows; not tradable: ITCHOTELS 2025-01-06..2025-01-28 (17) |
| `aura backtest-data --start 2025-10-14 --end 2025-11-14` | 0 | 22 sessions, 51 securities, 1,103 rows; not tradable: TMCV 2025-10-14..2025-11-11 (19) |
| `aura backtest-data --start 2025-11-17 --end 2025-12-04` | 0 | 14 sessions, 50 securities, 700 rows; none untradable |
| `aura backtest-data --start 2025-12-05 --end 2026-12-03` | 0 | 246 sessions, 52 securities, 12,510 rows; not tradable: KWIL 2025-12-05..2026-02-13 (49) |
| `aura backtest-data --start 2023-01-02 --end 2024-01-10` | 1 | `UnverifiedAdjustmentError: index members' total-adjusted prices in 2023-01-02..2024-01-10 span unverified corporate actions: GRASIM rights 2024-01-10 (unverified_not_checkable)` |

The sessions add up to 972, every session in the data. These figures match the eligibility
check (section 8a), now produced by the entry point itself.

The runs log `not applying dividend needing review` for HINDALCO 2024-08-09 (₹3.50) and
TRENT 2026-06-12 (₹6). Both are listings NSE later replaced for the same session: HINDALCO
by ₹3.5, and TRENT by the corrected ₹4. The replacement is the one applied, and the
withdrawn listing is classified `superseded_by_later_listing`. The warning is expected and
is not suppressed.

**Synthetic tests in CI** (`tests/test_pipeline_db.py`, 3 new) run on every CI build. They
check the gateway's point-in-time anchoring, raw-mode refusal, unverified and
discontinuity refusal, and `tradable` handling.

**Fix found by this audit.** `adjust_prices` logged "not applying dividend needing review"
for dividends dated after the series ended. Those dividends were already not applied
(defect 30); they are now dropped before the log.

### 9. Full data-quality report on the real data: FAIL

Re-run on 2026-12-04 after the export was imported and reconciled, and again on 2026-12-05
after the rights and demerger work, with identical counts (`aura quality --start … --end …`
for each calendar year). No threshold was changed and no warning was suppressed.
The same reports were produced from the clean database (section 10) with identical errors
and warnings.

| Range | Result | Errors | Warnings | Info |
|---|---|---|---|---|
| 2023 | **PASSED** (exit 0) | 0 | 303 | 144 |
| 2024 | **FAILED** (exit 1) | 1 `probable_unrecorded_action` | 376 | 177 |
| 2025 | **PASSED** (exit 0) | 0 | 289 | 115 |
| 2026 (to 12-03) | **FAILED** (exit 1) | 2 `probable_unrecorded_action` | 326 | 136 |

On 2026-12-03 the four years had 24 errors (all `probable_unrecorded_action`). Section 6a
gives the resolution of each.

**Remaining errors (3).** They keep **error** severity. The report now appends to each:
"listed in reference/price_discontinuities.csv as unexplained_suspension_jump: get_prices
and check_universe refuse ranges that span it".

- **2024-04-10 BESTAGRO:** close 675.05 vs last traded close 1163.5 (NSE previous close
  667.4) (1.72×). First session after 259 days without trading (last traded 2023-07-26).
- **2026-04-20 GRAUWEIL:** close 68.16 vs previous close 115.6 (1.7×). First session after
  908 days (last traded 2023-10-25).
- **2026-08-17 LANCER:** close 11.07 vs previous close 149.7 (13.5×). First session after
  1,207 days (last traded 2023-04-28).

All three are BSE-listed stocks that were only permitted to trade on NSE. NSE has no record
of an action, so the move cannot be shown to be one (section 6d).

**Warnings, by check:**

| Check | 2023 | 2024 | 2025 | 2026 | What they are |
|---|---|---|---|---|---|
| `extreme_move` | 168 | 251 | 195 | 197 | Moves beyond 20% with no recorded action: real events such as the ADANIENT fall in Feb 2023, first sessions of new listings, and rights-entitlement (`-RE`) symbols |
| `corporate_action_needs_review` | 70 | 70 | 46 | 39 | Mergers, capital reductions, withdrawn listings, amounts that can't be parsed, demergers, and inferred or conflicting rows |
| `missing_days` | 61 | 53 | 44 | 87 | Symbols absent from sessions within their trading life (suspensions or series moves) |
| `action_source_conflict` | 3 | 2 | 1 | 0 | The export and Bc disagree on a dividend amount (FACT, PLASTIBLEN, TRIVENI, SIYSIL) or ex-date (MASFIN) |
| `isin_change_unexplained` | 0 | 0 | 3 | 3 | HDFCLIQUID (resolved, no adjustment needed) and relistings after a capital reduction (excluded, section 6d) |
| `unrecorded_corporate_action` | 1 | 0 | 0 | 0 | TVVISION 2023-10-12: a PREVCLOSE data error (section 6d) |

**Info, by check:**

| Check | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|
| `missing_days` (short gaps) | 142 | 85 | 72 | 92 |
| `archive_reupload` (section 4) | 2 | 47 | 0 | 1 |
| `share_capital_action_supplied` | 0 | 6 | 4 | 0 |
| `share_capital_issue_change_unexplained` | 0 | 39 | 38 | 42 |
| `share_capital_partial_entitlement` (UEL) | 0 | 0 | 1 | 0 |
| `large_dividend_drop` (SETCO) | 0 | 0 | 0 | 1 |

### 10. Tests and CI

| Check | Status | Evidence |
|---|---|---|
| Full suite, working tree | **PASS** | `pytest --cov=aura`: 224 passed, 24 skipped (the `realdata` tests, run separately: 24 passed), 87% line coverage |
| Full suite, fresh clone | **PASS** | Fresh clone of `claude/funny-tesla-tho6av` at `c8f5df2`, `pip install -e ".[dev]"` in a new virtual environment, `pytest --cov=aura` against a new empty PostgreSQL database: 224 passed, 24 skipped (`realdata`), 87% line coverage |
| GitHub Actions | **PASS** | The `tests` workflow succeeded for `c8f5df2` (run 47486213366). It runs `pytest -q`; the `realdata` tests are skipped there |
| Export import into a clean database | **PASS** | See "Clean rebuild" below |
| Raw prices unchanged | **PASS** | md5 `b0dec29e19a088a8241458dea2a4e47d` over all 2,271,647 rows of `eod_prices_raw`, before and after 48 adjusted-price calls (24 symbols, both modes), on 2026-12-04 and again on 2026-12-05. Also tested on every run by `test_export_import_leaves_raw_prices_unchanged` |
| Lint (`ruff check src tests`) | **PASS** (no new findings) | 60 findings, the same as before the gate audit, all in older code. The new files (`backtest_data.py`, both gate test files) are clean. CI does not run ruff |

**Tests added by the gate audit, 2026-12-05 (33).**
- `tests/test_backtest_gate_architecture.py` (6) is the static bypass check, with a
  negative test.
- `tests/test_pipeline_db.py` (3, synthetic database) covers the gateway.
- `tests/test_real_backtest_gate.py` (24, `realdata`) runs on the genuine database. It is
  skipped in CI.

**Tests added on 2026-12-05 (23).**
- `tests/test_event_verification.py` (17 cases) uses the real prices and terms of TATACONSUM, GRASIM, ADANIENT, PRAXIS (2023, 2026), GANGAFORGE, 5PAISA, QUINT, RELIANCE/JIOFIN, ITC, TATAMOTORS, HINDUNILVR, BAJFINANCE, TRENT and SKIPPER. It also checks the committed evidence files.
- `tests/test_pipeline_db.py` (5 tests, synthetic database) covers: `get_prices` refusing a range across an unverified rights issue, with point-in-time anchoring and the diagnostic opt-out; the gate refusing a member's unverified event; the gate ignoring an event after a member left; price coverage and members not yet listed; and eligibility windows.
- `tests/test_adjust.py` (1 test) covers a dividend after the last price (defect 30).

**Tests added on 2026-12-04 (30).**
- `tests/test_real_export_cases.py` (20 tests) uses rows copied from the genuine export and
  Bc files: face-value history (SHRIRAMFIN, INDIAGLYCO), glued rights purposes (KSHITIJPOL,
  SAKUMA, GAL, RELTD), dividend sums (PFIZER, TIRUMALCHM, 3MINDIA), dispositions, symbol
  renames (TMPV/TATAMOTORS), restated and completed dividends (INDIAGLYCO, 3MINDIA), stale
  records (DVL, AXITA), capital-reduction records (EASTSILK, MELSTAR), MASFIN's holiday
  ex-date, DOLPHIN's same-session pair, PRECAM's relisting, and SKIPPER's revised issue price.
- `tests/test_discontinuities.py` (6 tests) checks the committed exclusion list and the
  rule that enforces it, and that annotation never removes an error.
- `tests/test_pipeline_db.py` (4 new tests) imports export rows into an empty database,
  re-imports them, checks raw prices are unchanged, and checks that `get_prices` and the
  backtest gate refuse ranges across a listed discontinuity.

These tests reproduce real lines; they test behaviour and are not themselves evidence of
real-data validation, which is recorded in sections 1–9.

**Clean rebuild.** A new empty database (`aura_clean`) was built from the raw files only:
`db init`, the bhavcopies 2023-01-01..2026-12-03, the 7 weekend sessions
(`--include-weekends`), calendar, securities, MCAP, Bc archive, supplement, export,
`reconcile share-capital`, index and membership (the order under "Commands to reproduce").

| Compared with the working database | Result |
|---|---|
| Raw prices (checksum above) | identical |
| Calendar | identical: 972 trading days, 66 verified holidays |
| Listings, share capital, export rows | identical: 3,784 listings; 1,878,986 MCAP rows; 9,283 export rows |
| Corporate actions | identical count, 7,128. 10 events are attributed to the export instead of MCAP, because in the clean run the export was loaded before `reconcile share-capital` (AGIIL, DAVANGERE, KAMOPAINTS, MOTISONS, NAVKARURB ×2, RPEL, SBGLP, SHRIRAMFIN, WEL). The adjustment is the same |
| Adjusted prices, 40 sampled series | identical |
| Quality reports, four years | identical errors and warnings. Only the `share_capital_action_supplied` info count differs, for the reason above |
| Reconciliation report | matched 6,786 and export_only 90 (vs 6,796 and 80): the same 10 events |

**Order dependency (found by the clean rebuild).** Rights need the face value from MCAP or
the securities master. If the Bc archive is loaded first, rights are held as `needs_review`
and not adjusted. The ingest now logs a warning when that happens, and the documented
order puts securities and MCAP first.

**Diff review.** The commit holds code, tests, docs and `reference/` CSVs only. Every row of
`reference/price_discontinuities.csv` cites its NSE evidence. The export, downloaded files,
generated reports, logs, `.env` and credentials are not tracked. No synthetic data is
presented as a real-data result: the synthetic tests (`DEF`, hand-written CSV text) are
marked as such.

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

21. **A relisted Bc action with an identical purpose was applied twice.** When NSE withdrew a listing and relisted the same action, the two rows were taken as two events. Now they resolve to one (PRECAM).
22. **The export's FACE VALUE column is today's value, not the value on the ex-date.** Using it would give wrong rights adjustments for every company that later split (ABINFRA). Face values now come from a dated history built from MCAP and the securities master (`FaceValueHistory`). Where no dated value exists, the right stays `needs_review`.
23. **Stale export records matched the wrong held action.** The export keeps an old row beside the corrected one (DVL, AXITA). Matching is now staged: exact ex-date first, then nearby dates. The leftover row is reported, not inserted.
24. **Two sources for one session could adjust twice.** DOLPHIN's dividend appears in both Bc and the export with different dates that fall in the same session. Same-session pairs are now applied once (10 cases).
25. **Restated or completed dividends.** The export sometimes restates a Bc amount (INDIAGLYCO, KOTYARK) or completes a truncated one (3MINDIA, ANURAS, MARATHON). The held action is now updated with attribution, rather than a second action being added.
26. **Capital-reduction records were inserted a second time.** The export's capital-reduction rows for EASTSILK and MELSTAR duplicated the held `other` actions, whose dates fall in a trading gap and so resolve to different security IDs. They are now matched by symbol within 31 days (`matched_unadjusted_record`).
27. **Misspelt meeting purposes were read as possible actions.** Real export rows spell "Extra Ordinary General Meeting" as "Extra-Ordinary", "Extra- Ordinary" and "Extra Oridinary". They are now classified `no_price_effect`.
28. **Glued rights purposes and face-value lookups.** Purposes such as "RGTS 33:98PRM RS 24.30" (SAKUMA) and "RIGHTS110:100@PRMRS1.75" (GAL) were not parsed. They are now expanded. The face value is attached only to rights and percentage dividends, the only actions that use it.
29. **Load order changed the result silently.** Rights loaded before MCAP and the securities master stayed unadjusted with no message. A warning is now logged (section 10).

30. **Dividends after the last price scaled the whole series** in total-return mode. An ex-date with no session on or after it multiplied every row by (1 − dividend/last close). This was found while checking point-in-time anchoring: ITC's total-return prices up to 2025-01-03 ended with a factor of 0.941 instead of 1. Two dividends in the real data are dated after the latest file, and delisted stocks were exposed too. Such dividends are now skipped.
31. **Adjusted prices included events after the requested end.** `get_prices` applied every factor up to the latest file, so a range ending in 2024 carried factors from 2025 events (look-ahead in price levels, and a way for an unverified event to enter). Adjustments are now anchored at `end`.
32. **Same-session events were judged one by one** by the new verification step. BAJFINANCE's split (2×) and bonus (5×) on 2025-06-16 are now confirmed by their combined 10× against the 9.95× move, as the engine applies them. Found before commit, on real data.

## Limitations

- **The approval recommendation covers the NIFTY 50 research universe only.** Outside it:
  - 108 rights issues and 52 demergers are restricted, so `get_prices` refuses ranges
    across them;
  - 17 listed discontinuities are excluded;
  - the quality reports for 2024 and 2026 FAIL (BESTAGRO, GRAUWEIL, LANCER).

  A broader universe needs its own validation.
- **NIFTY 50 backtests can't span five dates** (section 8a). The longest accepted range is
  253 sessions. Lifting a restriction needs independent evidence:
  - GRASIM: the issue price from its letter of offer, and treatment of its partly paid
    shares;
  - ADANIENT: a TERP method for partly paid shares;
  - ITC, TATAMOTORS, HINDUNILVR: an independent adjusted-price or cost-of-acquisition
    split for the demerger.
- **Demerged companies before listing are not tradable.** The index carried JIOFIN,
  ITCHOTELS, TMCV and KWIL at a fixed price for 106 sessions in total. There is no market
  price for them, and `universe()` marks them `tradable=False`. A backtest that replicates
  index weights must handle them.
- **"Verified" rights rest on stated evidence.** That is either the price move or the
  company's own announcement. The announcement index comes from the PR bundles, and 59
  business days have no bundle. Some announcements could not be parsed (GSTL, HINDWAREAP,
  BAIDFIN). A missing announcement leaves a right unverified, never verified.
- **The partly-paid flag errs towards restricting.** Any partly-paid mention near a rights
  announcement sets it.
- **Excluded events stay excluded, not explained:** BESTAGRO, GRAUWEIL and LANCER (BSE
  records needed), 13 capital-reduction relistings, and UEL's 2024 demerger.
- **Other limitations still apply:**
  - ETFs are not in the export;
  - FACT's dividend conflict is unresolved (about 0.02%);
  - HDFCLIQUID's pre-2025 total return is not in its price;
  - UEL's MCAP issue size is inconsistent;
  - NIFTY 50 history starts on 2023-01-01;
  - no third-party price source was used;
  - holidays are verified from price continuity;
  - special weekend sessions need `--include-weekends`;
  - the load order matters (section 10).

## What is needed to approve Phase 1

**Recommendation: restricted Phase 1 approval for the NIFTY 50 research universe.**

Each condition the user set for this recommendation is met:

| Condition | Status |
|---|---|
| PRAXIS and GANGAFORGE investigated | done (6e) |
| All 180 rights accounted for individually, including the 7 not adjusted | done (6e, `docs/corporate_action_audit.csv`) |
| No unresolved rights adjustment can silently enter a NIFTY 50 backtest | PASS: enforced in `get_prices` and `check_universe` |
| Demerger adjustments kept NOT VERIFIED unless independently validated | done: only RELIANCE 2023 validated (JIOFIN listing price) |
| Every NIFTY 50 constituent affected by an unverified rights issue or demerger identified | done: GRASIM, ITC, TATAMOTORS, ADANIENT, HINDUNILVR |
| Enforceable restrictions for all unresolved events | PASS: code, with regression tests |
| Eligibility check for every session 2023-01-02 to 2026-12-03 | PASS per session; full range refused; 6 accepted ranges (8a) |
| Quality thresholds unchanged, errors not suppressed | yes: 2024 and 2026 still FAIL |

**Conditions of the restricted approval** (all enforced by code):
- the research universe is NIFTY 50;
- backtest data comes only from `load_backtest_data` / `aura backtest-data`. That runs the
  gate, refuses raw prices, and accepts only the ranges `aura check universe` accepts;
- no diagnostic override is used. The architecture test fails if package code passes one;
- members marked `tradable=False` are not traded;
- Phase 2 code lives in the `aura` package, so the architecture test covers it.

**Not covered by the recommendation:** any other universe; ranges across the five
restricted dates; and the whole-market data system, which is not claimed to be validated.

Approval, restricted or otherwise, is the user's decision. Phase 2 has not been started.

## Commands to reproduce

The order matters: securities and MCAP must be loaded before the Bc archive, so that
rights have a dated face value.

```bash
aura db init
```

```bash
aura ingest bhavcopy --start 2023-01-01 --end 2026-12-03
```

Fetch the seven special weekend sessions, one command per weekend:

```bash
for w in 2023-11-11:2023-11-12 2024-01-20:2024-01-21 2024-03-02:2024-03-03 2024-05-18:2024-05-19 2025-02-01:2025-02-02 2026-01-31:2026-02-01 2026-11-07:2026-11-08; do aura ingest bhavcopy --start ${w%:*} --end ${w#*:} --include-weekends; done
```

```bash
aura build calendar
```

```bash
aura build securities
```

```bash
aura ingest mcap --start 2024-02-01 --end 2026-12-03
```

```bash
aura ingest corporate-actions-archive --start 2022-12-01 --end 2026-12-03
```

```bash
aura ingest corporate-actions-supplement reference/corporate_actions_supplement.csv
```

```bash
aura ingest corporate-actions data/manual/CF-CA-equities.csv
```

```bash
aura reconcile share-capital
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
aura report events
```

```bash
aura check eligibility --start 2023-01-02 --end 2026-12-03
```

```bash
aura backtest-data --start 2023-01-02 --end 2024-01-09
```

Repeat `aura backtest-data` for the other five accepted ranges (section 8b). Then run the
read-only integration tests against the genuine database:

```bash
AURA_REAL_DATABASE_URL=postgresql://.../aura_real pytest -m realdata -v tests/test_real_backtest_gate.py
```

```bash
aura quality --start 2023-01-01 --end 2023-12-31
```

Repeat `aura quality` for 2024, 2025 and 2026 (to 2026-12-03). Read
`reports/ca_export_validation.txt` and `reports/ca_export_reconciliation.csv` for the
export.
