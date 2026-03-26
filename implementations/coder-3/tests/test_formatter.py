"""Tests for formatter module."""

import unittest
from decimal import Decimal

from expense_tracker.formatter import (
    format_add_success,
    format_empty,
    format_error,
    format_expense_list,
    format_monthly_summary,
    format_remove_success,
)
from expense_tracker.models import ExpenseRecord, MonthlySummaryRecord


def _make_record(id: int, description: str, amount: str, date: str) -> ExpenseRecord:
    return ExpenseRecord(id=id, description=description, amount=Decimal(amount), date=date)


def _make_summary(year: int, month: int, label: str, total: str) -> MonthlySummaryRecord:
    return MonthlySummaryRecord(year=year, month=month, month_label=label, total=Decimal(total))


class TestFormatter(unittest.TestCase):

    def test_format_expense_list_empty_list(self):
        result = format_expense_list([])
        self.assertEqual(result, "No expenses recorded.")

    def test_format_expense_list_single_item(self):
        records = [_make_record(1, "Coffee", "3.50", "2026-01-01")]
        result = format_expense_list(records)
        self.assertIn("ID", result)
        self.assertIn("Date", result)
        self.assertIn("Description", result)
        self.assertIn("Amount", result)
        self.assertIn("Coffee", result)
        self.assertIn("3.50", result)
        self.assertIn("2026-01-01", result)

    def test_format_expense_list_multiple_items(self):
        records = [
            _make_record(1, "Coffee", "3.50", "2026-01-01"),
            _make_record(2, "Lunch", "12.00", "2026-01-02"),
        ]
        result = format_expense_list(records)
        lines = result.split("\n")
        # Header + 2 data rows
        self.assertEqual(len(lines), 3)
        self.assertIn("Coffee", result)
        self.assertIn("Lunch", result)

    def test_format_monthly_summary_empty_list(self):
        result = format_monthly_summary([])
        self.assertEqual(result, "No expense data to summarize.")

    def test_format_monthly_summary_multiple_items(self):
        summaries = [
            _make_summary(2026, 1, "January", "45.75"),
            _make_summary(2026, 2, "February", "120.00"),
        ]
        result = format_monthly_summary(summaries)
        self.assertIn("January", result)
        self.assertIn("February", result)
        self.assertIn("45.75", result)
        self.assertIn("120.00", result)
        self.assertIn("2026", result)

    def test_format_add_success(self):
        result = format_add_success(42)
        self.assertEqual(result, "Expense added successfully (ID: 42)")

    def test_format_remove_success(self):
        result = format_remove_success(7)
        self.assertEqual(result, "Expense 7 removed successfully.")

    def test_format_error(self):
        result = format_error("something went wrong")
        self.assertEqual(result, "Error: something went wrong")

    def test_format_empty(self):
        result = format_empty("No data here.")
        self.assertEqual(result, "No data here.")


if __name__ == "__main__":
    unittest.main()
