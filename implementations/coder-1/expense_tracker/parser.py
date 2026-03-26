"""Token-to-structure conversion."""
from __future__ import annotations

from expense_tracker.algorithms import parse_amount
from expense_tracker.models import (
    AddArguments,
    HelpArguments,
    ListArguments,
    ParsedCommand,
    ParseError,
    RemoveArguments,
    SummaryArguments,
)

_AMOUNT_NONNUMERIC = "amount must be a number (e.g., 9.99 or 10)."
_AMOUNT_NONPOSITIVE = "amount must be greater than zero."
_DESCRIPTION_EMPTY = "description must not be empty."
_ID_INVALID = "ID must be a positive integer."
_UNKNOWN_CMD = "unknown command '{command}'. Run 'expense-tracker help' for usage."


def parse_argv(argv: list) -> ParsedCommand | ParseError:
    """Map token list to typed structure."""
    if not argv:
        return ParsedCommand(command_name="help", arguments=HelpArguments())

    cmd = argv[0]

    if cmd in ("help", "--help", "-h"):
        return ParsedCommand(command_name="help", arguments=HelpArguments())

    if cmd == "list":
        return ParsedCommand(command_name="list", arguments=ListArguments())

    if cmd == "summary":
        return ParsedCommand(command_name="summary", arguments=SummaryArguments())

    if cmd == "add":
        return _parse_add(argv[1:])

    if cmd == "remove":
        return _parse_remove(argv[1:])

    return ParseError(_UNKNOWN_CMD.format(command=cmd))


def _parse_add(args: list) -> ParsedCommand | ParseError:
    """Build add structure from tokens."""
    if len(args) < 2:
        return ParseError("Usage: expense-tracker add <description> <amount>")

    description = args[0].strip()
    if not description:
        return ParseError(_DESCRIPTION_EMPTY)

    raw_amount = args[1]
    result = parse_amount(raw_amount)
    if isinstance(result, ParseError):
        return result

    return ParsedCommand(command_name="add", arguments=AddArguments(description=description, amount=result))


def _parse_remove(args: list) -> ParsedCommand | ParseError:
    """Build removal structure from tokens."""
    if not args:
        return ParseError("Usage: expense-tracker remove <id>")

    raw_id = args[0].strip()
    try:
        expense_id = int(raw_id)
        if expense_id <= 0:
            raise ValueError
    except (ValueError, TypeError):
        return ParseError(_ID_INVALID)

    return ParsedCommand(command_name="remove", arguments=RemoveArguments(expense_id=expense_id))
