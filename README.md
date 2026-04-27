# USA Stocks Trader — Alpaca

Automated algo trading bot for US stocks and options via **Alpaca Markets API**.
6 strategies + ensemble vote system. Dry / Paper ($100k virtual) / Live modes.

## Instruments
**Stocks**: SPY · QQQ · AAPL · MSFT · NVDA · GOOGL · AMZN · TSLA · META · NFLX
**Options**: SPY · QQQ · AAPL · MSFT · NVDA (calls/puts, 0–1 DTE)

## Modes
| Mode | Credentials | Real money |
|---|---|---|
| **Dry** | None — zero API calls | No |
| **Paper** | Free Alpaca paper keys | No — $100k virtual |
| **Live** | Alpaca live keys | Yes |

## Trading Styles
- **Intraday** — positions auto-close at 3:50 PM ET. Buys options (0–1 DTE calls/puts).
- **Swing** — holds overnight/multi-day. Trades shares directly.
- **Both** — runs intraday and swing logic in parallel.

## Quick Start
```bash
./init.sh   # creates .venv, installs deps, creates .env
# fill in .env with Alpaca paper keys (free at app.alpaca.markets)
./run.sh    # choose mode + strategy + style
```

## Strategies
EMA Crossover · Bollinger Squeeze · MACD · Supertrend · VWAP Reversion · RSI Divergence · **Ensemble (default)**

## Market Hours
NYSE/NASDAQ: **9:30 AM – 4:00 PM ET**, Mon–Fri. Bot waits outside market hours automatically.

## Paid Upgrades
| Tier | Cost | Benefit |
|---|---|---|
| Free | $0 | Groq + NewsAPI + Fear & Greed |
| Tier 2 | ~$37/mo | NewsAPI Developer (500 req/day) |
| Tier 3 | ~$99/mo | Benzinga Pro news feed via Alpaca |
