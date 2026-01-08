from flask import Flask, request, jsonify
from flask_cors import CORS
from .store import store
from .execution import execute_order

app = Flask(__name__)
CORS(app)

@app.route('/api/v1/instruments', methods=['GET'])
def get_instruments():
    return jsonify(store.get_instruments())

@app.route('/api/v1/orders', methods=['POST'])
def place_order():
    data = request.json
    
    # Validation
    symbol = data.get("symbol")
    order_type = data.get("type") # BUY/SELL
    order_style = data.get("style") # MARKET/LIMIT
    quantity = data.get("quantity")
    price = data.get("price")

    if not symbol or not order_type or not order_style or quantity is None:
        return jsonify({"error": "Missing mandatory fields"}), 400
    
    if quantity <= 0:
        return jsonify({"error": "Quantity must be > 0"}), 400
    
    if order_style == "LIMIT" and price is None:
        return jsonify({"error": "Price is mandatory for LIMIT orders"}), 400

    order = {
        "symbol": symbol,
        "type": order_type,
        "style": order_style,
        "quantity": quantity,
        "price": price,
        "status": "NEW",
        "createdAt": "" # Could add timestamp
    }
    
    order_id = store.add_order(order)
    
    # Simulate execution
    execute_order(order)
    
    return jsonify({"orderId": order_id, "status": order["status"]}), 201

@app.route('/api/v1/orders/<order_id>', methods=['GET'])
def get_order_status(order_id):
    order = store.get_order(order_id)
    if not order:
        return jsonify({"error": "Order not found"}), 404
    return jsonify(order)

@app.route('/api/v1/trades', methods=['GET'])
def get_trades():
    return jsonify(store.get_trades())

@app.route('/api/v1/portfolio', methods=['GET'])
def get_portfolio():
    return jsonify(store.get_portfolio())

if __name__ == '__main__':
    app.run(debug=True, port=5000)
