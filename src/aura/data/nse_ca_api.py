"""NSE corporate actions from the JSON endpoint behind nseindia.com's Corporate Actions page.

The page's "Download (.csv)" button (the CF-CA-equities export that ``nse_export`` reads)
is produced from this same endpoint: for March 2024 both give the same 69 rows. For
periods where no hand-downloaded export exists, ``fetch_range`` saves each month's raw
JSON (never overwritten; URL, time and SHA-256 logged) and ``to_export_csv`` writes it in
the export's exact column layout, so it goes through the unchanged, strict
``ingest_corporate_actions`` validation and reconciliation. Nothing is inferred: the API's
fields are copied, "-" stays "-", and ACTUAL PAYMENT DATE (not in the API) is "-".
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
from datetime import UTC, date, datetime
from pathlib import Path

from aura.data.http import PoliteClient

API_URL = ("https://www.nseindia.com/api/corporates-corporateActions?index=equities"
           "&from_date={start:%d-%m-%Y}&to_date={end:%d-%m-%Y}")
HEADER = ["SYMBOL", "COMPANY NAME", "SERIES", "PURPOSE", "FACE VALUE", "EX-DATE", "RECORD DATE",
          "BC START DATE", "BC END DATE", "ND START DATE", "ND END DATE", "ACTUAL PAYMENT DATE"]
FIELDS = ["symbol", "comp", "series", "subject", "faceVal", "exDate", "recDate",
          "bcStartDate", "bcEndDate", "ndStartDate", "ndEndDate"]


def month_ranges(start: date, end: date) -> list[tuple[date, date]]:
    out, d = [], date(start.year, start.month, 1)
    while d <= end:
        nxt = date(d.year + (d.month == 12), d.month % 12 + 1, 1)
        out.append((max(d, start), min(date.fromordinal(nxt.toordinal() - 1), end)))
        d = nxt
    return out


def fetch_range(client: PoliteClient, start: date, end: date, raw_dir: Path) -> list[Path]:
    """One JSON file per calendar month under ``raw_dir/nse/ca_api``; cached files are kept."""
    folder = raw_dir / "nse" / "ca_api"
    folder.mkdir(parents=True, exist_ok=True)
    log = folder / "download_log.csv"
    new_log = not log.is_file()
    paths = []
    with log.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new_log:
            w.writerow(["file", "url", "downloaded_utc", "rows", "sha256"])
        for a, b in month_ranges(start, end):
            path = folder / f"{a:%Y-%m-%d}_{b:%Y-%m-%d}.json"
            if not path.is_file():
                url = API_URL.format(start=a, end=b)
                body = client.get_bytes(url)
                rows = json.loads(body)
                if not isinstance(rows, list):
                    raise ValueError(f"unexpected response for {url}: {str(rows)[:200]}")
                path.write_bytes(body)
                w.writerow([path.name, url, datetime.now(UTC).isoformat(timespec="seconds"),
                            len(rows), hashlib.sha256(body).hexdigest()])
            paths.append(path)
    return paths


def to_export_csv(paths: list[Path]) -> str:
    """The rows of the given JSON files in the CF-CA export layout (all series kept; the
    export ingest separates equity series itself)."""
    buf = io.StringIO()
    w = csv.writer(buf, quoting=csv.QUOTE_ALL, lineterminator="\n")
    w.writerow(HEADER)
    for p in paths:
        for r in json.loads(p.read_bytes()):
            vals = [("-" if r.get(k) in (None, "") else str(r.get(k)).strip()) for k in FIELDS]
            w.writerow(vals + ["-"])
    return buf.getvalue()
