"""Classify data-quality issues by universe scope and nature, without suppressing any.

The validation checks (aura.data.validation) and the raw quality verdict stay exactly as
they are: a run with any error is FAILED. This module adds two labels to every issue so a
reviewer can see what an error actually affects:

scope
    ``member_on_date``              the security was an index member on the issue date
    ``universe_security_other_date`` one of the index's securities in the period, on a
                                    date it was not a member (matters for feature lookbacks)
    ``outside_universe``            never an index member in the period
    ``market_wide``                 no symbol (a whole-session issue)

nature
    ``data_quality``                unexplained: a possible data error (default)
    ``unresolved_corporate_action`` a corporate action is recorded near the date but cannot
                                    be applied (no ratio / needs review), or the check itself
                                    is a corporate-action review check
    ``minimum_tick_move``           a one-tick price change at the bottom of the price grid
                                    (e.g. 0.10 -> 0.05): a genuine trade, not a share-count event
    ``genuine_market_event``        only by an explicit, sourced annotation (see below)
    ``informational``               info-severity issues

Genuine market events are never inferred. An annotation file lists (symbol, trade_date,
check, source, reason); it may only annotate price-move checks, every row needs a source,
and an annotation inside the checked date range that matches no issue is reported as stale,
so an annotation cannot silently outlive the finding it explains.

The universe verdict is CLEAN only when no error in the index's securities is left other
than annotated genuine market events. Every other error stays counted, listed and blocking.
In particular a probable unrecorded action in the universe is never cleared automatically,
whatever its nature, so detection of genuine unrecorded actions is preserved.
"""
from __future__ import annotations

import re
from collections.abc import Callable
from datetime import date
from pathlib import Path

import pandas as pd

from aura.data.validation import ACTION_SEARCH_DAYS

ANNOTATABLE_CHECKS = frozenset({"probable_unrecorded_action", "extreme_move"})
CORPORATE_ACTION_CHECKS = frozenset({"corporate_action_needs_review", "action_source_conflict",
                                     "unrecorded_corporate_action", "isin_change_unexplained"})
UNIVERSE_SCOPES = ("member_on_date", "universe_security_other_date")
TICK = 0.05  # NSE equity tick size throughout 2019-2022
ANNOTATION_COLUMNS = ["symbol", "trade_date", "check", "source", "reason"]

_PRICES = re.compile(r"^close ([\d.]+) vs (?:previous close|last traded close) ([\d.]+)")


def read_annotations(path: Path | None) -> pd.DataFrame:
    """Read and validate a genuine-market-event annotation file (empty frame if no path)."""
    if path is None or not Path(path).is_file():
        return pd.DataFrame(columns=ANNOTATION_COLUMNS)
    a = pd.read_csv(path, dtype=str).fillna("")
    missing = [c for c in ANNOTATION_COLUMNS if c not in a.columns]
    if missing:
        raise ValueError(f"{path}: missing columns {missing}")
    for r in a.itertuples(index=False):
        if r.check not in ANNOTATABLE_CHECKS:
            raise ValueError(f"{path}: {r.symbol} {r.trade_date}: only {sorted(ANNOTATABLE_CHECKS)} can be "
                             f"annotated as genuine market events, not {r.check!r}")
        if not r.source.strip() or not r.reason.strip():
            raise ValueError(f"{path}: {r.symbol} {r.trade_date}: an annotation needs a source and a reason")
    a["trade_date"] = pd.to_datetime(a["trade_date"]).dt.date
    if a.duplicated(["symbol", "trade_date", "check"]).any():
        raise ValueError(f"{path}: duplicate annotation rows")
    return a[ANNOTATION_COLUMNS]


def is_minimum_tick_move(detail: str, tick: float = TICK) -> bool:
    """True for a fall of exactly one tick from the second price step (e.g. 0.10 -> 0.05)."""
    m = _PRICES.match(detail or "")
    if not m:
        return False
    close, ref = float(m.group(1)), float(m.group(2))
    return abs((ref - close) - tick) < 1e-9 and ref <= 2 * tick + 1e-9


def _recorded_unusable_action(actions: pd.DataFrame, symbol: str, d: date) -> str:
    """Purpose text of a recorded action near ``d`` that the adjuster cannot apply, if any."""
    if actions is None or actions.empty:
        return ""
    g = actions[actions["symbol"] == symbol]
    if g.empty:
        return ""
    near = (pd.to_datetime(g["ex_date"]) - pd.Timestamp(d)).abs() <= pd.Timedelta(days=ACTION_SEARCH_DAYS)
    g = g[near & (g["action_type"] != "dividend")
          & ((g["parse_status"] == "needs_review") | (g["action_type"] == "other"))]
    return "; ".join(sorted(f"{r.action_type}: {str(r.purpose_raw).strip()}" for r in g.itertuples())) if len(g) else ""


def classify(issues: pd.DataFrame, members_on: Callable[[date], set[str]], universe_symbols: set[str],
             annotations: pd.DataFrame | None = None, actions: pd.DataFrame | None = None,
             start: date | None = None, end: date | None = None) -> tuple[pd.DataFrame, list[str]]:
    """Return (issues with ``scope``, ``nature`` and ``basis`` columns, annotation problems).

    Annotation problems are stale annotations and annotations that conflict with a recorded
    corporate action; either makes the universe result NOT CLEAN.

    ``issues`` has columns check, severity, trade_date, symbol, detail. ``members_on(d)``
    gives the member symbols on ``d``; ``universe_symbols`` every symbol a member had in the
    period. No issue is removed and no severity is changed."""
    ann = annotations if annotations is not None else pd.DataFrame(columns=ANNOTATION_COLUMNS)
    ann_key = {(r.symbol, r.trade_date, r.check): r for r in ann.itertuples(index=False)}
    used = set()
    conflicts: list[str] = []
    out = issues.copy()
    scope, nature, basis = [], [], []
    for r in out.itertuples(index=False):
        d = pd.Timestamp(r.trade_date).date() if r.trade_date is not None and not pd.isna(r.trade_date) else None
        sym = r.symbol if isinstance(r.symbol, str) and r.symbol else None
        if sym is None:
            scope.append("market_wide")
        elif d is not None and sym in members_on(d):
            scope.append("member_on_date")
        elif sym in universe_symbols:
            scope.append("universe_security_other_date")
        else:
            scope.append("outside_universe")
        key = (sym, d, r.check)
        rec = _recorded_unusable_action(actions, sym, d) if r.check == "probable_unrecorded_action" and sym and d else ""
        if key in ann_key and rec:
            # A recorded share-count action outranks an annotation: never call it a market move.
            used.add(key)
            conflicts.append(f"annotation {sym} {d} {r.check} conflicts with a recorded action ({rec}): "
                             "classified as an unresolved corporate action")
            nature.append("unresolved_corporate_action")
            basis.append(f"recorded but not applicable: {rec}")
        elif key in ann_key:
            used.add(key)
            a = ann_key[key]
            nature.append("genuine_market_event")
            basis.append(f"annotated: {a.reason} [source: {a.source}]")
        elif r.check in CORPORATE_ACTION_CHECKS:
            nature.append("unresolved_corporate_action")
            basis.append("corporate-action review check")
        elif rec:
            nature.append("unresolved_corporate_action")
            basis.append(f"recorded but not applicable: {rec}")
        elif r.check == "probable_unrecorded_action" and is_minimum_tick_move(r.detail):
            nature.append("minimum_tick_move")
            basis.append(f"one-tick move ({TICK:g}) at the second price step")
        elif r.severity == "info":
            nature.append("informational")
            basis.append("")
        else:
            nature.append("data_quality")
            basis.append("unexplained")
    out["scope"], out["nature"], out["basis"] = scope, nature, basis
    stale = []
    for key, a in ann_key.items():
        in_range = (start is None or a.trade_date >= start) and (end is None or a.trade_date <= end)
        if in_range and key not in used:
            stale.append(f"annotation {a.symbol} {a.trade_date} {a.check} matches no issue in this run: "
                         "remove it or re-check the finding")
    return out, stale + conflicts


def scoped_summary(classified: pd.DataFrame, stale: list[str]) -> dict:
    """Counts by severity, scope and nature, the raw verdict (unchanged) and the universe verdict."""
    f = classified
    err = f[f["severity"] == "error"]
    blocking = err[err["scope"].isin(UNIVERSE_SCOPES) & (err["nature"] != "genuine_market_event")]
    by = f.groupby(["severity", "check", "scope", "nature"]).size()
    return {
        "raw_result": "PASSED" if err.empty else "FAILED",
        "errors": len(err),
        "errors_by_scope": {k: int(v) for k, v in err["scope"].value_counts().items()},
        "errors_by_nature": {k: int(v) for k, v in err["nature"].value_counts().items()},
        "universe_errors": int(err["scope"].isin(UNIVERSE_SCOPES).sum()),
        "universe_blocking_errors": len(blocking),
        "universe_result": "CLEAN" if blocking.empty and not stale else "NOT CLEAN",
        "annotation_problems": stale,
        "by_severity_check_scope_nature": {"/".join(k): int(v) for k, v in by.items()},
    }


def render_markdown(classified: pd.DataFrame, summary: dict, context: dict) -> str:
    """Report of the classification. Issue details are reproduced as the checks wrote them."""
    lines = ["# Data-quality issues by scope and nature", ""]
    lines += [f"- **{k}:** {v}" for k, v in context.items()]
    lines += ["", f"**Raw result (unchanged): {summary['raw_result']}** ({summary['errors']} errors)",
              (f"**Universe result: {summary['universe_result']}** ({summary['universe_errors']} errors on index "
               f"securities, {summary['universe_blocking_errors']} blocking)"), ""]
    for s in summary["annotation_problems"]:
        lines.append(f"- ANNOTATION PROBLEM: {s}")
    lines += ["", "| Severity | Check | Scope | Nature | Count |", "|---|---|---|---|---|"]
    for k, v in summary["by_severity_check_scope_nature"].items():
        lines.append("| " + " | ".join(k.split("/")) + f" | {v} |")
    err = classified[classified["severity"] == "error"].sort_values(["scope", "nature", "trade_date", "symbol"])
    lines += ["", "## Every error", "", "| Date | Symbol | Scope | Nature | Basis | Detail |", "|---|---|---|---|---|---|"]
    for r in err.itertuples(index=False):
        lines.append(f"| {r.trade_date} | {r.symbol or ''} | {r.scope} | {r.nature} | {r.basis} | {r.detail} |")
    return "\n".join(lines) + "\n"
