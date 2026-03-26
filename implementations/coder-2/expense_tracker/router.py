"""Command dispatch and routing."""

from __future__ import annotations

import sys

from expense_tracker.formatter import format_error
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


def route(command: ParsedCommand) -> None:
    """Dispatch to appropriate handler."""
    storage = Storage()
    args = command.arguments

    if isinstance(args, HelpArguments):
        print(HELP_TEXT)
        sys.exit(0)

    if isinstance(args, ListArguments):
        message, success = handle_list(args, storage)
        if success:
            print(message)
            sys.exit(0)
        else:
            print(message, file=sys.stderr)
            sys.exit(1)

    if isinstance(args, SummaryArguments):
        message, success = handle_summary(args, storage)
        if success:
            print(message)
            sys.exit(0)
        else:
            print(message, file=sys.stderr)
            sys.exit(1)

    if isinstance(args, AddArguments):
        message, success = handle_add(args, storage)
        if success:
            print(message)
            sys.exit(0)
        else:
            print(message, file=sys.stderr)
            sys.exit(1)

    if isinstance(args, RemoveArguments):
        message, success = handle_remove(args, storage)
        if success:
            print(message)
            sys.exit(0)
        else:
            print(message, file=sys.stderr)
            sys.exit(1)

    assert False, f"Unhandled command arguments type: {type(args)}"
