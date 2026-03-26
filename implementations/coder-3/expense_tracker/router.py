"""Command dispatch and routing."""

from __future__ import annotations

import sys

from expense_tracker.formatter import format_error
from expense_tracker.handlers import handle_add, handle_list, handle_remove, handle_summary
from expense_tracker.models import (
    AddArguments,
    AppError,
    HelpArguments,
    ListArguments,
    ParsedCommand,
    ParseError,
    RemoveArguments,
    StorageConfig,
    SummaryArguments,
)
from expense_tracker.storage import Storage

HELP_TEXT = """Usage: expense-tracker <command> [arguments]

Commands:
  add <description> <amount>   Add a new expense
  list                         List all expenses
  remove <id>                  Remove an expense by ID
  summary                      Show monthly expense summary
  help                         Show this help message"""


def route(command: ParsedCommand, storage: Storage) -> None:
    """Dispatch to the appropriate handler."""
    if command.command_name == "help":
        assert isinstance(command.arguments, HelpArguments)
        print(HELP_TEXT)
        return

    if command.command_name == "add":
        assert isinstance(command.arguments, AddArguments)
        handle_add(command.arguments, storage)
        return

    if command.command_name == "remove":
        assert isinstance(command.arguments, RemoveArguments)
        handle_remove(command.arguments, storage)
        return

    if command.command_name == "list":
        assert isinstance(command.arguments, ListArguments)
        handle_list(command.arguments, storage)
        return

    if command.command_name == "summary":
        assert isinstance(command.arguments, SummaryArguments)
        handle_summary(command.arguments, storage)
        return

    raise AssertionError(f"Unhandled command: {command.command_name}")
