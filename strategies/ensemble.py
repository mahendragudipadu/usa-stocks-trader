import pandas as pd
from loguru import logger
from .ema_crossover import EMACrossover
from .bollinger_squeeze import BollingerSqueeze
from .macd import MACDStrategy
from .supertrend import Supertrend
from .vwap_reversion import VWAPReversion
from .rsi_divergence import RSIDivergence

TF_MAP = {"ema": "5Min", "bb_squeeze": "15Min", "macd": "15Min",
          "supertrend": "1Hour", "vwap": "5Min", "rsi_div": "1Hour"}

class EnsembleStrategy:
    def __init__(self, config: dict):
        sc = config["strategies"]
        wt = config["ensemble"]["weights"]
        self.min_votes = config["ensemble"]["min_votes"]
        self.strategies = {
            "ema":        (EMACrossover(sc["ema"]),           wt.get("ema", 1)),
            "bb_squeeze": (BollingerSqueeze(sc["bb_squeeze"]), wt.get("bb_squeeze", 1)),
            "macd":       (MACDStrategy(sc["macd"]),          wt.get("macd", 1)),
            "supertrend": (Supertrend(sc["supertrend"]),      wt.get("supertrend", 2)),
            "vwap":       (VWAPReversion(sc["vwap"]),         wt.get("vwap", 1)),
            "rsi_div":    (RSIDivergence(sc["rsi_div"]),      wt.get("rsi_div", 1)),
        }

    def generate_signal(self, symbol: str, cache: dict) -> str:
        buy, sell, log = 0, 0, {}
        for name, (strat, w) in self.strategies.items():
            df = cache.get(f"{symbol}_{TF_MAP[name]}", pd.DataFrame())
            sig = strat.generate_signal(df) if not df.empty else "HOLD"
            log[name] = sig
            if sig == "BUY": buy += w
            elif sig == "SELL": sell += w
        logger.info("{} ensemble BUY={} SELL={} | {}", symbol, buy, sell, log)
        if buy >= self.min_votes and buy > sell: return "BUY"
        if sell >= self.min_votes and sell > buy: return "SELL"
        return "HOLD"
