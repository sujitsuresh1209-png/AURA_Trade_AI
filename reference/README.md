# Reference data you download by hand

Some official data sits behind web pages that block scripts or need a human to pick
options. Download these files yourself and load them with the `aura ingest` commands.
Keep the originals in `data/manual/` (git-ignored). Site layouts change, so if a link
below has moved, look for the same report on the official site.

| What | Where (official) | Load with |
|---|---|---|
| NIFTY 50 current constituents | niftyindices.com → Indices → NIFTY 50 → "Index Constituent" download (`ind_nifty50list.csv`) | `aura ingest index --snapshot FILE --as-of YYYY-MM-DD` |
| NIFTY 50 historical changes | niftyindices.com → press releases on index changes / rebalancing | edit `reference/nifty50_changes.csv`, then `aura ingest index --changes reference/nifty50_changes.csv` |
| Corporate actions | nseindia.com → Companies → Corporate Filings → Corporate Actions, "Equity", choose a date range, download CSV (`CF-CA-equities*.csv`) | `aura ingest corporate-actions FILE` |
| Corporate actions missing from every automatic source | NSE announcements (`An*.txt` in the daily PR bundle), the bhavcopy and the ETF file | edit `reference/corporate_actions_supplement.csv`, then `aura ingest corporate-actions-supplement` |
| Bhavcopy (if the scripted download is blocked) | nseindia.com → Market Data → All Reports → Capital Market (Equities) → Bhavcopy | `aura ingest bhavcopy --files FILE.zip ...` |

## Building the NIFTY 50 change history

This is the one Phase 1 task that is manual by nature, and it decides whether every later
backtest is free of survivorship bias.

1. Pick a coverage start, for example 2015-01-01 (about 10 years). The further back you go,
   the more press releases you need to read.
2. For every semi-annual rebalance (usually effective late March and late September) and
   every ad-hoc replacement (mergers, delistings, F&O exits), add one `REMOVE` and one `ADD`
   row with the press release as `source`.
3. Load the current constituent list as the snapshot, load the changes, and run
   `aura build membership --coverage-start 2015-01-01`.
4. The command warns whenever a reconstructed period does not have exactly 50 members.
   That usually means a missed or mistyped change. Fix the CSV and rebuild until it's clean.

Corporate actions: download the full range you are backtesting. Rows the parser can't
interpret with confidence (demergers, schemes of arrangement, odd wordings) are kept and
listed under `corporate_action_needs_review` in the data quality report.

The export is validated before anything is loaded. Validation checks the required columns
(SYMBOL, PURPOSE, EX-DATE), lists missing and unexpected columns, and lists every date it
cannot read. Rows with a blank ex-date are kept as `needs_review`, using the record date.
Rows with no date at all are listed in `reports/ca_export_unusable_rows.csv`. The
original file is never changed: its SHA-256 is checked before and after reading, and a
copy is archived under `data/raw/nse/ca_export/`. Each export row is reconciled with the
actions already held, and the results go to `reports/ca_export_reconciliation.csv`.

## The corporate-actions supplement

`corporate_actions_supplement.csv` holds share-count actions that no automatic source
records. They are missing from the Bc files, and either predate NSE's MCAP file
(2024-02-01) or are ETFs, which MCAP does not cover. Each row gives the action type, the
price ratio and the evidence: the NSE files it was read from, with quotes.

- A row whose ex-date is an announced record date is applied.
- A row whose ex-date or ratio had to be inferred (`price_move`, `first_session_new_isin`)
  is loaded as `needs_review`. It is applied only when the price move confirms it, and it
  stays listed in the quality report.

Add rows only with evidence.
