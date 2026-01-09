import os
import sys

# Add parent directory to path to allow importing from sdk
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sdk.trading_sdk import TradingSDK
from sdk.exceptions import BajajClientException

def run_demo():
    # Initialize SDK
    sdk = TradingSDK()

    try:
        print("--- 1. Fetching Tradable Instruments ---")
        instruments = sdk.get_instruments()
        for inst in instruments:
            print(f"{inst['symbol']} ({inst['exchange']}) - LTP: {inst['lastTradedPrice']}")

        print("\n--- 2. Placing a MARKET BUY Order for BAJAJFINSV ---")
        buy_res = sdk.place_order("BAJAJFINSV", "BUY", "MARKET", 10)
        order_id = buy_res["orderId"]
        print(f"Order Placed. ID: {order_id}, Status: {buy_res['status']}")

        print("\n--- 3. Checking Order Status ---")
        status = sdk.get_order_status(order_id)
        print(f"Order Detail: {status}")

        print("\n--- 4. Placing a LIMIT SELL Order for TCS ---")
        # Placing a limit order higher than LTP to show 'PLACED' state
        sell_res = sdk.place_order("TCS", "SELL", "LIMIT", 5, 4000.0)
        print(f"Order Placed. ID: {sell_res['orderId']}, Status: {sell_res['status']}")

        print("\n--- 5. Fetching Executed Trades ---")
        trades = sdk.get_trades()
        for trade in trades:
            print(f"Trade: {trade['type']} {trade['quantity']} {trade['symbol']} @ {trade['price']}")

        print("\n--- 6. Viewing Portfolio Holdings ---")
        portfolio = sdk.get_portfolio()
        for item in portfolio:
            print(f"Holding: {item['symbol']}, Qty: {item['quantity']}, Avg Price: {item['averagePrice']}, Value: {item['currentValue']}")

    except BajajClientException as e:
        print(f"SDK Error: {e}")
    except Exception as e:
        print(f"General Error: {e}")

if __name__ == "__main__":
    run_demo()
