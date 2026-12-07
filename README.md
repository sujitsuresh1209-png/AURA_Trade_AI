# AURA Trade AI

**Autonomous Unified Reinforcement-learning Agent for Indian Markets.** This is a personal
research engine for systematic swing and positional trading of NSE cash equities.

The project follows one rule: no model joins the system unless it beats the current best
strategy on untouched out-of-sample data after realistic costs. See
[docs/ROADMAP.md](docs/ROADMAP.md) for the locked plan.

> **Current stage: Phase 2 (backtester, Indian cost model, first XGBoost model) is
> implemented and awaiting review.** Phase 1 is approved for the restricted NIFTY 50
> research universe only.
>
> The measured result: the first XGBoost model shows **no** out-of-sample advantage. It lost
> 22% after costs on the untouched 2025-12 to 2026-12 holdout and is rejected as a trading
> strategy. See [docs/PHASE2_REPORT.md](docs/PHASE2_REPORT.md).
>
> **Phase 2.1 (cost model and accounting verification): CONDITIONAL PASS.**
> - Cash, holdings and P&L now reconcile every session, against an independent replay of
>   the fills.
> - Corporate actions conserve shares, and dividends are counted once.
> - The cost formulas match an independent calculator.
> - Four small cost defects and fractional-share trims were corrected; no conclusion
>   changed.
> - Broker charges and most statutory rates are secondary-sourced, not verified.
> - Returns are pre-tax. Settlement is not modelled, but was measured as not affecting any
>   reported trade.
>
> See [section 15 of the report](docs/PHASE2_REPORT.md#15-phase-21-cost-model-and-accounting-verification).
>
> **Phase 3, stages 3.1–3.3 (sequence models): implemented; results EXPLORATORY.**
> - Built: sequence windows, training-only scaling, the 10-session excess-return target,
>   linear / MLP / same-target XGBoost controls, GRU and LSTM, an exploratory walk-forward
>   (ranges 1 -> 2, 1–2 -> 3, 1–3 -> 6) with purge, embargo, label-shuffle controls and a
>   live-versus-precomputed check.
> - Result: no model beat equal weight (60%) after costs in any fold, and no ranking signal
>   is distinguishable from zero. GRU and LSTM did not beat a ridge regression. All models
>   are rejected as trading strategies; the ridge is kept as the research baseline.
> - Every accepted range had already been examined, so none of this is independent
>   out-of-sample evidence. See [docs/PHASE3_REPORT.md](docs/PHASE3_REPORT.md).
>
> **Phase 1 historical extension 2019–2022: built and SEALED, not evaluated.**
> - NIFTY 50 data for 2019-01-01..2022-12-31 (prices, membership from NSE Indices press
>   releases, corporate actions, calendar, index levels) is in a separate database and under
>   `data/sealed/phase1_2019_2022/` (outside Git), with a SHA-256 manifest.
> - It is not part of the accepted ranges. `get_prices` and the backtest gateway refuse it
>   (`aura.sealed`), and no evaluation protocol is approved. No model or backtest has been
>   run on it. See [docs/PHASE1_HISTORICAL_EXTENSION_2019_2022.md](docs/PHASE1_HISTORICAL_EXTENSION_2019_2022.md).
> - Phase 1.1 closure audit (audit only, still sealed):
>   [docs/PHASE1_1_CLOSURE_AUDIT.md](docs/PHASE1_1_CLOSURE_AUDIT.md).
> - Future evaluation options and the recommended forward-validation protocol (design only):
>   [docs/PHASE3_FUTURE_EVALUATION_PROTOCOL.md](docs/PHASE3_FUTURE_EVALUATION_PROTOCOL.md).
>
> There is no live trading, paper trading or broker connection. The Transformer, ensembles
> and later phases are not authorised.

## Phase 3 commands

Needs the optional extra: `pip install -e ".[dev,dl]"` (CPU PyTorch is enough). Results go to
`reports/phase3/` and checkpoints to `models/phase3/`; neither is committed.

```bash
aura research run --models linear,mlp,xgboost_excess --tag stage1
```

```bash
aura research run --models gru --tag stage2_gru
```

```bash
aura research run --models lstm --tag stage3_lstm
```

The configuration `experiments/phase3.toml` was committed before any result was produced;
the loader refuses a Phase 3 configuration that is not marked exploratory or that names a
holdout.

## Phase 2 commands

All research runs go through the Phase 1 gate (`load_backtest_data`), on the six accepted
NIFTY 50 ranges only. Outputs go to `reports/`, which is not committed.

```bash
aura ingest index-levels --start 2023-01-02 --end 2026-12-03
```

```bash
aura backtest run --config experiments/phase2.toml
```

The second command runs the development walk-forward on ranges 1–5. Add `--holdout` to
include range 6; that has been done once, at commit 3e587cf.

## What Phase 1 gives you

| Capability | Module |
|---|---|
| Download NSE bhavcopies in both formats (legacy until July 2024, UDiFF after). Downloads are rate-limited, cached and resumable | `aura.data.bhavcopy`, `aura.data.http` |
| Trading calendar derived from the days NSE actually published data. A missing file is never assumed to be a holiday: price continuity (`PREVCLOSE`) verifies each gap | `aura.calendar`, `aura.data.continuity` |
| One stable `security_id` per company across symbol renames and ISIN changes | `aura.data.securities` |
| Corporate-action parsing (splits, bonuses, consolidations, rights, dividends, demergers) | `aura.data.corporate_actions` |
| Raw prices stored untouched. Split-adjusted and total-return series computed on read. Already-adjusted input is refused | `aura.data.adjust` |
| Point-in-time index membership, rebuilt from official change events | `aura.data.membership` |
| Validation (duplicates, OHLC sanity, truncated files, gaps, stale prices, extreme moves, unrecorded corporate actions) and Markdown/JSON quality reports | `aura.data.validation`, `aura.data.quality_report` |

## Setup on your laptop

You need Python 3.11 or newer and PostgreSQL 14 or newer. The easiest way to get PostgreSQL
is Docker Desktop. A native PostgreSQL install also works.

```bash
git clone https://github.com/sujitsuresh1209-png/AURA_Trade_AI.git
```

```bash
cd AURA_Trade_AI
```

```bash
python -m venv .venv
```

Activate the virtual environment. On Windows PowerShell use `.venv\Scripts\Activate.ps1`.
On macOS or Linux use `source .venv/bin/activate`.

```bash
pip install -e ".[dev]"
```

```bash
docker compose up -d
```

Copy `.env.example` to `.env`. Its defaults match the Docker database.

```bash
aura db init
```

## Loading data

Load prices first. The first full run downloads about 2,500 files at one request every
1.5 seconds, so it takes over an hour. It's safe to stop and rerun, because days that are
already loaded are skipped.

```bash
aura ingest bhavcopy --start 2015-01-01 --end 2025-12-31
```

If NSE blocks scripted downloads from your network, download the files from the NSE
website and load them directly:

```bash
aura ingest bhavcopy --files path/to/*.zip
```

Build the security master after every price load:

```bash
aura build securities
```

Load the share capital next. Rights adjustments need the face value on the ex-date, which
comes from NSE's daily share capital (face value and issue size, from the MCAP file in the
PR bundle; available from 2024-02-01) and the security master. Load these **before** the
corporate actions. Otherwise rights are held as `needs_review` and not adjusted, and the
ingest logs a warning.

```bash
aura ingest mcap --start 2024-02-01 --end 2026-12-03
```

Load corporate actions from NSE's official daily book-closure files. These are downloaded
from the NSE archive and cached; re-running rebuilds the actions from all cached files:

```bash
aura ingest corporate-actions-archive --start 2022-12-01 --end 2026-12-03
```

The book-closure files miss some actions (see
[docs/PHASE1_VERIFICATION.md](docs/PHASE1_VERIFICATION.md)). Further sources fill the
gaps. Each is rebuilt independently (the `source` column), and an event held by two
sources is applied once.

Actions documented by hand from NSE's announcements, each row with its evidence:

```bash
aura ingest corporate-actions-supplement
```

NSE's corporate-actions export, downloaded in a browser as described in
[reference/README.md](reference/README.md). The file is validated first and never
modified; nothing is loaded unless validation passes. Actions already held are not added
again, and conflicts are stored as `needs_review`. The reports are written to
`reports/ca_export_*`:

```bash
aura ingest corporate-actions data/manual/CF-CA-equities.csv
```

Then reconcile the share capital with the recorded actions. This adds price-confirmed
actions the other sources missed and writes `reports/share_capital_reconciliation.csv`:

```bash
aura reconcile share-capital
```

Some price breaks have no valid adjustment (BSE-listed stocks that resumed after a long
pause, relistings after a capital reduction, an unvalued demerger). They are listed with
their evidence in `reference/price_discontinuities.csv`. `get_prices` and the backtest
universe check refuse any range that spans one.

Rights issues and demergers are adjusted by NSE's method (TERP; the Special Pre-Open
price). An adjustment that no independent evidence confirms is not trusted: `get_prices`
and the backtest universe check also refuse an adjusted range that spans one. The evidence
is the price move, the company's announcement (`reference/rights_announcements.csv`), or
the spun-off company's listing price (`reference/demerger_entitlements.csv`). To list the
status of every rights issue and demerger, run:

```bash
aura report events
```

Load NIFTY 50 membership. You need the current constituent list, plus the change history
you compiled in `reference/nifty50_changes.csv`:

```bash
aura ingest index --snapshot data/manual/ind_nifty50list.csv --as-of 2026-12-03 --changes reference/nifty50_changes.csv
```

```bash
aura build membership --coverage-start 2015-01-01
```

Check data quality. This writes a report to `reports/` and exits non-zero if errors are
found:

```bash
aura quality
```

## Verifying the data

- **Check files without a database.** `aura inspect bhavcopy FILE...` parses the files and
  runs row-level checks.
- **Check the trading calendar.** `aura build calendar` classifies every date that had no
  file as `holiday_verified`, `missing_suspected` or `unverified`. It runs automatically
  after every ingest.
- **Check backtest eligibility.** `aura check eligibility --start … --end …` checks every
  session: verified membership, a price for every listed member, no discontinuity, no
  unverified adjustment. It lists the sub-ranges the backtest gate accepts.
  `aura check universe --start … --end …` is the gate itself.
- **Load backtest data.** `aura backtest-data --start … --end …` is the one entry point for
  backtest data. It runs the gate, then returns the members' adjusted prices for each
  session and which members were tradable. It refuses raw prices, and no command-line
  option overrides it.
- **Check the availability assumption.** `aura report publication-times` compares the
  server's publication time against the assumed end-of-day availability time (23:59 IST by
  default; set it with `AURA_EOD_AVAILABLE_TIME`).

The step-by-step checklist for validating Phase 1 against real NSE data is in
[docs/PHASE1_VERIFICATION.md](docs/PHASE1_VERIFICATION.md).

Schema changes ship as numbered migrations in `src/aura/db/migrations/`. Running
`aura db init` again applies any new ones and keeps your data.

## Using the data

```bash
aura prices RELIANCE --start 2024-01-01 --adjust split
```

```bash
aura universe 2019-06-03
```

From Python or a notebook:

```python
from datetime import date

from aura.config import get_settings
from aura.db.connection import connect
from aura.pipeline import get_prices, universe

with connect(get_settings().database_url) as conn:
    members = universe(conn, "NIFTY 50", date(2019, 6, 3))
    df = get_prices(conn, "RELIANCE", adjust="total")   # "none" | "split" | "total"
```

A backtest takes its data only from `aura.backtest_data.load_backtest_data(conn, start, end)`.
That runs the gate and refuses ranges it doesn't accept. `get_prices` is for research and
charts. `tests/test_backtest_gate_architecture.py` fails if package code reads prices any
other way or passes a diagnostic override.

Use `split` adjustment for indicators and price levels, and `total` for return
calculations. Adjusted prices are anchored at `end`: an event after `end` changes nothing
returned. `get_prices` raises `PriceDiscontinuityError` or `UnverifiedAdjustmentError`
rather than return a range across a break it can't adjust reliably. `universe()` marks
members without a price that day as `tradable=False`.

## Tests

Run the unit tests:

```bash
pytest -q
```

The end-to-end tests run against a real PostgreSQL. **The test deletes everything in that
database.** For safety, it refuses any database whose name does not contain "test".

```bash
AURA_TEST_DATABASE_URL=postgresql://aura:aura@localhost:5432/aura_test pytest -q
```

GitHub Actions runs both on every push.

Read-only integration tests against a database built from the genuine NSE files are
skipped unless you point them at it:

```bash
AURA_REAL_DATABASE_URL=postgresql://.../aura_real pytest -m realdata
```

## Known limitations and assumptions

- **The end-of-day data cut-off is an assumption.** EOD data counts as known from 23:59 IST
  on the trade date. It's configurable and checked against server timestamps. Backtests
  must act on it no earlier than the next session.
- **Quality checks are memory-hungry on long histories.** `aura quality` loads the selected
  range into memory. For the full history, run it a few years at a time with
  `--start`/`--end`.
- **NSE changed the bhavcopy format in July 2024.** The parser detects the format from the
  file header, and the downloader tries both URLs.
- **NIFTY 50 history before your `--coverage-start` is unknown.** Queries for earlier dates
  raise an error instead of silently using today's members.
- **Some corporate actions need review.** Mergers, capital reductions and withdrawn
  listings are flagged for manual review. NSE's bhavcopy does not adjust PREVCLOSE for
  corporate actions, so parsed ratios are checked against the raw price move. Demergers use
  the Special Pre-Open Session price and rights use TERP.
- **NSE's book-closure files are not a complete record.** `aura quality` reports a
  `probable_unrecorded_action` error for any fall of more than 40% with no recorded action.
  It also reports share-capital mismatches with NSE's MCAP file, and ISIN changes with no
  recorded split. Supply a missing action from NSE's corporate-actions export or, with
  evidence, in `reference/corporate_actions_supplement.csv`.
- **This project is not investment advice.** No live trading exists. Phase 9 needs
  separate regulatory and broker onboarding.
