import pandas as pd
from .base import BaseStrategy

class VWAPReversion(BaseStrategy):
    name = "vwap"
    def generate_signal(self, df: pd.DataFrame) -> str:
        if len(df) < 20: return "HOLD"
        df = df.copy()
        df["vwap"] = (df["close"] * df["volume"]).cumsum() / df["volume"].cumsum()
        curr, prev = df.iloc[-1], df.iloc[-2]
        dev = (curr["close"] - curr["vwap"]) / curr["vwap"]
        thresh = self.config["deviation_threshold"]
        if dev < -thresh and curr["close"] > prev["close"]: return "BUY"
        if dev > thresh and curr["close"] < prev["close"]: return "SELL"
        return "HOLD"
