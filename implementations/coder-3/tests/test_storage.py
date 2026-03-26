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


def _make_record(id: int, description: str = "Test", amount: str = "5.00", date: str = "2026-01-01") -> ExpenseRecord:
    return ExpenseRecord(id=id, description=description, amount=Decimal(amount), date=date)


class TestStorage(unittest.TestCase):

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()

    def tearDown(self):
        import shutil
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def test_load_missing_file(self):
        config = _make_config(self.tmpdir)
        storage = Storage(config)
        records, last_id = storage.load()
        self.assertEqual(records, [])
        self.assertEqual(last_id, 0)

    def test_load_corrupt_json(self):
        config = _make_config(self.tmpdir)
        path = config.storage_file
        with open(path, "w") as f:
            f.write("{not valid json{{")
        storage = Storage(config)
        with self.assertRaises(StorageError) as ctx:
            storage.load()
        self.assertIn("storage file contains invalid data:", ctx.exception.message)

    def test_round_trip(self):
        config = _make_config(self.tmpdir)
        storage = Storage(config)

        records = [
            _make_record(1, "Coffee", "3.50", "2026-01-01"),
            _make_record(2, "Lunch", "12.00", "2026-01-02"),
        ]
        storage.save(records, 2)

        loaded_records, loaded_last_id = storage.load()
        self.assertEqual(loaded_last_id, 2)
        self.assertEqual(len(loaded_records), 2)
        self.assertEqual(loaded_records[0].id, 1)
        self.assertEqual(loaded_records[0].description, "Coffee")
        self.assertEqual(loaded_records[0].amount, Decimal("3.50"))
        self.assertEqual(loaded_records[1].id, 2)
        self.assertEqual(loaded_records[1].description, "Lunch")

    def test_atomic_write(self):
        config = _make_config(self.tmpdir)
        storage = Storage(config)

        # Write initial data
        records = [_make_record(1, "First", "1.00", "2026-01-01")]
        storage.save(records, 1)

        # Verify the target file exists and has correct content
        path = config.storage_file
        self.assertTrue(os.path.exists(path))

        with open(path, "r") as f:
            data = json.load(f)
        self.assertEqual(data["last_id"], 1)
        self.assertEqual(len(data["expenses"]), 1)

        # Overwrite with new data
        records2 = [_make_record(1, "First", "1.00", "2026-01-01"), _make_record(2, "Second", "2.00", "2026-01-02")]
        storage.save(records2, 2)

        loaded, last_id = storage.load()
        self.assertEqual(last_id, 2)
        self.assertEqual(len(loaded), 2)


if __name__ == "__main__":
    unittest.main()
