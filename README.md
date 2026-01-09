# Bajaj Trading System - SDK & Backend Wrapper

This project implements a simplified Trading API platform and a corresponding Wrapper SDK, simulating core trading workflows as per the assignment requirements.

## Functional Coverage
- **Instrument APIs**: `GET /api/v1/instruments` with fields `symbol`, `exchange`, `instrumentType`, `lastTradedPrice`.
- **Order Management APIs**: `POST /api/v1/orders` with `type` (BUY/SELL), `style` (MARKET/LIMIT), `quantity`, and `price`. Supported states: `NEW`, `PLACED`, `EXECUTED`.
- **Trade APIs**: `GET /api/v1/trades` fetching executed fills.
- **Portfolio APIs**: `GET /api/v1/portfolio` with fields `symbol`, `quantity`, `averagePrice`, `currentValue`.
- **Web Frontend**: A premium, glassmorphic dashboard (HTML/CSS/JS) for visual trading and portfolio tracking.

## Technology Stack
- **Backend**: Python (Flask)
- **Database**: In-memory storage (Dictionary/List based)
- **Format**: JSON

## Setup and Run

### 1. Prerequisites
- Python 3.10+
- `pip install flask flask-cors requests`

### 2. Execution

To run the full demonstration, execute:
```bash
python run_demo.py
```
*(This launcher script handles starting the backend and running the SDK demo automatically).*

Alternatively, run manually:
**Terminal 1 (Backend)**: `python -m backend.app`
**Terminal 2 (SDK Demo)**: `python examples/demo.py`

## Sample API Usage (CURL Examples)

**Fetch Instruments**
```bash
curl http://127.0.0.1:5001/api/v1/instruments
```

**Place a Market Order**
```bash
curl -X POST http://127.0.0.1:5001/api/v1/orders \
     -H "Content-Type: application/json" \
     -d '{"symbol": "BAJAJFINSV", "type": "BUY", "style": "MARKET", "quantity": 10}'
```

**Fetch Portfolio**
```bash
curl http://127.0.0.1:5001/api/v1/portfolio
```

## Assumptions
1. **Simplified Execution**: Market orders execute at the instrument's `lastTradedPrice`.
2. **Limit Orders**: A limit order executes immediately if the limit price is favorable compared to the current market price, otherwise it remains in `PLACED` state.
3. **Mock Authentication**: A single user is assumed; no explicit auth token is required for this simulation.
