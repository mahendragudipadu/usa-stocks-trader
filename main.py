import os, time, json
from dotenv import load_dotenv
from loguru import logger
load_dotenv()

from broker.alpaca import AlpacaBroker
from strategies.ema_crossover import EMACrossover
from strategies.bollinger_squeeze import BollingerSqueeze
from strategies.macd import MACDStrategy
from strategies.supertrend import Supertrend
from strategies.vwap_reversion import VWAPReversion
from strategies.rsi_divergence import RSIDivergence
from strategies.ensemble import EnsembleStrategy, TF_MAP
from options.selector import select_option
from sentiment.news_gate import is_trade_allowed
from risk.manager import RiskManager
from notifications import telegram
from scheduler.market_hours import is_market_open, is_squareoff_time, seconds_to_next_candle, today_str
import pandas as pd

STRAT_MAP = {
    "ema": lambda c: EMACrossover(c["strategies"]["ema"]),
    "bb_squeeze": lambda c: BollingerSqueeze(c["strategies"]["bb_squeeze"]),
    "macd": lambda c: MACDStrategy(c["strategies"]["macd"]),
    "supertrend": lambda c: Supertrend(c["strategies"]["supertrend"]),
    "vwap": lambda c: VWAPReversion(c["strategies"]["vwap"]),
    "rsi_div": lambda c: RSIDivergence(c["strategies"]["rsi_div"]),
}
STRAT_TF = {"ema":"5Min","bb_squeeze":"15Min","macd":"15Min",
            "supertrend":"1Hour","vwap":"5Min","rsi_div":"1Hour"}

def load_config():
    with open("config/config.json") as f: return json.load(f)

class USAStocksTrader:
    def __init__(self, config, strat_name, mode, style):
        self.config = config; self.strat_name = strat_name; self.mode = mode; self.style = style
        self.symbols  = config["instruments"]["stocks"]
        self.opt_syms = config["instruments"]["options_underlyings"]
        self.broker   = AlpacaBroker(mode=mode)
        self.risk     = RiskManager(config["risk"])
        self.strategy = EnsembleStrategy(config) if strat_name == "ensemble" else STRAT_MAP[strat_name](config)
        self._cache: dict = {}; self._last_day = None
        telegram.send(f"🚀 *USA Stocks Trader started*\nMode: `{mode}` | Strategy: `{strat_name}` | Style: `{style}`")

    def _refresh(self, intraday: bool):
        tf = "5Min" if intraday else "1Day"
        for sym in self.symbols:
            df = self.broker.get_candles(sym, tf)
            if df is not None: self._cache[f"{sym}_{tf}"] = df
        if self.strat_name == "ensemble":
            for tf2 in set(TF_MAP.values()) - {tf}:
                for sym in self.symbols:
                    df = self.broker.get_candles(sym, tf2)
                    if df is not None: self._cache[f"{sym}_{tf2}"] = df

    def _signal(self, sym):
        if self.strat_name == "ensemble": return self.strategy.generate_signal(sym, self._cache)
        tf = STRAT_TF.get(self.strat_name, "5Min")
        df = self._cache.get(f"{sym}_{tf}")
        return self.strategy.generate_signal(df) if df is not None and not df.empty else "HOLD"

    def _enter(self, sym, signal, sent, use_options: bool):
        ltp = self.broker.get_ltp(sym)
        if ltp <= 0: return
        bal = self.broker.get_balance()
        ok, reason = self.risk.can_trade(bal)
        if not ok: logger.warning("Risk: {}", reason); return
        side = "buy" if signal == "BUY" else "sell"

        if use_options and sym in self.opt_syms:
            opt = select_option(ltp, signal, sym)
            trade_sym = opt["symbol"]
            qty = max(1, int((bal * self.config["risk"]["max_capital_per_trade_pct"]) / (ltp * 100)))
        else:
            trade_sym = sym
            qty = max(1, int((bal * self.config["risk"]["max_capital_per_trade_pct"]) / ltp))

        telegram.alert_signal(sym, signal, sent, ltp, self.mode, self.strat_name)
        oid = self.broker.place_order(trade_sym, side, qty)
        if oid:
            self.risk.register(sym, side, qty, ltp, oid)
            telegram.alert_order(sym, side, qty, ltp, self.risk.sl_price(ltp, side), self.risk.tp_price(ltp, side), oid, self.mode)

    def _exit(self, sym, ltp, reason):
        pos = self.risk.get_position(sym)
        if not pos: return
        self.broker.close_position(sym)
        pnl = self.risk.close(sym, ltp, reason)
        telegram.alert_close(sym, reason, pnl, self.mode)

    def run(self):
        logger.info("USA Stocks Trader running")
        while True:
            try:
                today = today_str()
                if today != self._last_day:
                    if self._last_day: telegram.alert_daily(self.risk.daily_pnl, self.risk.trades_today, self.broker.get_balance(), self.mode)
                    self.risk.reset_daily(); self._last_day = today

                if not is_market_open(): time.sleep(30); continue

                if is_squareoff_time() and self.style in ("intraday", "both"):
                    logger.info("EOD squareoff")
                    self.broker.close_all_positions()
                    telegram.alert_daily(self.risk.daily_pnl, self.risk.trades_today, self.broker.get_balance(), self.mode)
                    time.sleep(600); continue

                intraday = self.style in ("intraday", "both")
                self._refresh(intraday)

                for sym in self.symbols:
                    if self.risk.has_position(sym):
                        ltp = self.broker.get_ltp(sym)
                        r = self.risk.check_exits(sym, ltp)
                        if r: self._exit(sym, ltp, r)
                        continue
                    sig = self._signal(sym)
                    if sig == "HOLD": continue
                    ok, sent, reason = is_trade_allowed(self.config["sentiment"])
                    if not ok: telegram.alert_blocked(sym, sent, reason, self.mode); continue
                    use_opts = intraday and self.config["intraday"]["use_options"]
                    self._enter(sym, sig, sent, use_opts)

                time.sleep(seconds_to_next_candle(5))
            except KeyboardInterrupt:
                telegram.send("⚠️ USA Stocks Trader stopped"); break
            except Exception as e:
                logger.error("Loop error: {}", e); time.sleep(60)

if __name__ == "__main__":
    cfg = load_config()
    USAStocksTrader(cfg,
        os.environ.get("STRATEGY","ensemble"),
        os.environ.get("TRADING_MODE","dry"),
        os.environ.get("STYLE","intraday")).run()
