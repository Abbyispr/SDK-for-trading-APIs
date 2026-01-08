from datetime import datetime
from .store import store

def execute_order(order):
    """
    Simulates order execution.
    - MARKET orders: Executed immediately at lastTradedPrice.
    - LIMIT orders: Executed immediately if price is reasonable (simulated).
    """
    instrument = store.get_instrument(order["symbol"])
    if not instrument:
        order["status"] = "REJECTED"
        return

    execution_price = instrument["lastTradedPrice"]
    
    if order["style"] == "LIMIT":
        # Simplified: If it's a BUY limit and price >= LTP, execute.
        # If it's a SELL limit and price <= LTP, execute.
        # Otherwise, stay PLACED.
        if order["type"] == "BUY" and order["price"] < execution_price:
            order["status"] = "PLACED"
            return
        if order["type"] == "SELL" and order["price"] > execution_price:
            order["status"] = "PLACED"
            return
        # If it matches, use the limit price or LTP? Usually limit price.
        execution_price = order["price"]

    # Execute
    order["status"] = "EXECUTED"
    trade = {
        "orderId": order["id"],
        "symbol": order["symbol"],
        "side": order["type"],
        "quantity": order["quantity"],
        "price": execution_price,
        "executionTime": datetime.now().isoformat()
    }
    store.add_trade(trade)
