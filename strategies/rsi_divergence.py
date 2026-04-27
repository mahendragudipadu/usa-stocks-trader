import pandas as pd
from .base import BaseStrategy

class RSIDivergence(BaseStrategy):
    name = "rsi_div"
    def generate_signal(self, df: pd.DataFrame) -> str:
        if len(df) < 20: return "HOLD"
        c = self.config
        df = df.copy()
        df["rsi"] = self._rsi(df["close"], c["rsi_period"])
        n = c["lookback"]
        wp, wr = df["close"].iloc[-n:], df["rsi"].iloc[-n:]
        curr_rsi = df["rsi"].iloc[-1]
        bullish = wp.idxmin() == df.index[-1] and curr_rsi > wr.min() and curr_rsi < c["oversold"] + 10
        bearish = wp.idxmax() == df.index[-1] and curr_rsi < wr.max() and curr_rsi > c["overbought"] - 10
        if bullish: return "BUY"
        if bearish: return "SELL"
        return "HOLD"
