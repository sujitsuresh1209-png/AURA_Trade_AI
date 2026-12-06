"""The backtest gate cannot be bypassed from package code.

Every place in ``src/aura`` that reads price rows or computes adjusted prices is listed
here by (module, function). A new caller, such as a future backtester that reads
``repo.load_prices`` directly, calls ``adjust_prices`` itself, or passes a diagnostic
override, fails this test until it goes through ``aura.backtest_data.load_backtest_data``
(or the allowlist is changed in review, with a reason).
"""
import ast
import inspect
from pathlib import Path

import aura
from aura import backtest_data, pipeline

SRC = Path(aura.__file__).resolve().parent

# Functions that read raw price rows or build adjusted series.
GUARDED = {
    "load_prices", "last_rows_before", "first_sessions", "price_listing_spans", "compute_continuity",
    "adjust_prices", "share_count_adjustments", "share_count_decisions", "_prices_for_security",
    "_security_inputs", "load_index_levels",
}

# (file, enclosing function, callee): every allowed call, and why.
ALLOWED = {
    # The restricted price path and the gateway.
    ("pipeline.py", "get_prices", "_prices_for_security"),
    ("backtest_data.py", "load_backtest_data", "_prices_for_security"),
    ("backtest_data.py", "load_backtest_data", "load_index_levels"),
    ("pipeline.py", "_prices_for_security", "_security_inputs"),
    ("pipeline.py", "_prices_for_security", "adjust_prices"),
    ("pipeline.py", "_security_inputs", "load_prices"),
    # Classification and gate checks (read prices, return no adjusted series).
    ("pipeline.py", "classify_events", "share_count_decisions"),
    ("pipeline.py", "member_events", "_security_inputs"),
    ("pipeline.py", "member_price_gaps", "_security_inputs"),
    ("pipeline.py", "audit_corporate_actions", "_security_inputs"),
    # Data-quality, reconciliation and calendar checks on raw prices.
    ("pipeline.py", "run_quality", "load_prices"),
    ("pipeline.py", "reconcile_share_capital", "load_prices"),
    ("pipeline.py", "_share_capital_report", "load_prices"),
    ("pipeline.py", "run_quality", "first_sessions"),
    ("pipeline.py", "run_quality", "last_rows_before"),
    ("pipeline.py", "verify_calendar", "compute_continuity"),  # holiday vs missing-day check
    ("pipeline.py", "rebuild_securities", "price_listing_spans"),  # security master spans
    ("pipeline.py", "ingest_index_levels", "load_index_levels"),  # points-change continuity check
    # The adjustment engine itself.
    ("data/adjust.py", "adjust_prices", "share_count_adjustments"),
    ("data/adjust.py", "share_count_adjustments", "share_count_decisions"),
}

# Raw SQL against the price table, by (file, function).
ALLOWED_SQL = {
    ("db/repository.py", "upsert_prices"), ("db/repository.py", "load_prices"),
    ("db/repository.py", "last_rows_before"), ("db/repository.py", "compute_continuity"),
    ("db/repository.py", "price_listing_spans"), ("db/repository.py", "first_sessions"),
    ("db/repository.py", "upsert_index_levels"), ("db/repository.py", "load_index_levels"),
    ("pipeline.py", "session_lookup.session_of"),  # session dates for share-capital matching
    ("pipeline.py", "audit_corporate_actions"),  # first price date, for the audit table
    ("pipeline.py", "universe"),  # tradable flag: does a price exist that day
    ("pipeline.py", "_Evidence.listing_open"),  # spun-off company's listing open
}


class _Visitor(ast.NodeVisitor):
    def __init__(self, rel: str, calls: set, sql: set, overrides: list):
        self.rel, self.calls, self.sql, self.overrides = rel, calls, sql, overrides
        self.stack: list[str] = []

    def _scoped(self, n):
        self.stack.append(n.name)
        self.generic_visit(n)
        self.stack.pop()

    visit_FunctionDef = visit_AsyncFunctionDef = visit_ClassDef = _scoped

    def visit_Call(self, n):
        name = n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, "id", None)
        where = ".".join(self.stack)
        if name in GUARDED:
            self.calls.add((self.rel, where, name))
        for k in n.keywords:
            if k.arg in ("allow_unverified", "allow_discontinuities"):
                self.overrides.append((self.rel, where, k.arg, ast.unparse(k.value)))
        self.generic_visit(n)

    def visit_Constant(self, n):
        if isinstance(n.value, str) and ("eod_prices_raw" in n.value or "index_levels" in n.value):
            self.sql.add((self.rel, ".".join(self.stack)))


def _scan(root: Path = SRC):
    calls, sql, overrides = set(), set(), []
    for f in sorted(root.rglob("*.py")):
        _Visitor(f.relative_to(root).as_posix(), calls, sql, overrides).visit(ast.parse(f.read_text()))
    return calls, sql, overrides


def test_only_listed_functions_read_prices_or_build_adjusted_series():
    calls, _, _ = _scan()
    assert calls - ALLOWED == set(), "unreviewed price access; route it through load_backtest_data"


def test_only_listed_functions_query_the_price_table():
    _, sql, _ = _scan()
    assert sql - ALLOWED_SQL == set()


def test_no_package_code_passes_a_diagnostic_override():
    _, _, overrides = _scan()
    # The only keyword uses are the gateway pinning both overrides to False.
    assert sorted(overrides) == [
        ("backtest_data.py", "load_backtest_data", "allow_discontinuities", "False"),
        ("backtest_data.py", "load_backtest_data", "allow_unverified", "False"),
    ]


def test_gateway_has_no_override_and_refuses_raw_prices():
    params = inspect.signature(backtest_data.load_backtest_data).parameters
    assert not [p for p in params if p.startswith("allow_")]
    assert backtest_data.BACKTEST_ADJUST_MODES == ("split", "total")
    # get_prices keeps its diagnostic overrides, off by default.
    gp = inspect.signature(pipeline.get_prices).parameters
    assert gp["allow_unverified"].default is False and gp["allow_discontinuities"].default is False
    assert inspect.signature(pipeline.check_universe).parameters["adjust"].default == "total"


def test_cli_exposes_no_override():
    from aura.cli import build_parser

    text = build_parser().format_help() + "".join(
        a.format_help() for a in build_parser()._subparsers._group_actions[0].choices.values())
    assert "allow" not in text and "unverified" not in text.replace("unverified adjustment", "")


def test_the_scan_catches_a_bypassing_backtester(tmp_path):
    # What a careless Phase 2 module might do; each line must be reported.
    (tmp_path / "backtest").mkdir()
    (tmp_path / "backtest" / "engine.py").write_text(
        "from aura.db import repository as repo\n"
        "from aura.data.adjust import adjust_prices\n"
        "from aura.pipeline import get_prices\n"
        "def run(conn):\n"
        "    raw = repo.load_prices(conn)\n"
        "    adj = adjust_prices(raw, None)\n"
        "    p = get_prices(conn, 'ITC', allow_unverified=True)\n"
        "    q = conn.execute('SELECT * FROM eod_prices_raw')\n")
    calls, sql, overrides = _scan(tmp_path)
    assert calls == {("backtest/engine.py", "run", "load_prices"), ("backtest/engine.py", "run", "adjust_prices")}
    assert sql == {("backtest/engine.py", "run")}
    assert overrides == [("backtest/engine.py", "run", "allow_unverified", "True")]


RESEARCH_PACKAGES = ("backtesting", "strategies", "models", "experiments", "costs")
FORBIDDEN_IMPORTS = ("aura.db", "aura.pipeline", "aura.data", "psycopg")


def test_research_packages_import_no_database_or_pipeline_module():
    # The backtester, strategies, models and experiments get market data only from
    # load_backtest_data (experiments call it; the others receive its result).
    bad = []
    for pkg in RESEARCH_PACKAGES:
        for f in sorted((SRC / pkg).rglob("*.py")) if (SRC / pkg).is_dir() else []:
            for n in ast.walk(ast.parse(f.read_text())):
                names = [a.name for a in n.names] if isinstance(n, ast.Import) else \
                    [n.module or ""] if isinstance(n, ast.ImportFrom) else []
                bad += [(f.relative_to(SRC).as_posix(), m) for m in names if m.startswith(FORBIDDEN_IMPORTS)]
    assert bad == []


def test_torch_is_imported_only_by_the_deep_learning_package():
    # The neural networks are an optional extra; everything else (engine, costs, strategies,
    # data access) must work without torch, and torch code stays in one reviewed place.
    users = set()
    for f in sorted(SRC.rglob("*.py")):
        for n in ast.walk(ast.parse(f.read_text())):
            names = [a.name for a in n.names] if isinstance(n, ast.Import) else \
                [n.module or ""] if isinstance(n, ast.ImportFrom) else []
            if any(m == "torch" or m.startswith("torch.") for m in names):
                users.add(f.relative_to(SRC).as_posix())
    assert users and all(u.startswith("models/deep/") for u in users), users
