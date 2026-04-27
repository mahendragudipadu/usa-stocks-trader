from datetime import datetime, time
import pytz

ET = pytz.timezone("America/New_York")
MARKET_OPEN  = time(9, 30)
MARKET_CLOSE = time(16, 0)
SQUAREOFF    = time(15, 50)

def now_et(): return datetime.now(ET)
def is_market_open():
    n = now_et()
    return n.weekday() < 5 and MARKET_OPEN <= n.time() <= MARKET_CLOSE
def is_squareoff_time(): return now_et().time() >= SQUAREOFF
def seconds_to_next_candle(mins):
    now = now_et(); e = (now.minute % mins)*60 + now.second
    return max(mins*60 - e, 5)
def today_str(): return now_et().strftime("%Y-%m-%d")
