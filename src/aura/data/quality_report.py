"""Render validation issues as a Markdown report plus a machine-readable JSON summary."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import pandas as pd

from aura.calendar import now_ist
from aura.data.validation import Issue, issues_frame

SEVERITY_ORDER = ["error", "warning", "info"]


def summarise(issues: list[Issue]) -> dict:
    f = issues_frame(issues)
    by = f.groupby(["severity", "check"]).size() if not f.empty else pd.Series(dtype=int)
    return {
        "total": int(len(f)),
        "by_severity": {s: int((f["severity"] == s).sum()) for s in SEVERITY_ORDER},
        "by_check": {f"{s}/{c}": int(n) for (s, c), n in by.items()},
        "passed": bool((f["severity"] == "error").sum() == 0) if not f.empty else True,
    }


def render_markdown(issues: list[Issue], context: dict, max_rows_per_check: int = 25) -> str:
    s = summarise(issues)
    lines = [
        "# AURA data quality report",
        "",
        f"Generated: {now_ist():%Y-%m-%d %H:%M} IST",
        "",
    ]
    for k, v in context.items():
        lines.append(f"- **{k}:** {v}")
    lines += [
        "",
        f"**Result: {'PASSED' if s['passed'] else 'FAILED'}** "
        f"({s['by_severity']['error']} errors, {s['by_severity']['warning']} warnings, "
        f"{s['by_severity']['info']} info)",
        "",
    ]
    f = issues_frame(issues)
    if f.empty:
        lines.append("No issues found.")
        return "\n".join(lines) + "\n"
    lines += ["| Severity | Check | Count |", "|---|---|---|"]
    for (sev, check), n in f.groupby(["severity", "check"]).size().items():
        lines.append(f"| {sev} | {check} | {n} |")
    for sev in SEVERITY_ORDER:
        for check, g in f[f["severity"] == sev].groupby("check"):
            lines += ["", f"## {sev}: {check} ({len(g)})", "", "| Date | Symbol | Detail |", "|---|---|---|"]
            for r in g.sort_values(["trade_date", "symbol"], na_position="first").head(max_rows_per_check).itertuples():
                lines.append(f"| {r.trade_date} | {r.symbol or ''} | {r.detail} |")
            if len(g) > max_rows_per_check:
                lines.append(f"| | | ... {len(g) - max_rows_per_check} more |")
    return "\n".join(lines) + "\n"


def write_report(issues: list[Issue], out_dir: Path, context: dict) -> tuple[Path, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    md = out_dir / f"data_quality_{stamp}.md"
    js = out_dir / f"data_quality_{stamp}.json"
    md.write_text(render_markdown(issues, context), encoding="utf-8")
    js.write_text(
        json.dumps({"context": {k: str(v) for k, v in context.items()}, "summary": summarise(issues)}, indent=2),
        encoding="utf-8",
    )
    return md, js
