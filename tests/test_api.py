import unittest
import json
import sys
import os

# Add parent directory to path to allow importing from backend
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.app import app

class TestTradingAPI(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True

    def test_get_instruments(self):
        resp = self.app.get('/api/v1/instruments')
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertTrue(isinstance(data, list))

    def test_place_market_order_success(self):
        payload = {
            "symbol": "BAJAJFINSV",
            "type": "BUY",
            "style": "MARKET",
            "quantity": 5
        }
        resp = self.app.post('/api/v1/orders', 
                             data=json.dumps(payload),
                             content_type='application/json')
        self.assertEqual(resp.status_code, 201)
        data = json.loads(resp.data)
        self.assertIn("orderId", data)
        self.assertEqual(data["status"], "EXECUTED")

    def test_place_order_invalid_quantity(self):
        payload = {
            "symbol": "BAJAJFINSV",
            "type": "BUY",
            "style": "MARKET",
            "quantity": 0
        }
        resp = self.app.post('/api/v1/orders', 
                             data=json.dumps(payload),
                             content_type='application/json')
        self.assertEqual(resp.status_code, 400)

    def test_place_limit_order_missing_price(self):
        payload = {
            "symbol": "BAJAJFINSV",
            "type": "BUY",
            "style": "LIMIT",
            "quantity": 5
        }
        resp = self.app.post('/api/v1/orders', 
                             data=json.dumps(payload),
                             content_type='application/json')
        self.assertEqual(resp.status_code, 400)

    def test_get_docs(self):
        resp = self.app.get('/api/v1/docs')
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertEqual(data["openapi"], "3.0.0")

if __name__ == '__main__':
    unittest.main()
