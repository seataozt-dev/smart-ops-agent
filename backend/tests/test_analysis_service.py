"""異常判定の境界テスト"""

import unittest
from datetime import date

from backend.services.analysis_service import analyze_order_data


class AnalysisServiceTests(unittest.TestCase):
    def make_order(self, **changes):
        order = {
            "order_id": "ORD-001",
            "scheduled_ship_date": "2026-11-21",
            "status": "pending",
            "quantity": 10,
            "available_stock": 10,
        }
        order.update(changes)
        return order

    def test_due_today_and_exact_stock_are_normal(self):
        result = analyze_order_data(
            self.make_order(),
            date(2026, 11, 21),
        )
        self.assertFalse(result["is_abnormal"])
        self.assertEqual(result["issues"], [])

    def test_overdue_days(self):
        result = analyze_order_data(
            self.make_order(scheduled_ship_date="2026-11-18"),
            date(2026, 11, 21),
        )
        self.assertEqual(result["overdue_days"], 3)
        self.assertEqual(result["issues"][0]["code"], "shipment_overdue")

    def test_stock_shortage(self):
        result = analyze_order_data(
            self.make_order(quantity=30, available_stock=8),
            date(2026, 11, 21),
        )
        self.assertEqual(result["shortage_quantity"], 22)
        self.assertEqual(result["issues"][0]["code"], "stock_shortage")

    def test_two_issues_can_coexist(self):
        result = analyze_order_data(
            self.make_order(
                scheduled_ship_date="2026-11-20",
                available_stock=2,
            ),
            date(2026, 11, 21),
        )
        self.assertEqual(len(result["issues"]), 2)
        self.assertEqual(result["overdue_days"], 1)
        self.assertEqual(result["shortage_quantity"], 8)

    def test_shipped_order_is_outside_current_checks(self):
        result = analyze_order_data(
            self.make_order(
                status="shipped",
                scheduled_ship_date="2026-11-01",
                available_stock=0,
            ),
            date(2026, 11, 21),
        )
        self.assertFalse(result["is_abnormal"])
        self.assertEqual(result["overdue_days"], 0)
        self.assertEqual(result["shortage_quantity"], 0)

    def test_invalid_business_data_is_rejected(self):
        for changes in [
            {"quantity": 0},
            {"available_stock": -1},
            {"status": "unknown"},
            {"scheduled_ship_date": "invalid"},
        ]:
            with self.subTest(changes=changes):
                with self.assertRaises(ValueError):
                    analyze_order_data(
                        self.make_order(**changes),
                        date(2026, 11, 21),
                    )


if __name__ == "__main__":
    unittest.main()