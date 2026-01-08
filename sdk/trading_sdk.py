import requests
from .exceptions import APIError, ValidationError

class TradingSDK:
    def __init__(self, base_url="http://localhost:5000/api/v1"):
        self.base_url = base_url

    def _handle_response(self, response):
        if response.status_code >= 400:
            try:
                msg = response.json().get("error", response.text)
            except:
                msg = response.text
            raise APIError(msg, response.status_code)
        return response.json()

    def get_instruments(self):
        """Fetch list of tradable instruments"""
        url = f"{self.base_url}/instruments"
        response = requests.get(url)
        return self._handle_response(response)

    def place_order(self, symbol, side, style, quantity, price=None):
        """
        Place a new order.
        side: BUY / SELL
        style: MARKET / LIMIT
        """
        if quantity <= 0:
            raise ValidationError("Quantity must be greater than 0")
        if style == "LIMIT" and price is None:
            raise ValidationError("Price is mandatory for LIMIT orders")

        url = f"{self.base_url}/orders"
        payload = {
            "symbol": symbol,
            "type": side,
            "style": style,
            "quantity": quantity,
            "price": price
        }
        response = requests.post(url, json=payload)
        return self._handle_response(response)

    def get_order_status(self, order_id):
        """Fetch status of a specific order"""
        url = f"{self.base_url}/orders/{order_id}"
        response = requests.get(url)
        return self._handle_response(response)

    def get_trades(self):
        """Fetch list of executed trades"""
        url = f"{self.base_url}/trades"
        response = requests.get(url)
        return self._handle_response(response)

    def get_portfolio(self):
        """Fetch current portfolio holdings"""
        url = f"{self.base_url}/portfolio"
        response = requests.get(url)
        return self._handle_response(response)
