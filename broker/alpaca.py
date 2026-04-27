import os
from datetime import datetime, timedelta
from loguru import logger

PAPER_BASE = "https://paper-api.alpaca.markets"
LIVE_BASE  = "https://api.alpaca.markets"
DATA_BASE  = "https://data.alpaca.markets"


class AlpacaBroker:
    def __init__(self, mode: str = "dry"):
        self.mode = mode
        self.dry  = (mode == "dry")
        self._order_counter = 0
        self._dry_positions: dict[str, dict] = {}

        if not self.dry:
            from alpaca.trading.client import TradingClient
            from alpaca.data.historical import StockHistoricalDataClient
            from alpaca.data.live import StockDataStream

            api_key    = os.environ["ALPACA_API_KEY"]
            api_secret = os.environ["ALPACA_API_SECRET"]
            paper      = (mode == "paper")

            self.trading = TradingClient(api_key, api_secret, paper=paper)
            self.data    = StockHistoricalDataClient(api_key, api_secret)
            self.stream  = StockDataStream(api_key, api_secret, feed="iex")
        else:
            self.trading = None
            self.data    = None
            self.stream  = None

        logger.info("AlpacaBroker initialized | mode={}", mode)

    def get_balance(self) -> float:
        if self.dry:
            return 100000.0
        try:
            acct = self.trading.get_account()
            return float(acct.buying_power)
        except Exception as e:
            logger.error("Balance failed: {}", e)
            return 0.0

    def get_ltp(self, symbol: str) -> float:
        if self.dry:
            return 0.0
        try:
            from alpaca.data.requests import StockLatestQuoteRequest
            req  = StockLatestQuoteRequest(symbol_or_symbols=symbol)
            data = self.data.get_stock_latest_quote(req)
            q    = data[symbol]
            return float((q.ask_price + q.bid_price) / 2)
        except Exception as e:
            logger.error("LTP failed for {}: {}", symbol, e)
            return 0.0

    def get_candles(self, symbol: str, timeframe: str, limit: int = 200):
        if self.dry:
            return None
        try:
            from alpaca.data.requests import StockBarsRequest
            from alpaca.data.timeframe import TimeFrame, TimeFrameUnit
            tf_map = {
                "1Min": TimeFrame.Minute, "5Min": TimeFrame(5, TimeFrameUnit.Minute),
                "15Min": TimeFrame(15, TimeFrameUnit.Minute),
                "1Hour": TimeFrame.Hour, "1Day": TimeFrame.Day,
            }
            tf = tf_map.get(timeframe, TimeFrame(5, TimeFrameUnit.Minute))
            req = StockBarsRequest(
                symbol_or_symbols=symbol,
                timeframe=tf,
                start=datetime.now() - timedelta(days=30),
                limit=limit,
                feed="iex",
            )
            bars = self.data.get_stock_bars(req)
            import pandas as pd
            df = bars.df.reset_index()
            if "symbol" in df.columns:
                df = df[df["symbol"] == symbol].drop(columns=["symbol"])
            df = df.set_index("timestamp").rename(columns={
                "open": "open", "high": "high", "low": "low",
                "close": "close", "volume": "volume"
            })
            return df
        except Exception as e:
            logger.error("Candles failed for {}: {}", symbol, e)
            return None

    def place_order(self, symbol: str, side: str, qty: float,
                    order_type: str = "market", limit_price: float | None = None,
                    time_in_force: str = "day") -> str | None:
        if self.dry:
            self._order_counter += 1
            oid = f"DRY_{self._order_counter:05d}"
            logger.info("[DRY] {} {} qty={} price={}", side.upper(), symbol, qty, limit_price or "MKT")
            return oid
        try:
            from alpaca.trading.requests import MarketOrderRequest, LimitOrderRequest
            from alpaca.trading.enums import OrderSide, TimeInForce
            s   = OrderSide.BUY if side == "buy" else OrderSide.SELL
            tif = TimeInForce.DAY if time_in_force == "day" else TimeInForce.GTC
            if order_type == "limit" and limit_price:
                req = LimitOrderRequest(symbol=symbol, qty=qty, side=s,
                                        time_in_force=tif, limit_price=limit_price)
            else:
                req = MarketOrderRequest(symbol=symbol, qty=qty, side=s, time_in_force=tif)
            order = self.trading.submit_order(req)
            logger.info("Order placed: {} {} {} | id={}", side, symbol, qty, order.id)
            return str(order.id)
        except Exception as e:
            logger.error("Order failed: {}", e)
            return None

    def close_position(self, symbol: str):
        if self.dry:
            logger.info("[DRY] Close position {}", symbol)
            return
        try:
            self.trading.close_position(symbol)
            logger.info("Position closed: {}", symbol)
        except Exception as e:
            logger.error("Close position failed for {}: {}", symbol, e)

    def get_positions(self) -> list:
        if self.dry:
            return []
        try:
            return self.trading.get_all_positions()
        except Exception as e:
            logger.error("Positions failed: {}", e)
            return []

    def close_all_positions(self):
        if self.dry:
            logger.info("[DRY] Close all positions")
            return
        try:
            self.trading.close_all_positions(cancel_orders=True)
            logger.info("All positions closed")
        except Exception as e:
            logger.error("Close all failed: {}", e)
