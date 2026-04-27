import os, requests
from loguru import logger

def send(text):
    t, c = os.environ.get("TELEGRAM_BOT_TOKEN",""), os.environ.get("TELEGRAM_CHAT_ID","")
    if not t or not c: return
    try: requests.post(f"https://api.telegram.org/bot{t}/sendMessage",
                       json={"chat_id":c,"text":text,"parse_mode":"Markdown"},timeout=5)
    except Exception as e: logger.warning("Telegram: {}",e)

def alert_signal(sym,sig,sent,price,mode,strat):
    icon="🟢" if sig=="BUY" else "🔴"
    send(f"{icon} *[{mode.upper()}] {sig}*\nSymbol: `{sym}`\nStrategy: {strat}\nPrice: ${price:,.2f}\nSentiment: {sent}")

def alert_order(sym,side,size,price,sl,tp,oid,mode):
    send(f"📋 *[{mode.upper()}] Order*\n`{sym}` {side.upper()} {size}\nPrice: ${price:,.2f} | SL: ${sl:,.2f} | TP: ${tp:,.2f}\nID: `{oid}`")

def alert_close(sym,reason,pnl,mode):
    send(f"{'✅' if pnl>=0 else '❌'} *[{mode.upper()}] Closed*\n`{sym}` {reason}\nPnL: ${pnl:+.2f}")

def alert_blocked(sym,sent,reason,mode):
    send(f"🚫 *[{mode.upper()}] Blocked*\n`{sym}` {sent}\n{reason}")

def alert_daily(pnl,trades,bal,mode):
    send(f"{'📈' if pnl>=0 else '📉'} *[{mode.upper()}] Daily Summary*\nPnL: ${pnl:+.2f} | Trades: {trades}\nBalance: ${bal:,.2f}")
