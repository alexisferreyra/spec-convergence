"""Tests for storage module."""

import json
import os
import tempfile
import unittest
from decimal import Decimal

from expense_tracker.models import ExpenseRecord, StorageConfig, StorageError
from expense_tracker.storage import Storage


def _make_storage(tmpdir: str) -> Storage:
    config = StorageConfig(storage_dir=tmpdir, filename="expenses.json")
    return Storage(config=config)


def _make_record(rid: int, amount: str = "10.00") -> ExpenseRecord:
    return ExpenseRecord(id=rid, description="test item", amount=Decimal(amount), date="2026-01-01")


class TestStorage(unittest.TestCase):

    def setUp(self):
        self._tmpdir = tempfile.mkdtemp()

    def tearDown(self):
        import shutil
        shutil.rmtree(self._tmpdir, ignore_errors=True)

    def test_load_missing_file(self):
        storage = _make_storage(self._tmpdir)
        result = storage.load()
        self.assertIsInstance(result, tuple)
        records, last_id = result
        self.assertEqual(records, [])
        self.assertEqual(last_id, 0)

    def test_load_corrupt_json(self):
        storage = _make_storage(self._tmpdir)
        path = os.path.join(self._tmpdir, "expenses.json")
        with open(path, "w") as f:
            f.write("NOT VALID JSON {{{{")
        result = storage.load()
        self.assertIsInstance(result, StorageError)
        self.assertIn("storage file contains invalid data:", result.message)

    def test_round_trip(self):
        storage = _make_storage(self._tmpdir)
        records = [_make_record(1, "12.50"), _make_record(2, "7.25")]
        storage.save(records, 2)
        loaded = storage.load()
        self.assertIsInstance(loaded, tuple)
        loaded_records, last_id = loaded
        self.assertEqual(last_id, 2)
        self.assertEqual(len(loaded_records), 2)
        self.assertEqual(loaded_records[0].id, 1)
        self.assertEqual(loaded_records[0].amount, Decimal("12.50"))
        self.assertEqual(loaded_records[1].id, 2)
        self.assertEqual(loaded_records[1].amount, Decimal("7.25"))

    def test_atomic_write(self):
        storage = _make_storage(self._tmpdir)
        records = [_make_record(1)]
        storage.save(records, 1)
        path = os.path.join(self._tmpdir, "expenses.json")
        self.assertTrue(os.path.exists(path))
        # Check no temp files remain
        remaining = os.listdir(self._tmpdir)
        tmp_files = [f for f in remaining if f.endswith(".tmp")]
        self.assertEqual(tmp_files, [])
        # Verify JSON content
        with open(path) as f:
            data = json.load(f)
        self.assertIn("last_id", data)
        self.assertIn("expenses", data)
        self.assertEqual(data["last_id"], 1)


if __name__ == "__main__":
    unittest.main()
