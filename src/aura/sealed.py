"""Sealed historical datasets: data that exists but may not be used for research yet.

The 2019-2022 NIFTY 50 extension (``phase1_2019_2022``) is a sealed holdout. It is kept
apart from the accepted research data in three ways:

1. **Separate storage.** It lives in its own PostgreSQL database, whose ``sealed_dataset``
   table marks it, and under ``data/sealed/<dataset_id>/`` (raw files, reference CSVs,
   exports, manifest), outside Git. The ordinary database never holds sealed-period rows:
   ``guard_write`` refuses to store prices, index levels or calendar sessions dated in a
   sealed period anywhere except a database marked for that dataset, and a marked
   database refuses rows dated outside its period.
2. **No price access by default.** ``guard_price_access`` runs where prices leave the
   database (``pipeline._prices_for_security``, behind both ``get_prices`` and the
   backtest gateway) and in ``load_backtest_data``. It refuses (``SealedDataError``) when
   the connection is a sealed database, when the requested or returned dates touch a
   sealed period, or when the reference directory in use is a sealed one.
3. **Authorisation is code, not a switch.** Access needs an entry in
   ``APPROVED_EVALUATION_PROTOCOLS`` naming the dataset, the approved protocol and the
   frozen configuration hash. That registry is empty: no evaluation protocol has been
   approved, so the sealed data cannot be read through the gateway at all. There is no
   parameter, environment variable or flag that opens it.

Integrity checks that do not hand out prices (``aura quality``, ``aura check universe``,
the event audit) still run against the sealed database: they report data defects, not
trading results.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import UTC, date
from pathlib import Path

import psycopg


class SealedDataError(PermissionError):
    """Access to a sealed dataset without an approved evaluation protocol."""


@dataclass(frozen=True)
class SealedDataset:
    dataset_id: str
    start: date
    end: date
    description: str


SEALED_DATASETS: dict[str, SealedDataset] = {
    "phase1_2019_2022": SealedDataset(
        "phase1_2019_2022", date(2019, 1, 1), date(2022, 12, 31),
        "NIFTY 50 historical extension 2019-2022: sealed backward holdout, not evaluated"),
}

# dataset_id -> approved protocol record. Empty: no protocol approved. Adding an entry is a
# reviewed code change made only under a separate written authorisation.
APPROVED_EVALUATION_PROTOCOLS: dict[str, dict] = {}

MARKER_TABLE = "sealed_dataset"
REFERENCE_MARKER = "SEALED_REFERENCE"


def sealed_overlap(start: date | None, end: date | None) -> list[SealedDataset]:
    """Sealed datasets whose period intersects ``start..end`` (None = unbounded)."""
    lo, hi = start or date.min, end or date.max
    return [s for s in SEALED_DATASETS.values() if lo <= s.end and hi >= s.start]


def database_dataset(conn: psycopg.Connection) -> str | None:
    """The sealed dataset id this database is marked for, or None for an ordinary database."""
    row = conn.execute("SELECT to_regclass(%s)", (f"public.{MARKER_TABLE}",)).fetchone()
    if row is None or row[0] is None:
        return None
    ids = [r[0] for r in conn.execute(f"SELECT dataset_id FROM {MARKER_TABLE}").fetchall()]
    if len(ids) != 1 or ids[0] not in SEALED_DATASETS:
        raise SealedDataError(f"database has an invalid sealed marker: {ids}")
    return ids[0]


def mark_database(conn: psycopg.Connection, dataset_id: str) -> None:
    """Mark an EMPTY database as holding ``dataset_id``. Refuses a database that already has
    prices (the ordinary research database must never be marked) or another marker."""
    ds = SEALED_DATASETS[dataset_id]
    current = database_dataset(conn)
    if current == dataset_id:
        return
    if current is not None:
        raise SealedDataError(f"database already marked for {current}")
    # Ingestion records every bhavcopy in source_files and every session in trading_calendar;
    # either being non-empty means the database already holds data (checked without reading
    # the price table, which only the gated price path may query).
    for table in ("source_files", "trading_calendar"):
        exists = conn.execute("SELECT to_regclass(%s)", (f"public.{table}",)).fetchone()[0]
        if exists and conn.execute(f"SELECT EXISTS (SELECT 1 FROM {table})").fetchone()[0]:
            raise SealedDataError(f"refusing to mark a database that already holds data ({table} is not empty)")
    conn.execute(f"CREATE TABLE {MARKER_TABLE} (dataset_id text PRIMARY KEY, period_start date NOT NULL, "
                 "period_end date NOT NULL, marked_at timestamptz NOT NULL DEFAULT now())")
    conn.execute(f"INSERT INTO {MARKER_TABLE} (dataset_id, period_start, period_end) VALUES (%s, %s, %s)",
                 (ds.dataset_id, ds.start, ds.end))
    conn.commit()


def reference_is_sealed() -> str | None:
    """Dataset id when AURA_REFERENCE_DIR points at a sealed reference directory."""
    d = os.environ.get("AURA_REFERENCE_DIR")
    if not d:
        return None
    marker = Path(d) / REFERENCE_MARKER
    if not marker.is_file():
        return None
    return marker.read_text(encoding="utf-8").strip() or "unknown"


def authorised(dataset_id: str) -> bool:
    return dataset_id in APPROVED_EVALUATION_PROTOCOLS


def _refuse(dataset_id: str, why: str) -> None:
    if not authorised(dataset_id):
        raise SealedDataError(
            f"sealed dataset {dataset_id}: {why}. It is a sealed holdout; reading its prices needs a "
            "separately approved evaluation protocol, and none is approved (aura.sealed).")


def guard_price_access(conn: psycopg.Connection, start: date | None, end: date | None) -> None:
    """Refuse price access that would touch sealed data (see module docstring)."""
    ds = database_dataset(conn)
    if ds is not None:
        _refuse(ds, "this database is the sealed store")
    ref = reference_is_sealed()
    if ref is not None:
        _refuse(ref, "AURA_REFERENCE_DIR points at the sealed reference directory")
    # Dates: a fully bounded request is checked as asked; an open-ended one is checked on the
    # dates actually returned (callers pass them again after selecting rows).
    if start is not None and end is not None:
        for s in sealed_overlap(start, end):
            _refuse(s.dataset_id, f"requested dates {start}..{end} overlap the sealed period {s.start}..{s.end}")


def guard_write(conn: psycopg.Connection, dates, what: str) -> None:
    """Refuse storing rows dated in a sealed period outside its marked database, and rows
    dated outside the period inside a marked database."""
    ds = database_dataset(conn)
    ds_obj = SEALED_DATASETS.get(ds) if ds else None
    bad = []
    for d in {x for x in dates if x is not None}:
        if ds_obj is not None:
            if not ds_obj.start <= d <= ds_obj.end:
                bad.append(f"{d} is outside the sealed period of {ds}")
        elif sealed_overlap(d, d):
            bad.append(f"{d} is in sealed period {sealed_overlap(d, d)[0].dataset_id}")
    if bad:
        raise SealedDataError(f"refusing to store {what}: {'; '.join(sorted(bad)[:5])}"
                              + (f" (+{len(bad) - 5} more)" if len(bad) > 5 else "")
                              + ". Sealed-period data goes only to its own marked database.")


def guard_ingest_range(conn: psycopg.Connection, start: date, end: date, what: str) -> None:
    """Refuse an ingestion range that would mix sealed and ordinary data (checked before any
    download, so nothing is fetched or recorded for a refused range)."""
    ds = database_dataset(conn)
    if ds is not None:
        s = SEALED_DATASETS[ds]
        if start < s.start or end > s.end:
            raise SealedDataError(f"refusing to ingest {what} for {start}..{end} into the sealed database "
                                  f"{ds}: its period is {s.start}..{s.end}")
    elif sealed_overlap(start, end):
        s = sealed_overlap(start, end)[0]
        raise SealedDataError(f"refusing to ingest {what} for {start}..{end} into an ordinary database: "
                              f"{s.start}..{s.end} is sealed ({s.dataset_id}); use its marked database")


MANIFEST_NAME = "manifest.json"
MANIFEST_SCHEMA_VERSION = 1


def sha256_path(path: Path) -> str:
    import hashlib

    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write_manifest(root: Path, dataset_id: str, *, git_commit: str, schema_version: int,
                   ingestion_version: str, audit_status: str, source_inventory: list[dict],
                   extra: dict | None = None) -> tuple[Path, str]:
    """Write ``root/manifest.json`` (every file under ``root`` with its SHA-256 and size) and
    ``root/manifest.json.sha256``. Returns (path, manifest sha256)."""
    import json
    from datetime import datetime

    ds = SEALED_DATASETS[dataset_id]
    skip = {MANIFEST_NAME, MANIFEST_NAME + ".sha256"}
    files = []
    for p in sorted(x for x in root.rglob("*") if x.is_file()):
        rel = p.relative_to(root).as_posix()
        if rel in skip:
            continue
        files.append({"path": rel, "bytes": p.stat().st_size, "sha256": sha256_path(p)})
    manifest = {
        "dataset_id": ds.dataset_id,
        "description": ds.description,
        "coverage": {"start": ds.start.isoformat(), "end": ds.end.isoformat()},
        "sealed": True,
        "evaluation_status": "NOT EVALUATED: no evaluation protocol approved",
        "manifest_schema_version": MANIFEST_SCHEMA_VERSION,
        "database_schema_version": schema_version,
        "ingestion_version": ingestion_version,
        "git_commit": git_commit,
        "audit_status": audit_status,
        "sealed_at_utc": datetime.now(UTC).isoformat(timespec="seconds"),
        "source_inventory": source_inventory,
        "files": files,
        **(extra or {}),
    }
    path = root / MANIFEST_NAME
    path.write_text(json.dumps(manifest, indent=2, sort_keys=False) + "\n", encoding="utf-8")
    digest = sha256_path(path)
    (root / (MANIFEST_NAME + ".sha256")).write_text(f"{digest}  {MANIFEST_NAME}\n", encoding="utf-8")
    return path, digest


def verify_manifest(root: Path) -> list[str]:
    """Problems found re-checking ``root`` against its manifest (empty list = intact)."""
    import json

    path = root / MANIFEST_NAME
    side = root / (MANIFEST_NAME + ".sha256")
    if not path.is_file() or not side.is_file():
        return ["manifest or its checksum file is missing"]
    problems = []
    if side.read_text(encoding="utf-8").split()[0] != sha256_path(path):
        problems.append("manifest.json does not match manifest.json.sha256")
    listed = {}
    for f in json.loads(path.read_text(encoding="utf-8"))["files"]:
        listed[f["path"]] = f
        p = root / f["path"]
        if not p.is_file():
            problems.append(f"missing: {f['path']}")
        elif sha256_path(p) != f["sha256"]:
            problems.append(f"checksum mismatch: {f['path']}")
    skip = {MANIFEST_NAME, MANIFEST_NAME + ".sha256"}
    for p in root.rglob("*"):
        rel = p.relative_to(root).as_posix()
        if p.is_file() and rel not in skip and rel not in listed:
            problems.append(f"not in manifest: {rel}")
    return problems
