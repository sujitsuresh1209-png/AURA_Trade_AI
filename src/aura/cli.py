"""Command-line interface:  aura <group> <command> [options]   (aura --help)"""

from __future__ import annotations

import argparse
import logging
import sys
from datetime import date
from pathlib import Path

import pandas as pd

from aura.config import get_settings


def _date(s: str) -> date:
    return date.fromisoformat(s)


def _connect():
    from aura.db.connection import connect

    return connect(get_settings().database_url)


def cmd_db_init(args) -> int:
    from aura.db.connection import init_schema

    with _connect() as conn:
        applied = init_schema(conn)
    for name in applied:
        print(f"Applied migration {name}")
    print("Schema is up to date.")
    return 0


def cmd_ingest_bhavcopy(args) -> int:
    from aura.pipeline import ingest_bhavcopy_files, ingest_bhavcopy_range

    settings = get_settings()
    with _connect() as conn:
        if args.files:
            summary = ingest_bhavcopy_files(conn, settings, [Path(p) for p in args.files])
        else:
            if not (args.start and args.end):
                print("Give --start and --end, or --files.", file=sys.stderr)
                return 2
            summary = ingest_bhavcopy_range(
                conn, settings, args.start, args.end,
                include_weekends=args.include_weekends, refresh=args.refresh,
            )
    print(summary)
    for d, err in summary.failed[:20]:
        print(f"  FAILED {d}: {err}")
    return 1 if summary.failed else 0


def cmd_ingest_actions(args) -> int:
    from aura.pipeline import ingest_corporate_actions

    with _connect() as conn:
        r = ingest_corporate_actions(conn, Path(args.file), get_settings())
    print("\n".join(r["validation"].lines()))
    if not r["valid"]:
        print("Export NOT loaded: fix or re-download the file (it was not modified).")
        return 1
    skip = {"validation", "valid"}
    print("\n".join(f"{k}: {v}" for k, v in r.items() if k not in skip))
    print("Next: aura reconcile share-capital, then aura quality.")
    return 0


def cmd_ingest_actions_api(args) -> int:
    from aura.data.http import PoliteClient
    from aura.data.nse_ca_api import fetch_range, to_export_csv
    from aura.pipeline import ingest_corporate_actions

    st = get_settings()
    paths = fetch_range(PoliteClient(st.request_delay_seconds, st.request_timeout_seconds, st.max_retries),
                        args.start, args.end, st.raw_dir)
    out = st.raw_dir / "nse" / "ca_api" / f"CF-CA-equities-api_{args.start}_{args.end}.csv"
    out.write_text(to_export_csv(paths), encoding="utf-8")
    print(f"{len(paths)} monthly API responses -> {out}")
    with _connect() as conn:
        r = ingest_corporate_actions(conn, out, st)
    print("\n".join(r["validation"].lines()))
    if not r["valid"]:
        print("Export NOT loaded.")
        return 1
    print("\n".join(f"{k}: {v}" for k, v in r.items() if k not in {"validation", "valid"}))
    return 0


def cmd_ingest_supplement(args) -> int:
    from aura.pipeline import ingest_supplement

    with _connect() as conn:
        r = ingest_supplement(conn, Path(args.file) if args.file else None)
    print("\n".join(f"{k}: {v}" for k, v in r.items()))
    return 0


def cmd_ingest_mcap(args) -> int:
    from aura.pipeline import ingest_share_capital

    with _connect() as conn:
        r = ingest_share_capital(conn, get_settings(), args.start, args.end)
    print("\n".join(f"{k}: {v}" for k, v in r.items()))
    return 0


def cmd_ingest_index_levels(args) -> int:
    from aura.pipeline import ingest_index_levels

    with _connect() as conn:
        r = ingest_index_levels(conn, get_settings(), args.start, args.end)
    missing, invalid, breaks = r["sessions_without_file"], r["invalid_files"], r["nifty50_points_change_breaks"]
    unexplained = breaks[breaks["explained"] == ""] if len(breaks) else breaks
    print(f"sessions loaded: {r['sessions_loaded']}, rows: {r['rows']}, sessions without a file: {len(missing)}, "
          f"invalid files: {len(invalid)}, rows excluded: {len(r['rejected_rows'])}, NIFTY 50 points-change "
          f"breaks: {len(breaks)} ({len(unexplained)} unexplained)")
    for d, why in r["rejected_rows"]:
        print(f"  excluded row on {d}: {why}")
    for d in missing:
        print(f"  no index file for {d}")
    for d, err in invalid:
        print(f"  invalid file for {d}: {err}")
    if len(breaks):
        print(breaks.to_string(index=False))
    return 1 if missing or invalid or len(unexplained) else 0


def cmd_reconcile_share_capital(args) -> int:
    from aura.pipeline import reconcile_share_capital

    with _connect() as conn:
        r = reconcile_share_capital(conn, get_settings())
    print("\n".join(f"{k}: {v}" for k, v in r.items()))
    return 0


def cmd_ingest_actions_archive(args) -> int:
    from aura.pipeline import ingest_corporate_actions_archive

    with _connect() as conn:
        r = ingest_corporate_actions_archive(conn, get_settings(), args.start, args.end)
    print(f"{r['files_in_range']} NSE book-closure files in range; {r['files_read']} cached files resolved "
          f"into {r['actions']} equity actions ({r['previous_rows_replaced']} earlier rows replaced), "
          f"{r['superseded']} superseded listings dropped, {r['withdrawn']} withdrawn without "
          f"relisting, {r['needs_review']} need manual review (listed in the data quality report).")
    return 0


def cmd_ingest_index(args) -> int:
    from aura.pipeline import load_index_inputs

    with _connect() as conn:
        load_index_inputs(
            conn, args.index,
            Path(args.snapshot) if args.snapshot else None, args.as_of,
            Path(args.changes) if args.changes else None,
        )
    print("Index inputs loaded. Next: aura build membership")
    return 0


def cmd_build_securities(args) -> int:
    from aura.pipeline import rebuild_securities

    with _connect() as conn:
        n = rebuild_securities(conn)
    print(f"Security master rebuilt: {n} listings.")
    return 0


def cmd_build_membership(args) -> int:
    from aura.pipeline import rebuild_membership

    from aura.db import repository as repo

    with _connect() as conn:
        warnings = rebuild_membership(conn, args.index, args.coverage_start, args.expected_size)
        intervals, coverage_start, as_of = repo.load_membership(conn, args.index)
        events = len(repo.load_change_events(conn, args.index))
    print(f"Membership rebuilt for {args.index}")
    print(f"  Verified window: {coverage_start} to {as_of} (snapshot date); dates outside it are refused")
    print(f"  Change events used: {events}; membership intervals: {len(intervals)}; "
          f"distinct stocks: {len({i.key for i in intervals})}")
    from aura.data.membership import Membership, read_size_exceptions, size_periods

    exc_path = Path(args.exceptions)
    exceptions = read_size_exceptions(exc_path) if exc_path.is_file() else []
    periods = size_periods(Membership(intervals, coverage_start, as_of), args.expected_size, exceptions)
    unexplained = [p for p in periods if not p.ok]
    print(f"  Size warnings: {len(warnings)} "
          f"({len(warnings) - len(unexplained)} explained by official announcements, {len(unexplained)} unexplained)")
    for p in periods:
        if p.size != args.expected_size:
            tag = f"EXPLAINED by {p.explained_by}" if p.ok else "UNEXPLAINED"
            print(f"  {p.start_date} .. {p.end_date or as_of}: {p.size} members  {tag}")
    return 1 if unexplained else 0


def cmd_build_calendar(args) -> int:
    from aura.pipeline import verify_calendar

    with _connect() as conn:
        counts = verify_calendar(conn, get_settings())
    print("Calendar verified: " + ", ".join(f"{n} {k}" for k, n in sorted(counts.items())))
    if counts.get("missing_suspected"):
        print("  Some no-file dates look like real sessions: run `aura quality` for details.")
    return 1 if counts.get("missing_suspected") else 0


def cmd_inspect_bhavcopy(args) -> int:
    """Parse real files without a database and run row-level checks: step one of validation."""
    from aura.data import bhavcopy
    from aura.data.validation import check_duplicates, check_missing_values, check_ohlc

    bad = 0
    for name in args.files:
        path = Path(name)
        try:
            df = bhavcopy.read_zip(path) if path.suffix.lower() == ".zip" else bhavcopy.parse_csv(path.read_bytes())
        except Exception as exc:
            bad += 1
            print(f"{path.name}: PARSE FAILED: {type(exc).__name__}: {exc}")
            continue
        issues = check_duplicates(df) + check_missing_values(df) + check_ohlc(df)
        eq = df[df["series"] == "EQ"]
        dates = sorted(set(df["trade_date"]))
        print(f"{path.name}: format={df['source_format'].iloc[0]} date={','.join(map(str, dates))} "
              f"rows={len(df)} EQ={len(eq)} series={df['series'].nunique()} issues={len(issues)}")
        for i in issues[:5]:
            print(f"    {i.severity} {i.check} {i.symbol}: {i.detail}")
        if args.show:
            sample = eq[eq["symbol"].isin(args.show)]
            print(sample.drop(columns=["source_format"]).to_string(index=False))
        bad += any(i.severity == "error" for i in issues) or len(dates) != 1
    return 1 if bad else 0


def cmd_publication_times(args) -> int:
    from aura.pipeline import publication_times

    settings = get_settings()
    with _connect() as conn:
        f = publication_times(conn, settings)
    if f.empty:
        print("No publication times recorded yet (they come from files downloaded by `aura ingest bhavcopy`).")
        return 0
    mins = f.loc[f["same_day"], "minutes_after_midnight"]
    fmt = lambda m: f"{int(m) // 60:02d}:{int(m) % 60:02d}"
    print(f"{len(f)} files with a server timestamp; assumed availability {settings.eod_available_time:%H:%M} IST")
    if not mins.empty:
        print(f"  same-day publication: earliest {fmt(mins.min())}, median {fmt(mins.median())}, "
              f"90th percentile {fmt(mins.quantile(0.9))}, latest {fmt(mins.max())}")
    print(f"  published later than assumed: {int(f['after_assumption'].sum())} "
          f"(of which not on the trade date: {int((~f['same_day']).sum())})")
    print("  Note: Last-Modified on archive files can reflect later re-uploads; judge from recent dates.")
    late = f[f["after_assumption"]].tail(args.rows)
    if not late.empty:
        print(late.to_string(index=False))
    return 0


def cmd_quality(args) -> int:
    from aura.pipeline import run_quality

    with _connect() as conn:
        summary, path = run_quality(conn, get_settings(), args.start, args.end)
    sev = summary["by_severity"]
    print(f"{'PASSED' if summary['passed'] else 'FAILED'}: {sev['error']} errors, "
          f"{sev['warning']} warnings, {sev['info']} info. Report: {path}")
    return 0 if summary["passed"] else 1


def cmd_prices(args) -> int:
    from aura.pipeline import get_prices

    with _connect() as conn:
        df = get_prices(conn, args.symbol, args.start, args.end, adjust=args.adjust)
    cols = ["trade_date", "symbol", "series", "open", "high", "low", "close", "volume"]
    if args.adjust != "none":
        cols += ["adj_factor", "adj_close"]
    with pd.option_context("display.width", 200, "display.max_rows", args.rows):
        print(df[cols].tail(args.rows).to_string(index=False))
    if args.csv:
        df.to_csv(args.csv, index=False)
        print(f"Wrote {len(df)} rows to {args.csv}")
    return 0


def cmd_check_universe(args) -> int:
    from aura.pipeline import check_universe

    with _connect() as conn:
        periods = check_universe(conn, args.index, args.start, args.end, args.expected_size,
                                 Path(args.exceptions), args.adjust)
    print(f"{args.index} membership verified for {args.start} to {args.end}: {len(periods)} period(s)")
    for p in periods:
        note = f"  explained: {p.explained_by}" if p.explained_by else ""
        print(f"  {p.start_date} .. {p.end_date or 'snapshot'}: {p.size} members{note}")
    return 0


def cmd_check_quality_scope(args) -> int:
    """Classify a stored quality run's issues by universe scope and nature (read-only)."""
    import json

    from aura.data import quality_scope as qs
    from aura.data.membership import MembershipError
    from aura.data.securities import SymbolResolver
    from aura.db import repository as repo
    from aura.pipeline import load_membership_object

    out_dir = Path(args.out)
    with _connect() as conn:
        conn.read_only = True
        run = conn.execute("SELECT run_id, start_date, end_date, errors, passed FROM data_quality_runs "
                           "WHERE run_id = %s", (args.run_id,)).fetchone()
        if run is None:
            print(f"no quality run {args.run_id}")
            return 2
        _, start, end, _, _ = run
        issues = pd.DataFrame(conn.execute(
            "SELECT check_name, severity, trade_date, symbol, detail FROM data_quality_issues WHERE run_id = %s",
            (args.run_id,)).fetchall(), columns=["check", "severity", "trade_date", "symbol", "detail"])
        m = load_membership_object(conn, args.index)
        res = SymbolResolver(repo.load_security_master(conn))
        actions = repo.load_corporate_actions(conn)
        cal = repo.load_calendar(conn)
        # a run over the whole store records no bounds: use the store's calendar
        start = start or (cal[0] if cal else None)
        end = end or (cal[-1] if cal else None)
        sessions = [d for d in cal if start <= d <= end] if cal else []
    cache: dict = {}

    def members_on(d):
        # Outside the membership coverage (e.g. an issue dated before the first session)
        # membership is unknown: no member on that date; the symbol-level universe test applies.
        if d not in cache:
            try:
                cache[d] = {res.symbol_on(s, d) for s in m.members_on(d)}
            except MembershipError:
                cache[d] = set()
        return cache[d]

    universe = set().union(*(members_on(d) for d in sessions)) - {None} if sessions else set()
    ann = qs.read_annotations(Path(args.annotations)) if args.annotations else None
    classified, problems = qs.classify(issues, members_on, universe, ann, actions, start, end)
    summary = qs.scoped_summary(classified, problems)
    out_dir.mkdir(parents=True, exist_ok=True)
    tag = f"run{args.run_id}"
    (out_dir / f"quality_scope_{tag}.md").write_text(qs.render_markdown(
        classified, summary, {"run": args.run_id, "range": f"{start}..{end}", "index": args.index,
                              "annotations": args.annotations or "(none)"}), encoding="utf-8")
    (out_dir / f"quality_scope_{tag}.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    classified.to_csv(out_dir / f"quality_scope_{tag}.csv", index=False)
    print(f"raw result {summary['raw_result']} ({summary['errors']} errors); universe result "
          f"{summary['universe_result']} ({summary['universe_errors']} on index securities, "
          f"{summary['universe_blocking_errors']} blocking)")
    print("errors by scope:", summary["errors_by_scope"])
    print("errors by nature:", summary["errors_by_nature"])
    for x in problems:
        print("ANNOTATION PROBLEM:", x)
    print(f"written to {out_dir}")
    return 0 if summary["universe_result"] == "CLEAN" else 1


def cmd_check_eligibility(args) -> int:
    from aura.pipeline import backtest_eligibility

    out_dir = get_settings().reports_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    with _connect() as conn:
        e = backtest_eligibility(conn, args.index, args.start, args.end, args.expected_size,
                                 Path(args.exceptions), args.adjust)
    tag = f"{args.index.replace(' ', '').lower()}_{args.start}_{args.end}_{args.adjust}"
    e.days.to_csv(out_dir / f"eligibility_days_{tag}.csv", index=False)
    e.events.to_csv(out_dir / f"eligibility_events_{tag}.csv", index=False)
    d = e.days
    print(f"{args.index} {args.start}..{args.end} ({args.adjust}): {len(d)} sessions; "
          f"{int(d['eligible'].sum())} pass every per-session check; "
          f"{int((~d['membership_verified']).sum())} with unverified membership; "
          f"{int((d['problems'].str.contains('no price')).sum())} with an unpriced listed member; "
          f"{int((d['not_yet_listed'] != '').sum())} with a member not yet listed (not tradable)")
    if (d["not_yet_listed"] != "").any():
        nl = d[d["not_yet_listed"] != ""].groupby("not_yet_listed")["trade_date"].agg(["min", "max", "count"])
        for name, r in nl.iterrows():
            print(f"  not yet listed: {name} {r['min']}..{r['max']} ({r['count']} sessions)")
    for r in d[~d["eligible"]].itertuples():
        print(f"  {r.trade_date}: {r.problems}")
    ev = e.events
    print(f"member events in range: {len(ev)}; restricting: {int(ev['restricts'].sum()) if len(ev) else 0}")
    if len(ev):
        for r in ev[ev["restricts"]].itertuples():
            print(f"  RESTRICTS {r.symbol} {r.action_type} {r.ex_date}: {r.status} ({r.detail})")
    print("full range: " + ("ACCEPTED by the backtest gate" if e.full_range_ok else f"REFUSED: {e.full_range_error}"))
    print("ranges the backtest gate accepts:")
    for a, b in e.windows:
        print(f"  {a} .. {b}")
    print(f"reports written to {out_dir}")
    return 0 if e.full_range_ok and d["eligible"].all() else 1


def cmd_report_events(args) -> int:
    from aura.pipeline import audit_corporate_actions

    out_dir = get_settings().reports_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    with _connect() as conn:
        df = audit_corporate_actions(conn, tuple(args.types))
    path = out_dir / "corporate_action_audit.csv"
    df.to_csv(path, index=False)
    print(df.groupby(["action_type", "status"]).size().to_string())
    print(f"{len(df)} events written to {path}")
    return 0


def cmd_backtest_data(args) -> int:
    from aura.backtest_data import load_backtest_data

    with _connect() as conn:
        b = load_backtest_data(conn, args.start, args.end, args.index, args.adjust, args.expected_size,
                               Path(args.exceptions))
    m = b.members
    print(f"{args.index} {args.start}..{args.end} ({args.adjust}): accepted by the backtest gate")
    print(f"  {m['trade_date'].nunique()} sessions, {m['security_id'].nunique()} member securities, "
          f"{len(b.prices)} price rows, {int((~m['tradable']).sum())} member-sessions not tradable")
    for sym, g in m[~m["tradable"]].groupby("symbol", dropna=False):
        print(f"  not tradable: {sym} {g['trade_date'].min()}..{g['trade_date'].max()} ({len(g)} sessions)")
    if args.out:
        b.prices.to_csv(args.out, index=False)
        m.to_csv(Path(args.out).with_suffix(".members.csv"), index=False)
        print(f"Wrote {args.out} and {Path(args.out).with_suffix('.members.csv')}")
    return 0


def cmd_backtest_run(args) -> int:
    from aura.experiments import configuration, reporting, walk_forward

    cfg = configuration.load(Path(args.config))
    out = Path(args.out) if args.out else get_settings().reports_dir / "phase2" / (
        cfg["name"] + ("_holdout" if args.holdout else "_development"))
    with _connect() as conn:
        r = walk_forward.run(conn, cfg, out, include_holdout=args.holdout)
    print(reporting.range_tables(r["summary"]))
    print(f"Wrote {out}")
    return 0


def cmd_research_run(args) -> int:
    import subprocess

    from aura.experiments import configuration, deep_walk_forward, reporting

    cfg = configuration.load_phase3(Path(args.config))
    models = [m.strip() for m in args.models.split(",") if m.strip()]
    unknown = [m for m in models if m not in cfg["models"]]
    if unknown:
        raise ValueError(f"models not in the configuration: {unknown}")
    tag = args.tag or "_".join(models)
    out = Path(args.out) if args.out else get_settings().reports_dir / "phase3" / f"{cfg['name']}_{tag}"
    model_dir = Path(args.model_dir) if args.model_dir else Path("models") / "phase3" / f"{cfg['name']}_{tag}"
    try:
        commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
        dirty = bool(subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], capture_output=True,
                                    text=True, check=True).stdout.strip())
        commit += "+uncommitted-changes" if dirty else ""
    except (OSError, subprocess.CalledProcessError):
        commit = "unknown"
    with _connect() as conn:
        r = deep_walk_forward.run(conn, cfg, out, model_dir, models, commit)
    print("EXPLORATORY results (every accepted range was examined in Phase 2):")
    print(reporting.range_tables(r["summary"]))
    print(f"Wrote {out} (checkpoints in {model_dir})")
    return 0


def cmd_universe(args) -> int:
    from aura.pipeline import universe

    with _connect() as conn:
        df = universe(conn, args.index, args.date)
    print(f"{args.index} on {args.date}: {len(df)} members")
    print(", ".join(df["symbol"].astype(str)))
    return 0


def cmd_sealed_mark(args) -> int:
    from aura.sealed import SEALED_DATASETS, mark_database

    with _connect() as conn:
        mark_database(conn, args.dataset)
    ds = SEALED_DATASETS[args.dataset]
    print(f"Database marked as the sealed store for {ds.dataset_id} ({ds.start}..{ds.end}). "
          "Its prices cannot be read through get_prices or the backtest gateway.")
    return 0


def cmd_sealed_verify(args) -> int:
    from aura.sealed import verify_manifest

    problems = verify_manifest(Path(args.root))
    for x in problems[:50]:
        print(f"  {x}")
    print("manifest intact" if not problems else f"{len(problems)} problem(s)")
    return 1 if problems else 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="aura", description="AURA Trade AI: Phase 1 data foundation")
    p.add_argument("-v", "--verbose", action="store_true")
    sub = p.add_subparsers(dest="group", required=True)

    db = sub.add_parser("db", help="database").add_subparsers(dest="cmd", required=True)
    db.add_parser("init", help="create or update tables").set_defaults(func=cmd_db_init)

    ing = sub.add_parser("ingest", help="load source data").add_subparsers(dest="cmd", required=True)
    b = ing.add_parser("bhavcopy", help="NSE end-of-day prices")
    b.add_argument("--start", type=_date)
    b.add_argument("--end", type=_date)
    b.add_argument("--files", nargs="+", help="load hand-downloaded bhavcopy zip/csv files instead")
    b.add_argument("--include-weekends", action="store_true", help="also try Saturdays/Sundays (special sessions)")
    b.add_argument("--refresh", action="store_true", help="re-download and reload dates already loaded")
    b.set_defaults(func=cmd_ingest_bhavcopy)
    a = ing.add_parser("corporate-actions", help="NSE corporate actions CSV export (CF-CA-equities*.csv)")
    a.add_argument("file")
    a.set_defaults(func=cmd_ingest_actions)
    ap = ing.add_parser("corporate-actions-api",
                        help="NSE corporate actions JSON (same rows as the CF-CA export) for --start..--end")
    ap.add_argument("--start", type=_date, required=True)
    ap.add_argument("--end", type=_date, required=True)
    ap.set_defaults(func=cmd_ingest_actions_api)
    aa = ing.add_parser("corporate-actions-archive",
                        help="corporate actions from NSE's daily book-closure files (official archive)")
    aa.add_argument("--start", type=_date, required=True)
    aa.add_argument("--end", type=_date, required=True)
    aa.set_defaults(func=cmd_ingest_actions_archive)
    sp = ing.add_parser("corporate-actions-supplement",
                        help="actions documented from NSE announcements (reference/corporate_actions_supplement.csv)")
    sp.add_argument("file", nargs="?")
    sp.set_defaults(func=cmd_ingest_supplement)
    mc = ing.add_parser("mcap", help="face value and issue size from NSE's daily MCAP files (PR bundle)")
    mc.add_argument("--start", type=_date, help="download missing files for sessions from this date")
    mc.add_argument("--end", type=_date)
    mc.set_defaults(func=cmd_ingest_mcap)
    bt = sub.add_parser("backtest", help="Phase 2 backtests").add_subparsers(dest="cmd", required=True)
    br = bt.add_parser("run", help="run an experiment configuration on the accepted ranges")
    br.add_argument("--config", default="experiments/phase2.toml")
    br.add_argument("--out", help="output directory (default reports/phase2/<name>_development)")
    br.add_argument("--holdout", action="store_true", help="also evaluate the final holdout range (run once)")
    br.set_defaults(func=cmd_backtest_run)
    rs = sub.add_parser("research", help="Phase 3 exploratory model research").add_subparsers(dest="cmd",
                                                                                             required=True)
    rr = rs.add_parser("run", help="walk-forward folds for the listed models (results are exploratory)")
    rr.add_argument("--config", default="experiments/phase3.toml")
    rr.add_argument("--models", required=True, help="comma-separated: linear,mlp,xgboost_excess,gru,lstm")
    rr.add_argument("--tag", help="output name suffix (default: the model list)")
    rr.add_argument("--out", help="output directory (default reports/phase3/<name>_<tag>)")
    rr.add_argument("--model-dir", help="checkpoint directory (default models/phase3/<name>_<tag>)")
    rr.set_defaults(func=cmd_research_run)
    il = ing.add_parser("index-levels", help="daily index values from NSE's ind_close_all files")
    il.add_argument("--start", type=_date, required=True)
    il.add_argument("--end", type=_date, required=True)
    il.set_defaults(func=cmd_ingest_index_levels)
    ix = ing.add_parser("index", help="index constituent snapshot and/or change events")
    ix.add_argument("--index", default="NIFTY 50")
    ix.add_argument("--snapshot", help="constituent list CSV (e.g. ind_nifty50list.csv)")
    ix.add_argument("--as-of", type=_date, help="date the snapshot was valid for")
    ix.add_argument("--changes", help="change events CSV (see reference/nifty50_changes.csv)")
    ix.set_defaults(func=cmd_ingest_index)

    bld = sub.add_parser("build", help="rebuild derived tables").add_subparsers(dest="cmd", required=True)
    bld.add_parser("securities", help="security master from prices").set_defaults(func=cmd_build_securities)
    bld.add_parser("calendar", help="trading calendar + holiday/missing-data verification").set_defaults(
        func=cmd_build_calendar)
    m = bld.add_parser("membership", help="point-in-time index membership")
    m.add_argument("--index", default="NIFTY 50")
    m.add_argument("--coverage-start", type=_date, required=True,
                   help="earliest date from which your change list is complete")
    m.add_argument("--expected-size", type=int, default=50)
    m.add_argument("--exceptions", default="reference/nifty50_size_exceptions.csv",
                   help="officially announced non-standard size periods (CSV)")
    m.set_defaults(func=cmd_build_membership)

    rc = sub.add_parser("reconcile", help="cross-check sources").add_subparsers(dest="cmd", required=True)
    rc.add_parser("share-capital", help="MCAP share-count changes vs recorded corporate actions").set_defaults(
        func=cmd_reconcile_share_capital)

    q = sub.add_parser("quality", help="data quality checks and report")
    q.add_argument("--start", type=_date)
    q.add_argument("--end", type=_date)
    q.set_defaults(func=cmd_quality)

    pr = sub.add_parser("prices", help="show prices for a symbol")
    pr.add_argument("symbol")
    pr.add_argument("--start", type=_date)
    pr.add_argument("--end", type=_date)
    pr.add_argument("--adjust", choices=["none", "split", "total"], default="split")
    pr.add_argument("--rows", type=int, default=15)
    pr.add_argument("--csv", help="also write all rows to this CSV file")
    pr.set_defaults(func=cmd_prices)

    sl = sub.add_parser("sealed", help="sealed holdout datasets (no price access)").add_subparsers(
        dest="cmd", required=True)
    sm = sl.add_parser("mark", help="mark the (empty) connected database as a sealed dataset's store")
    sm.add_argument("--dataset", required=True, choices=["phase1_2019_2022"])
    sm.set_defaults(func=cmd_sealed_mark)
    sv = sl.add_parser("verify", help="re-check a sealed directory against its manifest checksums")
    sv.add_argument("--root", required=True)
    sv.set_defaults(func=cmd_sealed_verify)

    ins = sub.add_parser("inspect", help="check files without a database").add_subparsers(dest="cmd", required=True)
    ib = ins.add_parser("bhavcopy", help="parse bhavcopy zip/csv files and run row-level checks")
    ib.add_argument("files", nargs="+")
    ib.add_argument("--show", nargs="+", metavar="SYMBOL", help="print these symbols' rows")
    ib.set_defaults(func=cmd_inspect_bhavcopy)

    rep = sub.add_parser("report", help="diagnostic reports").add_subparsers(dest="cmd", required=True)
    pt = rep.add_parser("publication-times", help="actual file publication times vs. the EOD assumption")
    pt.add_argument("--rows", type=int, default=20)
    pt.set_defaults(func=cmd_publication_times)
    ev = rep.add_parser("events", help="verification status of every rights issue and demerger")
    ev.add_argument("--types", nargs="+", default=["rights", "demerger"])
    ev.set_defaults(func=cmd_report_events)

    chk = sub.add_parser("check", help="gates that must pass before a backtest").add_subparsers(
        dest="cmd", required=True)
    cu = chk.add_parser("universe", help="verified membership coverage for a date range")
    cu.add_argument("--start", type=_date, required=True)
    cu.add_argument("--end", type=_date, required=True)
    cu.add_argument("--index", default="NIFTY 50")
    cu.add_argument("--expected-size", type=int, default=50)
    cu.add_argument("--exceptions", default="reference/nifty50_size_exceptions.csv")
    cu.add_argument("--adjust", choices=["none", "split", "total"], default="total",
                    help="price mode whose adjustments must all be verified (default total)")
    cu.set_defaults(func=cmd_check_universe)

    bd = sub.add_parser("backtest-data", help="gate-checked prices and membership for a backtest (no simulation)")
    bd.add_argument("--start", type=_date, required=True)
    bd.add_argument("--end", type=_date, required=True)
    bd.add_argument("--index", default="NIFTY 50")
    bd.add_argument("--adjust", choices=["split", "total"], default="total")
    bd.add_argument("--expected-size", type=int, default=50)
    bd.add_argument("--exceptions", default="reference/nifty50_size_exceptions.csv")
    bd.add_argument("--out", help="write the prices to this CSV (and members to .members.csv)")
    bd.set_defaults(func=cmd_backtest_data)

    ce = chk.add_parser("eligibility", help="per-session backtest-data eligibility and accepted ranges")
    ce.add_argument("--start", type=_date, required=True)
    ce.add_argument("--end", type=_date, required=True)
    ce.add_argument("--index", default="NIFTY 50")
    ce.add_argument("--expected-size", type=int, default=50)
    ce.add_argument("--exceptions", default="reference/nifty50_size_exceptions.csv")
    ce.add_argument("--adjust", choices=["none", "split", "total"], default="total")
    ce.set_defaults(func=cmd_check_eligibility)

    cq = chk.add_parser("quality-scope", help="classify a stored quality run's issues by universe scope and "
                        "nature (read-only; the raw verdict is unchanged)")
    cq.add_argument("--run-id", type=int, required=True)
    cq.add_argument("--index", default="NIFTY 50")
    cq.add_argument("--annotations", help="genuine-market-event annotations CSV (sourced rows only)")
    cq.add_argument("--out", required=True, help="directory for the report (keep outside sealed directories)")
    cq.set_defaults(func=cmd_check_quality_scope)

    u = sub.add_parser("universe", help="index members on a date")
    u.add_argument("date", type=_date)
    u.add_argument("--index", default="NIFTY 50")
    u.set_defaults(func=cmd_universe)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    logging.basicConfig(
        level=logging.INFO if args.verbose else logging.WARNING,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    try:
        return args.func(args)
    except Exception as exc:  # concise errors for expected failures
        if args.verbose:
            raise
        print(f"error: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
