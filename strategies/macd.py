import pandas as pd
from .base import BaseStrategy

class MACDStrategy(BaseStrategy):
    name = "macd"
    def generate_signal(self, df: pd.DataFrame) -> str:
        if len(df) < 50: return "HOLD"
        c = self.config
        df = df.copy()
        df["macd"] = self._ema(df["close"], c["fast"]) - self._ema(df["close"], c["slow"])
        df["signal"] = self._ema(df["macd"], c["signal"])
        df["hist"] = df["macd"] - df["signal"]
        p, curr = df.iloc[-2], df.iloc[-1]
        if p["hist"] < 0 and curr["hist"] > 0: return "BUY"
        if p["hist"] > 0 and curr["hist"] < 0: return "SELL"
        return "HOLD"
