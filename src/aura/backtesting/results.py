"""The result of one backtest run: equity curve, fills with itemised costs, rejections, trades,
metrics and the configuration that produced them."""
from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from pathlib import Path

import pandas as pd

from aura.backtesting import metrics


@dataclass
class BacktestResult:
    strategy: str
    start: object
    end: object
    equity: pd.DataFrame
    fills: pd.DataFrame
    rejections: pd.DataFrame
    trades: pd.DataFrame
    metrics: dict
    config: dict

    @classmethod
    def build(cls, name, data, sessions, curve, fills, rejections, trades, constraints, costs, execution):
        eq = pd.DataFrame(curve)
        f = pd.DataFrame([{**{k: v for k, v in vars(x).items() if k != "costs"},
                           **{k: v for k, v in x.costs.as_dict().items()
                              if k not in ("side", "traded_value", "trade_date")}} for x in fills])
        if len(f):
            f = f.rename(columns={"total": "fees_total"})
        else:
            f = pd.DataFrame(columns=["traded_value", "brokerage", "fees_total", "slippage_cost"])
        rj = pd.DataFrame([vars(x) for x in rejections],
                          columns=["order_id", "trade_date", "security_id", "symbol", "side", "reason", "detail"])
        tr = pd.DataFrame([{**vars(x), "net_pnl": x.net_pnl} for x in trades])
        if tr.empty:
            tr = pd.DataFrame(columns=["net_pnl", "gross_pnl", "holding_sessions"])
        config = {"strategy": name, "index": data.index_name, "start": str(data.start), "end": str(data.end),
                  "adjust": data.adjust, "sessions": len(sessions), "constraints": asdict(constraints),
                  "broker": costs.broker, "costs_enabled": costs.enabled, "slippage_bps": execution.slippage_bps}
        m = metrics.compute(eq, tr, f, constraints.initial_capital)
        return cls(name, data.start, data.end, eq, f, rj, tr, m, config)

    def fingerprint(self) -> str:
        """Hash of the equity curve and fills: equal for identical runs (reproducibility)."""
        h = hashlib.sha256()
        h.update(self.equity.round(6).to_csv(index=False).encode())
        h.update(self.fills.round(6).to_csv(index=False).encode() if len(self.fills) else b"")
        return h.hexdigest()

    def write(self, out_dir: Path) -> Path:
        out_dir.mkdir(parents=True, exist_ok=True)
        self.equity.to_csv(out_dir / "equity.csv", index=False)
        self.fills.to_csv(out_dir / "fills.csv", index=False)
        self.rejections.to_csv(out_dir / "rejections.csv", index=False)
        self.trades.to_csv(out_dir / "trades.csv", index=False)
        (out_dir / "result.json").write_text(json.dumps(
            {"config": self.config, "metrics": self.metrics, "fingerprint": self.fingerprint()},
            indent=2, default=str))
        return out_dir
