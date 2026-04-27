#!/usr/bin/env bash
set -e
source .venv/bin/activate

echo ""
echo "=== USA Stocks Trader (Alpaca) ==="
echo ""
echo "Select mode:"
echo "  1) Dry run  (pure local simulation, zero API calls)"
echo "  2) Paper    (Alpaca paper account — \$100k virtual cash)"
echo "  3) Live     (real orders on your Alpaca account)"
read -rp "Choice [1/2/3]: " mode_choice

case "$mode_choice" in
  2) export TRADING_MODE=paper ;;
  3)
    echo ""
    echo "WARNING: Live mode places REAL orders with REAL money."
    read -rp "Type YES to confirm: " confirm
    [ "$confirm" != "YES" ] && echo "Aborted." && exit 1
    export TRADING_MODE=live
    ;;
  *) export TRADING_MODE=dry ;;
esac

echo ""
echo "Select strategy:"
echo "  1) EMA Crossover   (intraday)"
echo "  2) Bollinger Squeeze"
echo "  3) MACD"
echo "  4) Supertrend"
echo "  5) VWAP Reversion  (intraday)"
echo "  6) RSI Divergence"
echo "  7) Ensemble        (all vote — RECOMMENDED)"
read -rp "Choice [1-7]: " strat_choice

case "$strat_choice" in
  1) export STRATEGY=ema ;;
  2) export STRATEGY=bb_squeeze ;;
  3) export STRATEGY=macd ;;
  4) export STRATEGY=supertrend ;;
  5) export STRATEGY=vwap ;;
  6) export STRATEGY=rsi_div ;;
  *) export STRATEGY=ensemble ;;
esac

echo ""
echo "Select trading style:"
echo "  1) Intraday (positions close by 3:50 PM ET)"
echo "  2) Swing    (hold overnight / multi-day)"
echo "  3) Both"
read -rp "Choice [1/2/3]: " style_choice

case "$style_choice" in
  2) export STYLE=swing ;;
  3) export STYLE=both ;;
  *) export STYLE=intraday ;;
esac

echo ""
echo "Starting | Mode: $TRADING_MODE | Strategy: $STRATEGY | Style: $STYLE"
echo "Press Ctrl+C to stop."
python main.py
