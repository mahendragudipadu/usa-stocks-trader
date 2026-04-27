from abc import ABC, abstractmethod
import pandas as pd
import numpy as np

class BaseStrategy(ABC):
    name: str = "base"
    def __init__(self, config: dict): self.config = config
    @abstractmethod
    def generate_signal(self, df: pd.DataFrame) -> str: ...
    def _ema(self, s, p): return s.ewm(span=p, adjust=False).mean()
    def _sma(self, s, p): return s.rolling(p).mean()
    def _rsi(self, s, p):
        d = s.diff(); g = d.clip(lower=0).rolling(p).mean()
        l = (-d.clip(upper=0)).rolling(p).mean()
        return 100 - (100 / (1 + g / l.replace(0, np.nan)))
    def _atr(self, df, p):
        h,l,c = df["high"],df["low"],df["close"]
        tr = pd.concat([h-l,(h-c.shift()).abs(),(l-c.shift()).abs()],axis=1).max(axis=1)
        return tr.rolling(p).mean()
