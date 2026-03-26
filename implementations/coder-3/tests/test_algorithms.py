"""Tests for algorithms module."""

import unittest
from decimal import Decimal

from expense_tracker.algorithms import (
    compute_monthly_summary,
    generate_next_id,
    parse_amount,
)
from expense_tracker.models import ExpenseRecord, ParseError


def _make_record(id: int, amount: str, date: str) -> ExpenseRecord:
    return ExpenseRecord(id=id, description="test", amount=Decimal(amount), date=date)


class TestAlgorithms(unittest.TestCase):

    # generate_next_id tests

    def test_generate_next_id_empty_store(self):
        result = generate_next_id([], 0)
        self.assertEqual(result, 1)

    def test_generate_next_id_existing_records(self):
        records = [_make_record(1, "1.00", "2026-01-01"), _make_record(3, "2.00", "2026-01-02")]
        result = generate_next_id(records, 3)
        self.assertEqual(result, 4)

    def test_generate_next_id_monotonic_increment(self):
        # last_id higher than any record id — should use last_id
        records = [_make_record(1, "1.00", "2026-01-01")]
        result = generate_next_id(records, 5)
        self.assertEqual(result, 6)

    # parse_amount tests

    def test_parse_amount_valid(self):
        result = parse_amount("9.99")
        self.assertEqual(result, Decimal("9.99"))

    def test_parse_amount_invalid_amount(self):
        result = parse_amount("abc")
        self.assertIsInstance(result, ParseError)
        self.assertIn("must be a number", result.message)

    def test_parse_amount_negative_amount(self):
        result = parse_amount("-5.00")
        self.assertIsInstance(result, ParseError)
        self.assertIn("greater than zero", result.message)

    def test_parse_amount_zero_amount(self):
        result = parse_amount("0.00")
        self.assertIsInstance(result, ParseError)
        self.assertIn("greater than zero", result.message)

    def test_parse_amount_missing_args(self):
        result = parse_amount("")
        self.assertIsInstance(result, ParseError)
        self.assertIn("must be a number", result.message)

    # compute_monthly_summary tests

    def test_compute_monthly_summary_empty_list(self):
        result = compute_monthly_summary([])
        self.assertEqual(result, [])

    def test_compute_monthly_summary_single_item(self):
        records = [_make_record(1, "10.00", "2026-01-15")]
        result = compute_monthly_summary(records)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].year, 2026)
        self.assertEqual(result[0].month, 1)
        self.assertEqual(result[0].month_label, "January")
        self.assertEqual(result[0].total, Decimal("10.00"))

    def test_compute_monthly_summary_multiple_items(self):
        records = [
            _make_record(1, "10.00", "2026-01-01"),
            _make_record(2, "20.00", "2026-01-15"),
            _make_record(3, "30.00", "2026-02-01"),
        ]
        result = compute_monthly_summary(records)
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0].total, Decimal("30.00"))
        self.assertEqual(result[1].total, Decimal("30.00"))
        self.assertEqual(result[0].month, 1)
        self.assertEqual(result[1].month, 2)

    def test_compute_monthly_summary_monthly_filter(self):
        # Only records from one specific month
        records = [
            _make_record(1, "5.00", "2026-03-01"),
            _make_record(2, "7.50", "2026-03-20"),
        ]
        result = compute_monthly_summary(records)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].month, 3)
        self.assertEqual(result[0].total, Decimal("12.50"))
        self.assertEqual(result[0].month_label, "March")


if __name__ == "__main__":
    unittest.main()
