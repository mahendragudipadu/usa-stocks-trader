import pandas as pd
from .base import BaseStrategy

class Supertrend(BaseStrategy):
    name = "supertrend"
    def generate_signal(self, df: pd.DataFrame) -> str:
        if len(df) < 20: return "HOLD"
        df = self._compute(df.copy(), self.config["period"], self.config["multiplier"])
        p, curr = df.iloc[-2], df.iloc[-1]
        if p["trend"] == -1 and curr["trend"] == 1: return "BUY"
        if p["trend"] == 1 and curr["trend"] == -1: return "SELL"
        return "HOLD"

    def _compute(self, df, period, mult):
        atr = self._atr(df, period)
        hl2 = (df["high"] + df["low"]) / 2
        ub = hl2 + mult * atr
        lb = hl2 - mult * atr
        trend = [0] * len(df)
        for i in range(1, len(df)):
            if df["close"].iloc[i] > ub.iloc[i-1]: trend[i] = 1
            elif df["close"].iloc[i] < lb.iloc[i-1]: trend[i] = -1
            else: trend[i] = trend[i-1]
        df["trend"] = trend
        return df
