"""Tests for parser module."""

import unittest
from decimal import Decimal

from expense_tracker.models import (
    AddArguments,
    HelpArguments,
    ListArguments,
    ParseError,
    RemoveArguments,
    SummaryArguments,
)
from expense_tracker.parser import parse_argv


class TestParser(unittest.TestCase):

    def test_add_valid(self):
        result = parse_argv(["add", "Coffee", "3.50"])
        self.assertEqual(result.command_name, "add")
        self.assertIsInstance(result.arguments, AddArguments)
        self.assertEqual(result.arguments.description, "Coffee")
        self.assertEqual(result.arguments.amount, Decimal("3.50"))

    def test_add_missing_args(self):
        result = parse_argv(["add"])
        self.assertIsInstance(result, ParseError)
        self.assertIn("Usage:", result.message)

    def test_add_invalid_amount(self):
        result = parse_argv(["add", "Coffee", "notanumber"])
        self.assertIsInstance(result, ParseError)
        self.assertIn("must be a number", result.message)

    def test_add_negative_amount(self):
        result = parse_argv(["add", "Coffee", "-5.00"])
        self.assertIsInstance(result, ParseError)
        self.assertIn("greater than zero", result.message)

    def test_add_empty_description(self):
        result = parse_argv(["add", "   ", "5.00"])
        self.assertIsInstance(result, ParseError)
        self.assertIn("description must not be empty", result.message)

    def test_remove_valid(self):
        result = parse_argv(["remove", "3"])
        self.assertEqual(result.command_name, "remove")
        self.assertIsInstance(result.arguments, RemoveArguments)
        self.assertEqual(result.arguments.expense_id, 3)

    def test_remove_missing_args(self):
        result = parse_argv(["remove"])
        self.assertIsInstance(result, ParseError)
        self.assertIn("Usage:", result.message)

    def test_remove_invalid_id(self):
        result = parse_argv(["remove", "abc"])
        self.assertIsInstance(result, ParseError)
        self.assertIn("positive integer", result.message)

    def test_list_valid(self):
        result = parse_argv(["list"])
        self.assertEqual(result.command_name, "list")
        self.assertIsInstance(result.arguments, ListArguments)

    def test_summary_valid(self):
        result = parse_argv(["summary"])
        self.assertEqual(result.command_name, "summary")
        self.assertIsInstance(result.arguments, SummaryArguments)

    def test_help_valid(self):
        result = parse_argv(["help"])
        self.assertEqual(result.command_name, "help")
        self.assertIsInstance(result.arguments, HelpArguments)

    def test_unknown_command(self):
        result = parse_argv(["foobar"])
        self.assertIsInstance(result, ParseError)
        self.assertIn("unknown command 'foobar'", result.message)
        self.assertIn("Run 'expense-tracker help'", result.message)


if __name__ == "__main__":
    unittest.main()
