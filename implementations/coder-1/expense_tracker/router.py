"""Command dispatch layer."""
from __future__ import annotations

import sys

from expense_tracker.handlers import handle_add, handle_list, handle_remove, handle_summary
from expense_tracker.models import (
    AddArguments,
    HelpArguments,
    ListArguments,
    ParsedCommand,
    RemoveArguments,
    SummaryArguments,
)
from expense_tracker.storage import Storage

HELP_TEXT = """\
Usage: expense-tracker <command> [arguments]

Commands:
  add <description> <amount>   Add a new expense
  list                         List all expenses
  remove <id>                  Remove an expense by ID
  summary                      Show monthly expense summary
  help                         Show this help message"""


def route(command: ParsedCommand, storage: Storage) -> None:
    """Dispatch typed structure to handler."""
    args = command.arguments

    if isinstance(args, HelpArguments):
        print(HELP_TEXT)
        return

    if isinstance(args, AddArguments):
        handle_add(args, storage)
        return

    if isinstance(args, RemoveArguments):
        handle_remove(args, storage)
        return

    if isinstance(args, ListArguments):
        handle_list(args, storage)
        return

    if isinstance(args, SummaryArguments):
        handle_summary(args, storage)
        return

    assert False, f"Unhandled argument type: {type(args)}"
