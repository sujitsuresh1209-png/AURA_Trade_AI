"""Synthetic NSE data in the real file formats, for tests that must not hit the network.

Scenario (July 2024, crossing the legacy -> UDiFF format switch on 8 July):
* RELIANCE: plain stock.
* ABC: 10 -> 1 face-value split, ex-date 2024-07-04; ISIN changes on the split.
* XYZ: renamed to NEWXYZ from 2024-07-09; ISIN unchanged.
* DEF: 1:1 bonus, ex-date 2024-07-10.
* 2024-07-05 is treated as a holiday (no file).
"""

from __future__ import annotations

import io
import zipfile
from datetime import date

from aura.data.bhavcopy import UDIFF_START, legacy_url, udiff_url

TRADING_DAYS = [date(2024, 7, d) for d in (1, 2, 3, 4, 8, 9, 10, 11, 12)]
HOLIDAY = date(2024, 7, 5)


def _rows_for(d: date) -> list[dict]:
    i = TRADING_DAYS.index(d)
    rows = []
    # RELIANCE: gentle uptrend
    rows.append(dict(symbol="RELIANCE", series="EQ", isin="INE002A01018", close=3000 + 10 * i))
    # ABC: ~1000 before split, ~100 after; ISIN changes
    if d < date(2024, 7, 4):
        rows.append(dict(symbol="ABC", series="EQ", isin="INEABC01010", close=1000 + 5 * i))
    else:
        rows.append(dict(symbol="ABC", series="EQ", isin="INEABC01028", close=101 + 0.5 * i))
    # XYZ -> NEWXYZ rename, same ISIN
    sym = "XYZ" if d < date(2024, 7, 9) else "NEWXYZ"
    rows.append(dict(symbol=sym, series="EQ", isin="INEXYZ01011", close=500 + i))
    # DEF: bonus 1:1 halves the price from 10 July
    rows.append(dict(symbol="DEF", series="EQ", isin="INEDEF01012", close=(800 + 2 * i) / (2 if d >= date(2024, 7, 10) else 1)))
    # Filler stocks, so price-continuity checks have enough stocks to judge a day
    for k in range(20):
        rows.append(dict(symbol=f"FILL{k:02d}", series="EQ", isin=f"INEF{k:02d}000001", close=100 + k + 0.25 * i))
    # A bond series that the default series filter must drop
    rows.append(dict(symbol="GOI2033", series="GS", isin="IN0020230001", close=99.5))

    prev_map = {}
    if i > 0:
        for r in _rows_for(TRADING_DAYS[i - 1]):
            prev_map[(r["isin"])] = r["close"]
    for r in rows:
        prev = prev_map.get(r["isin"], r["close"])
        # Exchange adjusts PREVCLOSE for share-count events (split day, bonus day).
        if r["symbol"] == "ABC" and d == date(2024, 7, 4):
            prev = (1000 + 5 * (i - 1)) / 10
        if r["symbol"] == "DEF" and d == date(2024, 7, 10):
            prev = (800 + 2 * (i - 1)) / 2
        c = float(r["close"])
        r.update(open=c, high=c * 1.01, low=c * 0.99, last=c, prev_close=float(prev), volume=1000 + i,
                 turnover=c * (1000 + i), trades=100 + i)
    return rows


def legacy_csv(d: date) -> str:
    head = "SYMBOL,SERIES,OPEN,HIGH,LOW,CLOSE,LAST,PREVCLOSE,TOTTRDQTY,TOTTRDVAL,TIMESTAMP,TOTALTRADES,ISIN,"
    lines = [head]
    for r in _rows_for(d):
        lines.append(
            f"{r['symbol']},{r['series']},{r['open']},{r['high']},{r['low']},{r['close']},{r['last']},"
            f"{r['prev_close']},{r['volume']},{r['turnover']},{d.strftime('%d-%b-%Y').upper()},{r['trades']},{r['isin']},"
        )
    return "\n".join(lines) + "\n"


def udiff_csv(d: date) -> str:
    cols = ["TradDt", "BizDt", "Sgmt", "Src", "FinInstrmTp", "FinInstrmId", "ISIN", "TckrSymb", "SctySrs",
            "XpryDt", "FininstrmActlXpryDt", "StrkPric", "OptnTp", "FinInstrmNm", "OpnPric", "HghPric",
            "LwPric", "ClsPric", "LastPric", "PrvsClsgPric", "UndrlygPric", "SttlmPric", "OpnIntrst",
            "ChngInOpnIntrst", "TtlTradgVol", "TtlTrfVal", "TtlNbOfTxsExctd", "SsnId", "NewBrdLotQty",
            "Rmks", "Rsvd1", "Rsvd2", "Rsvd3", "Rsvd4"]
    lines = [",".join(cols)]
    for n, r in enumerate(_rows_for(d)):
        vals = {
            "TradDt": d.isoformat(), "BizDt": d.isoformat(), "Sgmt": "CM", "Src": "NSE", "FinInstrmTp": "STK",
            "FinInstrmId": str(1000 + n), "ISIN": r["isin"], "TckrSymb": r["symbol"], "SctySrs": r["series"],
            "FinInstrmNm": f"{r['symbol']} LTD", "OpnPric": r["open"], "HghPric": r["high"], "LwPric": r["low"],
            "ClsPric": r["close"], "LastPric": r["last"], "PrvsClsgPric": r["prev_close"],
            "SttlmPric": r["close"], "TtlTradgVol": r["volume"], "TtlTrfVal": r["turnover"],
            "TtlNbOfTxsExctd": r["trades"], "SsnId": "F1", "NewBrdLotQty": 1,
        }
        lines.append(",".join(str(vals.get(c, "")) for c in cols))
    return "\n".join(lines) + "\n"


def zipped(name: str, text: str) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(name, text)
    return buf.getvalue()


def url_map() -> dict[str, bytes]:
    """URL -> zip bytes, exactly as NSE would serve them."""
    out = {}
    for d in TRADING_DAYS:
        if d >= UDIFF_START:
            url = udiff_url(d)
            out[url] = zipped(url.rsplit("/", 1)[-1].removesuffix(".zip"), udiff_csv(d))
        else:
            url = legacy_url(d)
            out[url] = zipped(url.rsplit("/", 1)[-1].removesuffix(".zip"), legacy_csv(d))
    return out


CORPORATE_ACTIONS_CSV = '''"SYMBOL","COMPANY NAME","SERIES","PURPOSE","FACE VALUE","EX-DATE","RECORD DATE","BC START DATE","BC END DATE","ND START DATE","ND END DATE","ACTUAL PAYMENT DATE"
"ABC","ABC Limited","EQ","Face Value Split (Sub-Division) - From Rs 10/- Per Share To Re 1/- Per Share","10","04-Jul-2024","04-Jul-2024","-","-","-","-","-"
"DEF","DEF Industries Limited","EQ","Bonus 1:1","5","10-Jul-2024","10-Jul-2024","-","-","-","-","-"
"RELIANCE","Reliance Industries Limited","EQ","Dividend - Rs 10 Per Share","10","09-Jul-2024","09-Jul-2024","-","-","-","-","-"
"RELIANCE","Reliance Industries Limited","EQ","Annual General Meeting","10","09-Jul-2024","-","-","-","-","-","-"
'''

NIFTY_SNAPSHOT_CSV = """Company Name,Industry,Symbol,Series,ISIN Code
Reliance Industries Ltd.,Oil Gas & Consumable Fuels,RELIANCE,EQ,INE002A01018
New XYZ Ltd.,Consumer Services,NEWXYZ,EQ,INEXYZ01011
DEF Industries Ltd.,Capital Goods,DEF,EQ,INEDEF01012
"""

# ABC was replaced by DEF from 2024-07-10; XYZ joined (under its old name) on 2024-07-03.
NIFTY_CHANGES_CSV = """index_name,effective_date,symbol,change,source
NIFTY 50,2024-07-10,DEF,ADD,synthetic test
NIFTY 50,2024-07-10,ABC,REMOVE,synthetic test
NIFTY 50,2024-07-03,XYZ,ADD,synthetic test
"""
