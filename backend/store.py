import uuid

class Store:
    def __init__(self):
        self.instruments = [
            {"symbol": "RELIANCE", "exchange": "NSE", "instrumentType": "EQUITY", "lastTradedPrice": 2500.0},
            {"symbol": "TCS", "exchange": "NSE", "instrumentType": "EQUITY", "lastTradedPrice": 3400.0},
            {"symbol": "INFY", "exchange": "NSE", "instrumentType": "EQUITY", "lastTradedPrice": 1500.0},
            {"symbol": "HDFCBANK", "exchange": "NSE", "instrumentType": "EQUITY", "lastTradedPrice": 1600.0},
            {"symbol": "ICICIBANK", "exchange": "NSE", "instrumentType": "EQUITY", "lastTradedPrice": 900.0}
        ]
        self.orders = {}
        self.trades = []
        self.portfolio = {} # symbol -> {quantity, averagePrice}

    def get_instruments(self):
        return self.instruments

    def get_instrument(self, symbol):
        for inst in self.instruments:
            if inst["symbol"] == symbol:
                return inst
        return None

    def add_order(self, order):
        order_id = str(uuid.uuid4())
        order["id"] = order_id
        self.orders[order_id] = order
        return order_id

    def get_order(self, order_id):
        return self.orders.get(order_id)

    def add_trade(self, trade):
        trade["id"] = str(uuid.uuid4())
        self.trades.append(trade)
        self.update_portfolio(trade)

    def get_trades(self):
        return self.trades

    def update_portfolio(self, trade):
        symbol = trade["symbol"]
        qty = trade["quantity"]
        price = trade["price"]
        side = trade["side"] # BUY/SELL

        if symbol not in self.portfolio:
            self.portfolio[symbol] = {"symbol": symbol, "quantity": 0, "averagePrice": 0.0}

        p = self.portfolio[symbol]
        if side == "BUY":
            total_cost = (p["quantity"] * p["averagePrice"]) + (qty * price)
            p["quantity"] += qty
            p["averagePrice"] = total_cost / p["quantity"] if p["quantity"] > 0 else 0.0
        else:
            p["quantity"] -= qty
            # averagePrice doesn't change on SELL in many systems, or we can adjust it.
            # Usually it stays the same as the cost basis.

    def get_portfolio(self):
        result = []
        for symbol, data in self.portfolio.items():
            inst = self.get_instrument(symbol)
            current_value = data["quantity"] * (inst["lastTradedPrice"] if inst else 0.0)
            result.append({
                "symbol": symbol,
                "quantity": data["quantity"],
                "averagePrice": data["averagePrice"],
                "currentValue": current_value
            })
        return result

store = Store()
