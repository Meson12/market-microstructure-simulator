import unittest
from order_book import OrderBook


class OrderBookTests(unittest.TestCase):
    def test_best_quotes_and_mid(self):
        b = OrderBook()
        b.submit_limit(1, "buy", 99, 10)
        b.submit_limit(2, "sell", 101, 10)
        self.assertEqual(b.mid_price, 100)

    def test_price_time_priority(self):
        b = OrderBook()
        b.submit_limit(1, "sell", 101, 3)
        b.submit_limit(2, "sell", 101, 4)
        result = b.submit_market("buy", 5)
        self.assertEqual([x["maker_order_id"] for x in result["fills"]], [1, 2])
        self.assertEqual([x["quantity"] for x in result["fills"]], [3, 2])

    def test_crossing_limit_order(self):
        b = OrderBook()
        b.submit_limit(1, "sell", 100, 5)
        fills = b.submit_limit(2, "buy", 101, 2)
        self.assertEqual(fills[0]["price"], 100)
        self.assertEqual(b.best_ask, 100)

    def test_cancel(self):
        b = OrderBook()
        b.submit_limit(1, "buy", 99, 10)
        self.assertTrue(b.cancel(1))
        self.assertIsNone(b.best_bid)
        self.assertFalse(b.cancel(1))

    def test_market_order_reports_unfilled(self):
        b = OrderBook()
        out = b.submit_market("buy", 10)
        self.assertEqual(out["unfilled_quantity"], 10)


if __name__ == "__main__":
    unittest.main()
