"""Database connection, base schema and migrations.

``schema.sql`` is version 1 and is never edited in incompatible ways. Every later change
is a numbered file in ``migrations/`` (``0002_name.sql``, ...). ``init_schema`` applies
each one not yet recorded in ``schema_version``, in order, each in its own transaction.
Running it again is a no-op.
"""

from __future__ import annotations

import re
from importlib import resources

import psycopg

_MIGRATION_RE = re.compile(r"^(\d{4})_[a-z0-9_]+\.sql$")


def connect(database_url: str) -> psycopg.Connection:
    return psycopg.connect(database_url)


def migrations() -> list[tuple[int, str, str]]:
    """(version, filename, sql) for every migration file, sorted by version."""
    out = []
    for f in resources.files("aura.db").joinpath("migrations").iterdir():
        m = _MIGRATION_RE.match(f.name)
        if m:
            out.append((int(m.group(1)), f.name, f.read_text(encoding="utf-8")))
    out.sort()
    versions = [v for v, _, _ in out]
    if len(set(versions)) != len(versions):
        raise RuntimeError(f"duplicate migration versions: {versions}")
    return out


def current_version(conn: psycopg.Connection) -> int:
    row = conn.execute("SELECT coalesce(max(version), 0) FROM schema_version").fetchone()
    return int(row[0])


def init_schema(conn: psycopg.Connection) -> list[str]:
    """Create the base schema if needed and apply pending migrations. Returns applied names."""
    base = resources.files("aura.db").joinpath("schema.sql").read_text(encoding="utf-8")
    with conn.cursor() as cur:
        cur.execute(base)
    conn.commit()
    applied = []
    have = current_version(conn)
    for version, name, sql in migrations():
        if version <= have:
            continue
        with conn.transaction():
            conn.execute(sql)
            conn.execute("INSERT INTO schema_version (version) VALUES (%s)", (version,))
        applied.append(name)
    return applied
