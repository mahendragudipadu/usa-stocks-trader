import pandas as pd
from .base import BaseStrategy

class EMACrossover(BaseStrategy):
    name = "ema"
    def generate_signal(self, df: pd.DataFrame) -> str:
        if len(df) < 30: return "HOLD"
        c = self.config
        df = df.copy()
        df["ef"] = self._ema(df["close"], c["fast"])
        df["es"] = self._ema(df["close"], c["slow"])
        df["rsi"] = self._rsi(df["close"], c["rsi_period"])
        df["vol_ma"] = df["volume"].rolling(20).mean()
        p, curr = df.iloc[-2], df.iloc[-1]
        rsi_ok = c["rsi_min"] <= curr["rsi"] <= c["rsi_max"]
        vol_ok = curr["volume"] > 1.5 * curr["vol_ma"]
        if p["ef"] <= p["es"] and curr["ef"] > curr["es"] and rsi_ok and vol_ok: return "BUY"
        if p["ef"] >= p["es"] and curr["ef"] < curr["es"] and rsi_ok and vol_ok: return "SELL"
        return "HOLD"
