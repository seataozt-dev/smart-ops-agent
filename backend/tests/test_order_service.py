"""注文検索の境界条件を検証"""
import tempfile
import unittest
from pathlib import Path

from backend.scripts.init_db import initialize
from backend.services.order_service import find_order


class OrderServiceTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.database = Path(self.directory.name) / "orders.db"
        initialize(self.database)

    def test_normalizes_input_and_reads_real_record(self):
        result = find_order(" ord-003 ", self.database)
        self.assertEqual(result["order_id"], "ORD-003")
        self.assertEqual(result["quantity"], 30)
        self.assertEqual(result["available_stock"], 8)

    def test_missing_order(self):
        self.assertIsNone(find_order("ORD-999", self.database))

    def test_rejects_invalid_ids(self):
        for value in ["", "ORD-1", "ORD-001' OR 1=1 --", "ORD-001/extra"]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                find_order(value, self.database)

    def test_query_does_not_modify_database(self):
        before = self.database.read_bytes()
        find_order("ORD-001", self.database)
        self.assertEqual(before, self.database.read_bytes())

    def test_initialization_preserves_existing_database(self):
        with self.assertRaises(FileExistsError):
            initialize(self.database)


if __name__ == "__main__":
    unittest.main()
