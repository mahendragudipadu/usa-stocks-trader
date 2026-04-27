from datetime import datetime, timedelta
import math
from loguru import logger


def next_expiry(days_out: int = 1) -> str:
    """Return nearest expiry date (Friday) at least `days_out` away."""
    d = datetime.now() + timedelta(days=days_out)
    while d.weekday() != 4:   # 4 = Friday
        d += timedelta(days=1)
    return d.strftime("%Y-%m-%d")


def atm_strike(spot: float, interval: float = 1.0) -> float:
    return round(spot / interval) * interval


def select_option(spot: float, signal: str, symbol: str, expiry_days: int = 1) -> dict:
    option_type = "call" if signal == "BUY" else "put"
    strike      = atm_strike(spot)
    expiry      = next_expiry(expiry_days)
    # Alpaca options symbol format: AAPL240119C00150000
    exp_fmt  = datetime.strptime(expiry, "%Y-%m-%d").strftime("%y%m%d")
    cp       = "C" if option_type == "call" else "P"
    strike_i = int(strike * 1000)
    opt_sym  = f"{symbol}{exp_fmt}{cp}{strike_i:08d}"
    logger.info("Selected option: {} | spot={} strike={} expiry={}", opt_sym, spot, strike, expiry)
    return {"symbol": opt_sym, "option_type": option_type, "strike": strike, "expiry": expiry}
