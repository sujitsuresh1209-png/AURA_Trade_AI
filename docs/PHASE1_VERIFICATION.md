# Phase 1 verification against real NSE data

Phase 1 is **implemented but not yet validated on real data**. Every test so far uses
synthetic files written in NSE's formats, because the development container cannot reach
NSE. This checklist is the validation. Do the steps in order and note what you see.
Anything unexpected is a finding to report, not something to work around.

## 0. Setup and tests

Follow the README setup. Then create a test database and run every test, including the
PostgreSQL ones. **The test database is wiped by the tests.**

```bash
docker exec aura-postgres createdb -U aura aura_test
```

```bash
AURA_TEST_DATABASE_URL=postgresql://aura:aura@localhost:5432/aura_test pytest -q
```

Expected: all tests pass and none are skipped. On Windows PowerShell, set the variable
first: `$env:AURA_TEST_DATABASE_URL="postgresql://aura:aura@localhost:5432/aura_test"`.

## 1. Parser against real files (no database)

Download the following by hand from the NSE website (Market Data → All Reports → Capital
Market → Bhavcopy). Pick dates on both sides of the July 2024 format change and a split
date:

- one legacy-format day, e.g. 2023-12-01 (`cm01DEC2023bhav.csv.zip`)
- one UDiFF-format day, e.g. 2024-12-02
- the last legacy day and the first UDiFF day you can find around 5–8 July 2024

```bash
aura inspect bhavcopy data/manual/*.zip --show RELIANCE TCS
```

Check that:

- each file parses, shows one date and reports `issues=0`
- RELIANCE/TCS open, high, low, close, prev close and volume match the NSE website for that day
- the format reported (legacy/udiff) is what you expect

If parsing fails, send me the exact error and the CSV header line.

## 2. Scripted download: a short range

Download one month that includes a holiday, for example March 2024 (Holi):

```bash
aura db init
```

```bash
aura ingest bhavcopy --start 2024-03-01 --end 2024-03-31
```

Check that:

- no `failed` dates appear. If every request fails with 403, NSE is blocking scripts from
  your network: use `--files` with hand-downloaded files instead and report it.
- `aura build calendar` shows the holiday(s) as `holiday_verified`, not `missing_suspected`.

## 3. Holiday vs. missing-file check (your requirement)

Simulate a lost file by loading a month with one trading day left out. Use a separate,
throwaway database so your real one stays clean:

```bash
docker exec aura-postgres createdb -U aura aura_verify
```

Point `AURA_DATABASE_URL` in `.env` at `.../aura_verify` for this step, then:

```bash
aura db init
```

```bash
aura ingest bhavcopy --start 2024-03-01 --end 2024-03-13
```

```bash
aura ingest bhavcopy --start 2024-03-15 --end 2024-03-31
```

```bash
aura quality
```

Expected: the result is **FAILED** with a `missing_session` error on 2024-03-15. That
means 14 March, a real trading day you never loaded, was detected from prices. Holi
(25 March 2024) must appear as `holiday_verified` in `aura build calendar`, not as an
error. Afterwards, set `AURA_DATABASE_URL` back to your main database.

## 4. Publication-time assumption (18:00 IST)

After loading via the scripted downloader (not `--files`):

```bash
aura report publication-times
```

This shows the server's Last-Modified time for each file. Look at recent dates: archive
files re-uploaded later carry later timestamps. If same-day publication is regularly later
than 18:00, set `AURA_EOD_AVAILABLE_TIME` in `.env` and record the evidence in the
ROADMAP.

## 5. Corporate actions

Download NSE corporate actions (equity) for the same period and a few known events. Load
them and check the parsing:

```bash
aura ingest corporate-actions data/manual/CF-CA-equities.csv
```

Then check `needs_review` items in the quality report, and inspect one known split. Choose
a NIFTY 50 stock that split during your loaded range and compare raw against adjusted
prices around the ex-date:

```bash
aura prices SYMBOL --start YYYY-MM-DD --end YYYY-MM-DD --adjust split --rows 10
```

Expected: `close` jumps on the ex-date, `adj_close` does not, and the quality report shows
no `unrecorded_corporate_action` for that stock and date.

## 6. Full history and NIFTY 50 membership

Load the full range (it resumes if interrupted), build securities, compile the change list
(see `reference/README.md`) and build membership. Then spot-check two or three dates
against NSE Indices press releases:

```bash
aura universe 2020-03-31
```

## What to send back

- output of `pytest -q`
- output of steps 1–5 (copy and paste)
- the latest `reports/data_quality_*.md`
- anything that looked wrong, even if small
