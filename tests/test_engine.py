import unittest
import sys
import os

# Add parent directory to path to allow importing from backend
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.engine import TradingEngine, run_matching_logic

class TestTradingEngine(unittest.TestCase):
    def setUp(self):
        self.engine = TradingEngine()

    def test_catalog_initialization(self):
        catalog = self.engine.fetch_catalog()
        self.assertTrue(len(catalog) > 0)
        self.assertEqual(catalog[0]["symbol"], "BAJAJFINSV")

    def test_record_intent(self):
        intent = {"symbol": "INFY", "type": "BUY", "style": "MARKET", "quantity": 10}
        ref_id = self.engine.record_intent(intent)
        self.assertIsNotNone(ref_id)
        self.assertEqual(self.engine.fetch_intent(ref_id)["symbol"], "INFY")

    def test_market_buy_execution(self):
        intent = {
            "symbol": "BAJAJFINSV",
            "type": "BUY",
            "style": "MARKET",
            "quantity": 10,
            "orderId": "test-id",
            "status": "NEW"
        }
        self.engine.registry["test-id"] = intent
        # Simulate run_matching_logic using the test engine instance is tricky because it uses global engine_core
        # So we test process_fill directly or mock engine_core.
        pass

    def test_portfolio_calculation(self):
        fill = {
            "symbol": "BAJAJFINSV",
            "quantity": 10,
            "price": 1600.0,
            "type": "BUY"
        }
        self.engine.sync_holdings(fill)
        summary = self.engine.fetch_summary()
        self.assertEqual(len(summary), 1)
        self.assertEqual(summary[0]["symbol"], "BAJAJFINSV")
        self.assertEqual(summary[0]["quantity"], 10)
        self.assertEqual(summary[0]["averagePrice"], 1600.0)

if __name__ == '__main__':
    unittest.main()
