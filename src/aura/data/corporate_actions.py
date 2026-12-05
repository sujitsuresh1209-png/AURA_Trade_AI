"""Corporate actions: parse NSE's corporate-actions export into structured events.

Source: the CSV export on NSE's "Corporate Actions" page (Equity, any date range). Its
PURPOSE column is free text, for example::

    Face Value Split (Sub-Division) - From Rs 10/- Per Share To Re 1/- Per Share
    Bonus 1:1
    Interim Dividend - Rs 5.50 Per Share
    Rights 1:5 @ Premium Rs 900/-
    Demerger

One PURPOSE can hold several events (e.g. bonus and dividend), so parsing returns a list.
Anything we cannot parse with confidence is kept with ``parse_status='needs_review'``,
never silently dropped.

Ratio convention: ``price_ratio`` = price before / price after for a pure share-count
change. A 10->1 split has price_ratio 10; a 1:1 bonus has 2; a 1->10 consolidation 0.1.
"""

from __future__ import annotations

import io
import re
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path

import pandas as pd

NUM = r"(\d+(?:\.\d+)?)"
_RS = r"(?:rs\.?|re\.?|inr|₹)\s*"

# The currency before the new face value is sometimes omitted ("FV SPLT FRM RS 10 TO 1").
_SPLIT_RE = re.compile(
    rf"(?:split|sub-?division).*?from\s*{_RS}{NUM}.*?to\s*(?:{_RS})?{NUM}", re.IGNORECASE
)
# Bonus preference shares (e.g. "SCH AGMT-BONUS NCRPS 4:1") do not change the equity share count.
_PREFERENCE_BONUS_RE = re.compile(r"bonus\s*(?:ncrps|nccrps|ocrps|pref)", re.IGNORECASE)
_CONSOLIDATION_RE = re.compile(
    rf"consolidation.*?from\s*{_RS}{NUM}.*?to\s*{_RS}{NUM}", re.IGNORECASE
)
_BONUS_RE = re.compile(rf"bonus\s*(?:issue)?\s*{NUM}\s*:\s*{NUM}", re.IGNORECASE)
_RIGHTS_RE = re.compile(
    # The currency is optional: "Rights 1:9 @ Premium 91" (real RELTD 2026-06-08 export row).
    rf"rights\s*(?:issue)?\s*{NUM}\s*:\s*{NUM}(?:.*?premium\s*(?:of\s*)?(?:{_RS})?{NUM})?",
    re.IGNORECASE,
)
_DIVIDEND_RE = re.compile(rf"dividend\s*-?\s*{_RS}{NUM}", re.IGNORECASE)
_DIVIDEND_PCT_RE = re.compile(rf"dividend\s*-?\s*{NUM}\s*%", re.IGNORECASE)
_DEMERGER_RE = re.compile(r"demerger|de-merger|spin.?off", re.IGNORECASE)
_OTHER_PRICE_EVENTS_RE = re.compile(
    r"capital reduction|scheme of arrangement|amalgamation|reduction of capital", re.IGNORECASE
)
_AMOUNT_RE = re.compile(r"\b(?:rs|re)\.?\s*-?\s*\d", re.IGNORECASE)
_IGNORABLE_RE = re.compile(
    # "Extra Ordinary", "Extra-Ordinary", "Extra- Ordinary", "Extra Oridinary" (all real export
    # rows), and "Extra Annual General Meeting".
    r"annual general meeting|agm|egm|extra[\s-]*or\w*\s+general\s+meeting|interest payment|redemption|"
    r"distribution|buy\s*back|"
    r"income distribution",
    re.IGNORECASE,
)

ACTION_TYPES = ("split", "consolidation", "bonus", "rights", "dividend", "demerger", "other")


@dataclass(frozen=True)
class CorporateAction:
    symbol: str
    series: str
    ex_date: date
    action_type: str
    purpose_raw: str
    record_date: date | None = None
    price_ratio: float | None = None  # before/after, for share-count changes
    ratio_num: float | None = None  # e.g. bonus/rights "a:b" -> a
    ratio_den: float | None = None  # -> b
    cash_amount: float | None = None  # dividend per share, or rights issue price
    face_value: float | None = None
    parse_status: str = "parsed"  # "parsed" | "needs_review"
    # Earliest date the action was publicly listed by the exchange (point-in-time), if known.
    known_by: date | None = None
    # "nse_bc" (book-closure files), "nse_mcap" (share-capital change in NSE's MCAP file),
    # "nse_corporate_actions_export" (NSE website export) or "nse_announcement" (documented
    # by hand from NSE announcements, reference/corporate_actions_supplement.csv).
    source: str = "nse_corporate_actions_export"

    def to_dict(self) -> dict:
        return asdict(self)


def _dividend_amounts(text: str) -> list[float]:
    """Per-share dividend amounts. Handles "Dividend - Rs 8", several dividends in one
    purpose, and NSE's "Dividend/Special Dividend Rs 5 & 3", "Rs 5 & Rs 3" and
    "Rs 2/Re 0.5" forms (one amount per dividend named)."""
    amounts: list[float] = []
    # A further amount follows "&" or "/" (currency optional), or a bare space before a
    # currency ("Re 0.75 Re 0.75", real SARDAEN 2023-09-08).
    cont = rf"(?:\s*[&/]\s*(?:{_RS})?|\s+{_RS})\d+(?:\.\d+)?(?!\s*:)"
    # "Special Dividend Of Rs 100" (real PFIZER 2025-07-09 export row); a doubled currency
    # "Rs  Re 1" (real TIRUMALCHM 2024-07-16 export row).
    for m in re.finditer(rf"dividend\s*(?:of\s*)?-?\s*(?:{_RS})+{NUM}((?:{cont})*)", text, re.IGNORECASE):
        amounts.append(float(m.group(1)))
        amounts += [float(x) for x in re.findall(r"\d+(?:\.\d+)?", m.group(2))]
    return amounts


# NSE's book-closure (Bc) file abbreviates purposes. Expand them to the long wording the
# parser understands; order matters (longer tokens first).
_NSE_ABBREVIATIONS = [
    (r"\bFV\s*SPLT\b|\bFVSPLT\b", "Face Value Split"),
    (r"\bFRM(?=\b|RS|RE)", "From "),
    # Glued and misspelt forms seen in real Bc files 2022-2026 (e.g. "DIVSPDV - RS 3 & 4",
    # "CNSLDATNRS10 TO RS1000", "RHTS 1:4@PRM RE 9"). Longest forms first.
    (r"\bINTDVSPDV(?=\b|RS|RE)", "Interim Dividend / Special Dividend"),
    (r"\b(?:DIVSPDV|DIVSPDIV|DVSPDV)\b", "Dividend / Special Dividend"),
    (r"\bSPECIALDIV\b", "Special Dividend"),
    (r"\b(?:INDIV|NTDIV)\b", "Interim Dividend"),
    (r"\bCNSLDATN\s*", "Consolidation From "),
    (r"\b(?:RIGTS|RHTS|RGHT)\b", "Rights"),
    (r"\bRIGHT(?=\s*\d)", "Rights "),
    (r"\b(?:INTDIV|INT\s+DIV)\b", "Interim Dividend"),
    (r"\b(?:SPLDIV|SPLDV|SPDIV|SPDV|SPL\s+DIV)\b", "Special Dividend"),
    (r"\bFNLDIV\b", "Final Dividend"),
    (r"\b(?:DIV|DV)\b", "Dividend"),
    (r"\b(?:RGHTS|RGTS)\b", "Rights"),
    # Glued forms: "RGTS 33:98PRM RS 24.30" (SAKUMA 2024), "RIGHTS110:100@PRMRS1.75" (GAL 2022).
    (r"(?<![A-Za-z])PRM(?=\b|RS|RE|\d)", " Premium "),
    (r"\bCAP\s+RED\b", "Capital Reduction"),
]


def expand_nse_abbreviations(purpose: str) -> str:
    text = purpose
    for pattern, repl in _NSE_ABBREVIATIONS:
        text = re.sub(pattern, repl, text, flags=re.IGNORECASE)
    # "Dividend-Rs5" / "Dividend- 5": make sure a separator and currency precede amounts
    text = re.sub(r"(Dividend)\s*-\s*(\d)", r"\1 - Rs \2", text)
    text = re.sub(r"(Rs|Re)(\d)", r"\1 \2", text, flags=re.IGNORECASE)
    # "RS-1.5" (real VLSFINANCE 2024-09-20) -> "RS 1.5"
    text = re.sub(r"\b(Rs|Re)\s*-\s*(\d)", r"\1 \2", text, flags=re.IGNORECASE)
    return text


def parse_purpose(
    purpose: str,
    *,
    symbol: str,
    series: str,
    ex_date: date,
    record_date: date | None = None,
    face_value: float | None = None,
) -> list[CorporateAction]:
    """Turn one PURPOSE string into zero or more structured actions."""
    base = dict(
        symbol=symbol,
        series=series,
        ex_date=ex_date,
        record_date=record_date,
        purpose_raw=purpose,
        face_value=face_value,
    )
    text = " ".join(purpose.split())
    actions: list[CorporateAction] = []

    if m := _SPLIT_RE.search(text):
        old_fv, new_fv = float(m.group(1)), float(m.group(2))
        if new_fv > 0 and old_fv > new_fv:
            actions.append(CorporateAction(action_type="split", price_ratio=old_fv / new_fv, **base))
        else:
            actions.append(CorporateAction(action_type="split", parse_status="needs_review", **base))
    elif re.search(r"split|sub-?division", text, re.IGNORECASE):
        actions.append(CorporateAction(action_type="split", parse_status="needs_review", **base))

    if m := _CONSOLIDATION_RE.search(text):
        old_fv, new_fv = float(m.group(1)), float(m.group(2))
        if old_fv > 0 and new_fv > old_fv:
            actions.append(
                CorporateAction(action_type="consolidation", price_ratio=old_fv / new_fv, **base)
            )
        else:
            actions.append(
                CorporateAction(action_type="consolidation", parse_status="needs_review", **base)
            )
    elif re.search(r"consolidation", text, re.IGNORECASE):
        actions.append(
            CorporateAction(action_type="consolidation", parse_status="needs_review", **base)
        )

    if _PREFERENCE_BONUS_RE.search(text):
        actions.append(CorporateAction(action_type="other", parse_status="needs_review", **base))
    elif m := _BONUS_RE.search(text):
        new, held = float(m.group(1)), float(m.group(2))
        if new > 0 and held > 0:
            actions.append(
                CorporateAction(
                    action_type="bonus",
                    price_ratio=(new + held) / held,
                    ratio_num=new,
                    ratio_den=held,
                    **base,
                )
            )
    elif re.search(r"\bbonus\b", text, re.IGNORECASE):
        actions.append(CorporateAction(action_type="bonus", parse_status="needs_review", **base))

    if m := _RIGHTS_RE.search(text):
        new, held = float(m.group(1)), float(m.group(2))
        premium = float(m.group(3)) if m.group(3) else None
        issue_price = premium + face_value if premium is not None and face_value else None
        # Rights need the cum-rights price to compute an adjustment (TERP); the adjuster does
        # that. Flag when the issue price (face value + premium) is unknown.
        actions.append(
            CorporateAction(
                action_type="rights",
                ratio_num=new,
                ratio_den=held,
                cash_amount=issue_price,
                parse_status="parsed" if issue_price is not None else "needs_review",
                **base,
            )
        )
    elif re.search(r"\brights\b", text, re.IGNORECASE):
        actions.append(CorporateAction(action_type="rights", parse_status="needs_review", **base))

    dividends = _dividend_amounts(text)
    if dividends:
        actions.append(CorporateAction(action_type="dividend", cash_amount=sum(dividends), **base))
    elif _DIVIDEND_PCT_RE.search(text) and face_value:
        pct = sum(float(x) for x in _DIVIDEND_PCT_RE.findall(text))
        actions.append(
            CorporateAction(action_type="dividend", cash_amount=face_value * pct / 100, **base)
        )
    elif re.search(r"dividend", text, re.IGNORECASE):
        actions.append(CorporateAction(action_type="dividend", parse_status="needs_review", **base))

    if _DEMERGER_RE.search(text):
        actions.append(CorporateAction(action_type="demerger", parse_status="needs_review", **base))

    if not actions and _OTHER_PRICE_EVENTS_RE.search(text):
        actions.append(CorporateAction(action_type="other", parse_status="needs_review", **base))

    if not actions and (not _IGNORABLE_RE.search(text) or _AMOUNT_RE.search(text)):
        # Unknown purpose, or a meeting/buy-back line that still carries a per-share amount
        # (real typo "AGM/GDIV - RS 3 PER SH"): keep it visible for review rather than drop it.
        actions.append(CorporateAction(action_type="other", parse_status="needs_review", **base))
    return actions


def _norm(col: str) -> str:
    return re.sub(r"[^A-Z]", "", col.upper())


def _parse_date(value: str) -> date | None:
    value = (value or "").strip()
    if not value or value == "-":
        return None
    for fmt in ("%d-%b-%Y", "%d-%m-%Y", "%Y-%m-%d", "%d/%m/%Y", "%d %b %Y"):
        try:
            return pd.to_datetime(value, format=fmt).date()
        except (ValueError, TypeError):
            continue
    raise ValueError(f"unrecognised date: {value!r}")


def _parse_float(value: str) -> float | None:
    value = (value or "").strip().replace(",", "")
    try:
        return float(value)
    except ValueError:
        return None


def parse_nse_export(source: Path | str | bytes) -> list[CorporateAction]:
    """Parse NSE's corporate-actions CSV export (path, text or bytes)."""
    if isinstance(source, Path):
        text = source.read_bytes().decode("utf-8-sig")
    elif isinstance(source, bytes):
        text = source.decode("utf-8-sig")
    else:
        text = source
    df = pd.read_csv(io.StringIO(text), dtype=str, keep_default_na=False)
    cols = {_norm(c): c for c in df.columns}
    required = {"SYMBOL", "PURPOSE", "EXDATE"}
    missing = required - cols.keys()
    if missing:
        raise ValueError(f"corporate actions file is missing columns {missing}; got {list(df.columns)}")

    out: list[CorporateAction] = []
    for _, row in df.iterrows():
        ex = _parse_date(row[cols["EXDATE"]])
        record = _parse_date(row[cols["RECORDDATE"]]) if "RECORDDATE" in cols else None
        if ex is None and record is None:
            # Never dropped silently: an action with no date at all cannot be placed in time.
            raise ValueError(f"corporate action with no ex-date or record date: {dict(row)}")
        acts = parse_purpose(
            row[cols["PURPOSE"]],
            symbol=row[cols["SYMBOL"]].strip(),
            series=row[cols["SERIES"]].strip() if "SERIES" in cols else "EQ",
            ex_date=ex or record,
            record_date=record,
            face_value=_parse_float(row[cols["FACEVALUE"]]) if "FACEVALUE" in cols else None,
        )
        if ex is None:  # blank ex-date: record date used as a guess, so never applied unreviewed
            acts = [CorporateAction(**{**a.to_dict(), "parse_status": "needs_review"}) for a in acts]
        out.extend(acts)
    return out


def to_frame(actions: list[CorporateAction]) -> pd.DataFrame:
    cols = list(CorporateAction.__dataclass_fields__)
    return pd.DataFrame([a.to_dict() for a in actions], columns=cols)
