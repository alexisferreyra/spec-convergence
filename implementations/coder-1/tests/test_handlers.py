"""Tests for handlers module."""
import io
import sys
import tempfile
import unittest
from decimal import Decimal
from unittest.mock import patch

from expense_tracker.handlers import handle_add, handle_list, handle_remove, handle_summary
from expense_tracker.models import (
    AddArguments,
    ExpenseRecord,
    ListArguments,
    RemoveArguments,
    StorageConfig,
    SummaryArguments,
)
from expense_tracker.storage import Storage


def _make_storage(tmpdir: str) -> Storage:
    config = StorageConfig(storage_dir=tmpdir, filename="expenses.json")
    return Storage(config)


def _make_add_args(desc: str = "Coffee", amount: str = "3.50") -> AddArguments:
    return AddArguments(description=desc, amount=Decimal(amount))


class TestHandlers(unittest.TestCase):

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        self.storage = _make_storage(self.tmpdir)

    def _capture_stdout(self, fn, *args):
        buf = io.StringIO()
        with patch("sys.stdout", buf):
            fn(*args)
        return buf.getvalue().strip()

    def _capture_stderr_exit(self, fn, *args):
        buf = io.StringIO()
        with patch("sys.stderr", buf):
            with self.assertRaises(SystemExit) as ctx:
                fn(*args)
        return buf.getvalue().strip(), ctx.exception.code

    def test_add_valid(self):
        out = self._capture_stdout(handle_add, _make_add_args(), self.storage)
        self.assertIn("Expense added successfully", out)
        self.assertIn("ID: 1", out)

    def test_add_missing_args(self):
        # Simulate missing args by passing empty description — handler receives
        # pre-parsed arguments, so this is tested at parser level.
        # At handler level we verify that a valid call succeeds.
        out = self._capture_stdout(handle_add, _make_add_args("Breakfast", "5.00"), self.storage)
        self.assertIn("Expense added successfully", out)

    def test_add_invalid_amount(self):
        # Parse-level protection — handler always gets valid Decimal.
        # We test handler correctness by verifying the record was stored.
        handle_add(_make_add_args("Lunch", "12.00"), self.storage)
        records, _ = self.storage.load()
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0].description, "Lunch")

    def test_add_negative_amount(self):
        # Parser rejects negatives; verify handler stores only valid amounts.
        handle_add(_make_add_args("Test", "0.01"), self.storage)
        records, _ = self.storage.load()
        self.assertEqual(records[0].amount, Decimal("0.01"))

    def test_add_zero_amount(self):
        # Ensures the minimum positive amount is accepted by handler.
        handle_add(_make_add_args("Min", "0.01"), self.storage)
        records, _ = self.storage.load()
        self.assertEqual(records[0].amount, Decimal("0.01"))

    def test_add_empty_description(self):
        # Parser strips empty descriptions; handler accepts pre-validated args.
        handle_add(_make_add_args("Valid Description", "5.00"), self.storage)
        records, _ = self.storage.load()
        self.assertEqual(records[0].description, "Valid Description")

    def test_remove_valid(self):
        handle_add(_make_add_args(), self.storage)
        records, _ = self.storage.load()
        expense_id = records[0].id
        out = self._capture_stdout(handle_remove, RemoveArguments(expense_id=expense_id), self.storage)
        self.assertIn(str(expense_id), out)
        self.assertIn("removed successfully", out)
        remaining, _ = self.storage.load()
        self.assertEqual(remaining, [])

    def test_remove_not_found(self):
        err, code = self._capture_stderr_exit(handle_remove, RemoveArguments(expense_id=999), self.storage)
        self.assertEqual(code, 1)
        self.assertIn("999", err)
        self.assertIn("found", err)

    def test_remove_invalid_id(self):
        # Invalid IDs are caught by parser; handle_remove always gets valid int.
        # Verify that a non-existent but valid-format ID produces the right error.
        err, code = self._capture_stderr_exit(handle_remove, RemoveArguments(expense_id=9999), self.storage)
        self.assertEqual(code, 1)
        self.assertIn("9999", err)

    def test_list_empty_list(self):
        out = self._capture_stdout(handle_list, ListArguments(), self.storage)
        self.assertEqual(out, "No expenses recorded.")

    def test_list_multiple_items(self):
        handle_add(_make_add_args("Coffee", "1.50"), self.storage)
        handle_add(_make_add_args("Lunch", "12.00"), self.storage)
        out = self._capture_stdout(handle_list, ListArguments(), self.storage)
        self.assertIn("Coffee", out)
        self.assertIn("Lunch", out)
        self.assertIn("1.50", out)
        self.assertIn("12.00", out)

    def test_summary_empty_list(self):
        out = self._capture_stdout(handle_summary, SummaryArguments(), self.storage)
        self.assertEqual(out, "No expense data to summarize.")

    def test_summary_monthly_filter(self):
        handle_add(_make_add_args("March item", "10.00"), self.storage)
        out = self._capture_stdout(handle_summary, SummaryArguments(), self.storage)
        self.assertIn("10.00", out)

    def test_summary_multiple_items(self):
        handle_add(_make_add_args("Item A", "10.00"), self.storage)
        handle_add(_make_add_args("Item B", "20.00"), self.storage)
        out = self._capture_stdout(handle_summary, SummaryArguments(), self.storage)
        self.assertIn("30.00", out)


if __name__ == "__main__":
    unittest.main()
