import logging
from flask import Flask, request, jsonify
from flask_cors import CORS
from .engine import engine_core, run_matching_logic

# Configure centralized logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger(__name__)

# Constants
API_KEY = "sk_live_bajaj_api_2026"

app = Flask(__name__)
CORS(app)

# SSE Event Queues
event_queues = []

# Middleware: Authentication
@app.before_request
def check_auth():
    # Only protect /api/ endpoints, skip docs and static
    if request.path.startswith('/api/v1/') and request.path != '/api/v1/docs':
        key = request.headers.get('X-API-KEY')
        if key != API_KEY:
            return jsonify({"error": "Unauthorized", "message": "Valid X-API-KEY header required"}), 401
    
    logger.info(f"Request: {request.method} {request.path}")

def broadcast_event(data):
    """Notify all stream listeners"""
    for q in event_queues:
        q.append(data)

@app.route('/api/v1/instruments', methods=['GET'])
def get_instruments():
    return jsonify(engine_core.fetch_catalog())

@app.route('/api/v1/orders', methods=['POST'])
def place_order():
    data = request.json
    logger.info(f"Placing order: {data}")
    
    # Validation logic
    symbol = data.get("symbol")
    order_type = data.get("type") 
    order_style = data.get("style") 
    quantity = data.get("quantity")
    price = data.get("price")

    if not all([symbol, order_type, order_style]) or quantity is None:
        return jsonify({"error": "Missing mandatory fields"}), 400
    
    if quantity <= 0:
        return jsonify({"error": "Quantity must be > 0"}), 400
    
    if order_style == "LIMIT" and price is None:
        return jsonify({"error": "Price is mandatory for LIMIT orders"}), 400

    order_intent = {
        "symbol": symbol,
        "type": order_type,
        "style": order_style,
        "quantity": quantity,
        "price": price,
        "status": "NEW" 
    }
    
    order_id = engine_core.record_intent(order_intent)
    run_matching_logic(order_intent)
    
    # Broadcast the update
    broadcast_event({
        "type": "ORDER_UPDATE",
        "orderId": order_id,
        "status": order_intent["status"],
        "symbol": symbol
    })
    
    logger.info(f"Order processed: {order_id}, Status: {order_intent['status']}")
    return jsonify({"orderId": order_id, "status": order_intent["status"]}), 201

@app.route('/api/v1/docs', methods=['GET'])
def get_docs():
    import os
    import json
    path = os.path.join(os.path.dirname(__file__), 'openapi.json')
    with open(path, 'r') as f:
        spec = json.load(f)
    return jsonify(spec)

@app.route('/api/v1/orders/<order_id>', methods=['GET'])
def get_order_status(order_id):
    order = engine_core.fetch_intent(order_id)
    if not order:
        return jsonify({"error": "Order not found"}), 404
    return jsonify(order)

@app.route('/api/v1/trades', methods=['GET'])
def get_trades():
    return jsonify(engine_core.fetch_history())

@app.route('/api/v1/portfolio', methods=['GET'])
def get_portfolio():
    # Functional Requirement: symobl, quantity, averagePrice, currentValue
    return jsonify(engine_core.fetch_summary())

@app.route('/api/v1/stream')
def stream():
    def event_stream():
        import json
        q = []
        event_queues.append(q)
        try:
            while True:
                if q:
                    event = q.pop(0)
                    yield f"data: {json.dumps(event)}\n\n"
                import time
                time.sleep(0.5)
        finally:
            event_queues.remove(q)
            
    return app.response_class(event_stream(), mimetype='text/event-stream')

if __name__ == '__main__':
    # Using Port 5001 for better local stability
    app.run(debug=False, port=5001)
