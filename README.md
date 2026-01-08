# Simplified Trading Wrapper SDK & Backend

This project implements a simplified Trading API platform and a corresponding Wrapper SDK. It simulates core trading workflows like viewing instruments, placing orders, checking status, and viewing portfolios.

## Table of Contents
1. [Architecture](#architecture)
2. [Setup and Run](#setup-and-run)
3. [API Details](#api-details)
4. [SDK Usage](#sdk-usage)
5. [Assumptions](#assumptions)

## Architecture
- **Backend**: Built with Python/Flask using in-memory storage.
- **SDK**: A Python class-based wrapper using the `requests` library.
- **Workflow**: 
  - Instruments are pre-loaded.
  - MARKET orders execute immediately.
  - LIMIT orders execute if the limit price conditions are met relative to the Last Traded Price (LTP).
  - Executed orders create Trade records and update the Portfolio.

## Setup and Run

### Prerequisites
- Python 3.10+
- pip

### 1. Install Dependencies
```bash
pip install flask flask-cors requests
```

### 2. Start the Backend Server
```bash
# From the project root
python -m backend.app
```
(Keep this running in one terminal window)

### 3. Run the Demo Script
```bash
# From the project root
python examples/demo.py
```

## API Details
All APIs use `http://localhost:5000/api/v1` as the base URL.

- `GET /instruments`: Fetch all tradable instruments.
- `POST /orders`: Place a new order.
  - Body: `{"symbol": "RELIANCE", "type": "BUY", "style": "MARKET", "quantity": 10}`
- `GET /orders/{orderId}`: Get status and details of an order.
- `GET /trades`: Get all executed trades.
- `GET /portfolio`: Get current holdings and their values.

## SDK Usage
```python
from sdk.trading_sdk import TradingSDK

sdk = TradingSDK(base_url="http://localhost:5000/api/v1")

# Fetch instruments
instruments = sdk.get_instruments()

# Place a market order
order = sdk.place_order(symbol="RELIANCE", side="BUY", style="MARKET", quantity=5)

# Get portfolio
portfolio = sdk.get_portfolio()
```

## Assumptions
1. **Simplified Execution**: Market orders execute exactly at the instrument's lastTradedPrice.
2. **Persistence**: All data is stored in-memory and will be lost when the server restarts.
3. **Authentication**: Authentication is mocked (single user implicitly handled).
4. **Validation**: Basic validation for quantity (>0) and limit price is implemented in both SDK and Backend.
