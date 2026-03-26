"""Tests for id_generator module."""
import unittest
from decimal import Decimal

from expense_tracker.id_generator import next_id
from expense_tracker.models import ExpenseRecord


def _make_record(expense_id: int) -> ExpenseRecord:
    return ExpenseRecord(id=expense_id, description="x", amount=Decimal("1.00"), date="2026-01-01")


class TestIDGenerator(unittest.TestCase):

    def test_empty_store(self):
        result = next_id([], 0)
        self.assertEqual(result, 1)

    def test_existing_records(self):
        records = [_make_record(1), _make_record(2), _make_record(3)]
        result = next_id(records, 3)
        self.assertEqual(result, 4)

    def test_monotonic_increment(self):
        # last_id ahead of records (simulates deleted records)
        records = [_make_record(1)]
        result = next_id(records, 10)
        self.assertEqual(result, 11)


if __name__ == "__main__":
    unittest.main()
