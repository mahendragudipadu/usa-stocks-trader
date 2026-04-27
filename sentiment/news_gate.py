import os
import requests
from datetime import datetime, timedelta
from groq import Groq
from loguru import logger

PROMPT = """You are a US stock market analyst. Analyze these headlines and rate overall sentiment for S&P 500 / NASDAQ.
Headlines:\n{headlines}
Respond with exactly one word: BULLISH, BEARISH, or NEUTRAL. Then one sentence why."""


def get_fear_greed() -> tuple[int, str]:
    try:
        d = requests.get("https://api.alternative.me/fng/?limit=1", timeout=5).json()["data"][0]
        return int(d["value"]), d["value_classification"]
    except Exception:
        return 50, "Neutral"


def _headlines(api_key: str, mins: int) -> list[str]:
    from_t = (datetime.utcnow() - timedelta(minutes=mins)).strftime("%Y-%m-%dT%H:%M:%SZ")
    try:
        r = requests.get("https://newsapi.org/v2/everything", params={
            "q": "S&P 500 OR NASDAQ OR Fed OR stocks OR \"Wall Street\" OR earnings",
            "language": "en", "from": from_t, "sortBy": "publishedAt",
            "pageSize": 20, "apiKey": api_key,
        }, timeout=10)
        return [a["title"] for a in r.json().get("articles", []) if a.get("title")]
    except Exception:
        return []


def _groq(headlines: list[str], model: str) -> tuple[str, str]:
    key = os.environ.get("GROQ_API_KEY", "")
    if not key or not headlines: return "NEUTRAL", "No data"
    try:
        r = Groq(api_key=key).chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": PROMPT.format(
                headlines="\n".join(f"- {h}" for h in headlines[:15]))}],
            max_tokens=80, temperature=0.1,
        )
        lines = r.choices[0].message.content.strip().splitlines()
        s = lines[0].strip().upper()
        return (s if s in ("BULLISH","BEARISH","NEUTRAL") else "NEUTRAL"), (lines[1] if len(lines)>1 else "")
    except Exception as e:
        return "NEUTRAL", str(e)


def is_trade_allowed(cfg: dict) -> tuple[bool, str, str]:
    signals = []
    if cfg.get("use_fear_greed", True):
        fg, lbl = get_fear_greed()
        logger.info("Fear & Greed: {} ({})", fg, lbl)
        if fg < cfg.get("fear_greed_block_below", 20):
            return False, "BEARISH", f"Extreme fear ({fg})"
        signals.append("BULLISH" if fg >= 50 else "BEARISH" if fg < 35 else "NEUTRAL")

    hl = _headlines(os.environ.get("NEWS_API_KEY", ""), cfg.get("lookback_minutes", 30))
    s, reason = _groq(hl, cfg.get("model", "llama-3.3-70b-versatile"))
    signals.append(s)
    logger.info("Groq: {} | {}", s, reason)

    bearish = signals.count("BEARISH")
    total   = len(signals)
    final   = "BEARISH" if bearish > total/2 else ("BULLISH" if signals.count("BULLISH") > total/2 else "NEUTRAL")
    allowed = final not in cfg.get("block_on", ["BEARISH"])
    return allowed, final, str(signals)
