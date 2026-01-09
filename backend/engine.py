import sqlite3
import uuid
import os
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class TradingEngine:
    def __init__(self, db_path="trading.db"):
        self.db_path = db_path
        self._init_db()
        self._seed_instruments()

    def _get_connection(self):
        return sqlite3.connect(self.db_path)

    def _init_db(self):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            # Instruments Table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS instruments (
                    symbol TEXT PRIMARY KEY,
                    exchange TEXT,
                    instrumentType TEXT,
                    lastTradedPrice REAL
                )
            ''')
            # Orders Table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS orders (
                    orderId TEXT PRIMARY KEY,
                    symbol TEXT,
                    type TEXT,
                    style TEXT,
                    quantity INTEGER,
                    price REAL,
                    status TEXT,
                    createdAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            # Trades Table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS trades (
                    trade_id TEXT PRIMARY KEY,
                    orderId TEXT,
                    symbol TEXT,
                    type TEXT,
                    quantity INTEGER,
                    price REAL,
                    time TEXT
                )
            ''')
            conn.commit()

    def _seed_instruments(self):
        catalog = [
            ("BAJAJFINSV", "NSE", "EQUITY", 1600.50),
            ("BAJFINANCE", "NSE", "EQUITY", 7100.00),
            ("INFY", "NSE", "EQUITY", 1450.00),
            ("RELIANCE", "NSE", "EQUITY", 2500.25),
            ("TCS", "NSE", "EQUITY", 3800.30),
            ("HDFCBANK", "NSE", "EQUITY", 1650.00),
            ("ICICIBANK", "NSE", "EQUITY", 950.00),
            ("WIPRO", "NSE", "EQUITY", 420.00),
            ("HCLTECH", "NSE", "EQUITY", 1200.00),
            ("KOTAKBANK", "NSE", "EQUITY", 1850.00),
            ("AAPL", "NASDAQ", "EQUITY", 185.50),
            ("MSFT", "NASDAQ", "EQUITY", 420.25),
            ("GOOGL", "NASDAQ", "EQUITY", 145.30),
            ("AMZN", "NASDAQ", "EQUITY", 175.00),
            ("META", "NASDAQ", "EQUITY", 480.00)
        ]
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.executemany('''
                INSERT OR REPLACE INTO instruments (symbol, exchange, instrumentType, lastTradedPrice)
                VALUES (?, ?, ?, ?)
            ''', catalog)
            conn.commit()

    def fetch_catalog(self):
        with self._get_connection() as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM instruments")
            return [dict(row) for row in cursor.fetchall()]

    def find_entry(self, symbol):
        with self._get_connection() as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM instruments WHERE symbol = ?", (symbol,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def record_intent(self, intent):
        uid = str(uuid.uuid4())
        intent["orderId"] = uid
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO orders (orderId, symbol, type, style, quantity, price, status)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (uid, intent["symbol"], intent["type"], intent["style"], intent["quantity"], intent["price"], intent["status"]))
            conn.commit()
        return uid

    def fetch_intent(self, orderId):
        with self._get_connection() as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM orders WHERE orderId = ?", (orderId,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def process_fill(self, fill_data):
        trade_id = str(uuid.uuid4())
        with self._get_connection() as conn:
            cursor = conn.cursor()
            # Record Trade
            cursor.execute('''
                INSERT INTO trades (trade_id, orderId, symbol, type, quantity, price, time)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (trade_id, fill_data["orderId"], fill_data["symbol"], fill_data["type"], fill_data["quantity"], fill_data["price"], fill_data["time"]))
            
            # Update Order Status
            cursor.execute("UPDATE orders SET status = ? WHERE orderId = ?", (fill_data["status"], fill_data["orderId"]))
            conn.commit()

    def fetch_history(self):
        with self._get_connection() as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM trades ORDER BY time DESC")
            return [dict(row) for row in cursor.fetchall()]

    def fetch_summary(self):
        # Calculate portfolio from trades
        with self._get_connection() as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT symbol, type, quantity, price FROM trades")
            trades = cursor.fetchall()
            
            port = {}
            for t in trades:
                sym = t["symbol"]
                if sym not in port:
                    port[sym] = {"symbol": sym, "quantity": 0, "totalCost": 0.0}
                
                if t["type"] == "BUY":
                    port[sym]["quantity"] += t["quantity"]
                    port[sym]["totalCost"] += (t["quantity"] * t["price"])
                else:
                    port[sym]["quantity"] -= t["quantity"]
                    # In a simplified model, we don't adjust totalCost on sell for averagePrice preservation
            
            summary = []
            for sym, data in port.items():
                if data["quantity"] <= 0: continue
                
                avg_price = data["totalCost"] / data["quantity"]
                entry = self.find_entry(sym)
                ltp = entry["lastTradedPrice"] if entry else 0.0
                
                summary.append({
                    "symbol": sym,
                    "quantity": data["quantity"],
                    "averagePrice": avg_price,
                    "currentValue": data["quantity"] * ltp
                })
            return summary

engine_core = TradingEngine()

def run_matching_logic(intent):
    entry = engine_core.find_entry(intent["symbol"])
    if not entry:
        with engine_core._get_connection() as conn:
            conn.execute("UPDATE orders SET status = 'REJECTED' WHERE orderId = ?", (intent["orderId"],))
        return

    fill_price = entry["lastTradedPrice"]
    
    if intent["style"] == "LIMIT":
        if intent["type"] == "BUY" and intent["price"] < fill_price:
            # Leave as PLACED
            return
        if intent["type"] == "SELL" and intent["price"] > fill_price:
            # Leave as PLACED
            return
        fill_price = intent["price"]

    fill_data = {
        "orderId": intent["orderId"],
        "symbol": intent["symbol"],
        "type": intent["type"],
        "quantity": intent["quantity"],
        "price": fill_price,
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "status": "EXECUTED"
    }
    engine_core.process_fill(fill_data)
