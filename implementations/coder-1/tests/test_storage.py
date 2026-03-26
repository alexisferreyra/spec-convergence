"""Tests for storage module."""
import json
import os
import tempfile
import unittest
from decimal import Decimal

from expense_tracker.models import ExpenseRecord, StorageConfig, StorageError
from expense_tracker.storage import Storage


def _make_config(tmpdir: str) -> StorageConfig:
    return StorageConfig(storage_dir=tmpdir, filename="expenses.json")


def _make_record(expense_id: int, desc: str = "test", amount: str = "5.00") -> ExpenseRecord:
    return ExpenseRecord(id=expense_id, description=desc, amount=Decimal(amount), date="2026-01-01")


class TestStorage(unittest.TestCase):

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        self.config = _make_config(self.tmpdir)
        self.storage = Storage(self.config)

    def test_load_missing_file(self):
        result = self.storage.load()
        self.assertIsInstance(result, tuple)
        records, last_id = result
        self.assertEqual(records, [])
        self.assertEqual(last_id, 0)

    def test_load_corrupt_json(self):
        path = self.config.storage_file
        with open(path, "w") as f:
            f.write("not valid json {{{")
        result = self.storage.load()
        self.assertIsInstance(result, StorageError)
        self.assertIn("storage file contains invalid data:", result.message)

    def test_round_trip(self):
        records = [_make_record(1, "Coffee", "3.50"), _make_record(2, "Lunch", "12.00")]
        self.storage.save(records, 2)
        loaded, last_id = self.storage.load()
        self.assertEqual(last_id, 2)
        self.assertEqual(len(loaded), 2)
        self.assertEqual(loaded[0].id, 1)
        self.assertEqual(loaded[0].description, "Coffee")
        self.assertEqual(loaded[0].amount, Decimal("3.50"))
        self.assertEqual(loaded[1].id, 2)

    def test_atomic_write(self):
        # Write initial data, then overwrite — original should not be corrupted
        records = [_make_record(1)]
        self.storage.save(records, 1)
        updated = [_make_record(1), _make_record(2)]
        self.storage.save(updated, 2)
        loaded, last_id = self.storage.load()
        self.assertEqual(last_id, 2)
        self.assertEqual(len(loaded), 2)


if __name__ == "__main__":
    unittest.main()
