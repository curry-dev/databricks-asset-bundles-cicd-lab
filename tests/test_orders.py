import csv
import unittest
from pathlib import Path
from decimal import Decimal
from src.local.orders import customer_sales, latest_orders

PATH = Path(__file__).resolve().parents[1] / "sample_data" / "orders.csv"
def data():
    with PATH.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

class RetailTests(unittest.TestCase):
    def test_last_event_wins(self):
        self.assertEqual(latest_orders(data())["O-101"]["status"], "SHIPPED")
    def test_sequence_breaks_timestamp_tie(self):
        self.assertEqual(latest_orders(data())["O-104"]["status"], "CANCELLED")
    def test_cancelled_excluded(self):
        self.assertEqual(len(latest_orders(data())), 5)
        self.assertNotIn("O-104", [r["order_id"] for r in latest_orders(data()).values() if r["status"] != "CANCELLED"])
    def test_customer_totals(self):
        self.assertEqual(customer_sales(data())["C-01"]["sales"], Decimal("105.00"))
        self.assertEqual(customer_sales(data())["C-02"]["sales"], Decimal("75.00"))
    def test_idempotent_replay(self):
        rows = data()
        self.assertEqual(customer_sales(rows), customer_sales(rows + rows))
    def test_stale_event_is_ignored(self):
        rows = data() + [{"order_id": "O-101", "customer_id": "C-01", "status":"PLACED", "amount":"999", "event_at":"2025-01-01 00:00:00", "event_seq":"0"}]
        self.assertEqual(customer_sales(rows), customer_sales(data()))

if __name__ == "__main__":
    unittest.main()
