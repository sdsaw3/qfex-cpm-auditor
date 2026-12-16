import unittest
from qfex_cpm_audit import calc_cpm


class TestQfexCpmAudit(unittest.TestCase):
    def test_simple_round(self):
        res = calc_cpm([
            {"symbol": "US500-USD", "side": "BUY", "price": 5000.0, "qty": 1.0, "fee_usd": 0.0},
            {"symbol": "US500-USD", "side": "SELL", "price": 4999.5, "qty": 1.0, "fee_usd": 0.1},
        ])
        tot = res["total"]
        self.assertEqual(tot["rounds"], 1)
        self.assertAlmostEqual(tot["volume_usd"], 9999.5, places=2)
        self.assertAlmostEqual(tot["price_cpm"], 50.0, places=1)
        self.assertAlmostEqual(tot["fee_cpm"], 10.0, places=1)

    def test_position_flip_splits_cleanly(self):
        res = calc_cpm([
            {"symbol": "US100-USD", "side": "BUY", "price": 20000.0, "qty": 1.0, "fee_usd": 0.0},
            {"symbol": "US100-USD", "side": "SELL", "price": 20000.0, "qty": 2.0, "fee_usd": 2.0},
            {"symbol": "US100-USD", "side": "BUY", "price": 20000.0, "qty": 1.0, "fee_usd": 0.0},
        ])
        self.assertEqual(res["total"]["rounds"], 2)
        self.assertAlmostEqual(res["total"]["volume_usd"], 80000.0, places=2)
        self.assertAlmostEqual(res["total"]["fee_cpm"], 25.0, places=2)

    def test_open_only_returns_none_cpm(self):
        res = calc_cpm([
            {"symbol": "GOLD-USD", "side": "BUY", "price": 2650.0, "qty": 1.0, "fee_usd": 0.0},
        ])
        self.assertEqual(res["total"]["rounds"], 0)
        self.assertIsNone(res["total"]["price_cpm"])

    def test_invalid_side_raises(self):
        with self.assertRaises(ValueError):
            calc_cpm([{"symbol": "US500-USD", "side": "LONG", "price": 5000.0, "qty": 1.0}])


if __name__ == "__main__":
    unittest.main()
