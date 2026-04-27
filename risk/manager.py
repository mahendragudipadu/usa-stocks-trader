from dataclasses import dataclass
from loguru import logger

@dataclass
class Position:
    symbol: str; side: str; size: float; entry: float
    sl: float; tp: float; order_id: str
    trail_high: float = 0.0; trail_low: float = float("inf")

class RiskManager:
    def __init__(self, cfg: dict):
        self.cfg = cfg
        self._pnl = 0.0; self._positions: dict[str, Position] = {}; self._trades = 0

    def can_trade(self, balance: float) -> tuple[bool, str]:
        if self._pnl <= -(balance * self.cfg["max_daily_loss_pct"]):
            return False, f"Daily loss limit hit (${self._pnl:.2f})"
        if len(self._positions) >= self.cfg["max_open_positions"]:
            return False, "Max positions reached"
        return True, "OK"

    def size(self, balance: float, price: float) -> float:
        return round((balance * self.cfg["max_capital_per_trade_pct"]) / price, 6)

    def sl_price(self, entry: float, side: str) -> float:
        p = self.cfg["stop_loss_pct"]
        return round(entry * (1-p) if side == "buy" else entry * (1+p), 2)

    def tp_price(self, entry: float, side: str) -> float:
        p = self.cfg["take_profit_pct"]
        return round(entry * (1+p) if side == "buy" else entry * (1-p), 2)

    def register(self, symbol, side, size, entry, oid):
        self._positions[symbol] = Position(symbol, side, size, entry,
            self.sl_price(entry, side), self.tp_price(entry, side), oid,
            trail_high=entry, trail_low=entry)
        self._trades += 1

    def check_exits(self, symbol: str, ltp: float) -> str | None:
        pos = self._positions.get(symbol)
        if not pos: return None
        if self.cfg.get("trailing_stop"):
            tp = self.cfg["trailing_stop_pct"]
            if pos.side == "buy":
                pos.trail_high = max(pos.trail_high, ltp)
                if ltp <= pos.trail_high * (1 - tp): return "TRAIL_STOP"
            else:
                pos.trail_low = min(pos.trail_low, ltp)
                if ltp >= pos.trail_low * (1 + tp): return "TRAIL_STOP"
        if pos.side == "buy":
            if ltp <= pos.sl: return "STOP_LOSS"
            if ltp >= pos.tp: return "TAKE_PROFIT"
        else:
            if ltp >= pos.sl: return "STOP_LOSS"
            if ltp <= pos.tp: return "TAKE_PROFIT"
        return None

    def close(self, symbol: str, exit_price: float, reason: str) -> float:
        pos = self._positions.pop(symbol, None)
        if not pos: return 0.0
        pnl = (exit_price - pos.entry) * pos.size * (1 if pos.side == "buy" else -1)
        self._pnl += pnl
        logger.info("Closed {} | {} pnl=${:.2f} daily=${:.2f}", symbol, reason, pnl, self._pnl)
        return pnl

    def has_position(self, s): return s in self._positions
    def get_position(self, s): return self._positions.get(s)
    def reset_daily(self): self._pnl = 0.0; self._trades = 0
    @property
    def daily_pnl(self): return self._pnl
    @property
    def trades_today(self): return self._trades
