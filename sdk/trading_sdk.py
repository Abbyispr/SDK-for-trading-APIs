import requests
from .exceptions import RemoteServiceError, RequestValidationError

class TradingSDK:
    """
    Wrapper SDK around the Trading API platform.
    """
    def __init__(self, api_key="sk_live_bajaj_api_2026", base_url="http://127.0.0.1:5001/api/v1"):
        self.api_key = api_key
        self.base_url = base_url

    def _get_headers(self):
        return {
            "X-API-KEY": self.api_key,
            "Content-Type": "application/json"
        }

    def _handle_response(self, response):
        if response.status_code == 401:
            raise RemoteServiceError("Unauthorized: Invalid API Key", 401)
        if response.status_code >= 400:
            try:
                err_data = response.json()
                msg = err_data.get("error", response.text)
            except:
                msg = response.text
            raise RemoteServiceError(msg, response.status_code)
        return response.json()

    def get_instruments(self):
        """Fetch list of tradable instruments"""
        url = f"{self.base_url}/instruments"
        resp = requests.get(url, headers=self._get_headers())
        return self._handle_response(resp)

    def place_order(self, symbol, order_type, order_style, quantity, price=None):
        """
        Place a new order.
        order_type: BUY / SELL
        order_style: MARKET / LIMIT
        """
        if quantity <= 0:
            raise RequestValidationError("Quantity must be > 0")
        if order_style == "LIMIT" and price is None:
            raise RequestValidationError("Price is mandatory for LIMIT orders")

        url = f"{self.base_url}/orders"
        payload = {
            "symbol": symbol,
            "type": order_type,
            "style": order_style,
            "quantity": quantity,
            "price": price
        }
        resp = requests.post(url, json=payload, headers=self._get_headers())
        return self._handle_response(resp)

    def get_order_status(self, order_id):
        """Fetch status of a specific order"""
        url = f"{self.base_url}/orders/{order_id}"
        resp = requests.get(url, headers=self._get_headers())
        return self._handle_response(resp)

    def get_trades(self):
        """Fetch list of executed trades"""
        url = f"{self.base_url}/trades"
        resp = requests.get(url, headers=self._get_headers())
        return self._handle_response(resp)

    def get_portfolio(self):
        """Fetch current portfolio holdings"""
        url = f"{self.base_url}/portfolio"
        resp = requests.get(url, headers=self._get_headers())
        return self._handle_response(resp)
