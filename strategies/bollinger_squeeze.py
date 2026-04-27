import pandas as pd
from .base import BaseStrategy

class BollingerSqueeze(BaseStrategy):
    name = "bb_squeeze"
    def generate_signal(self, df: pd.DataFrame) -> str:
        if len(df) < 40: return "HOLD"
        c = self.config
        df = df.copy()
        df["mid"] = self._sma(df["close"], c["period"])
        df["std"] = df["close"].rolling(c["period"]).std()
        df["width"] = (df["std"] * 2 * c["std_dev"]) / df["mid"]
        p, curr = df.iloc[-2], df.iloc[-1]
        if p["width"] < c["squeeze_threshold"] and curr["width"] > p["width"]:
            return "BUY" if curr["close"] > curr["mid"] else "SELL"
        return "HOLD"
