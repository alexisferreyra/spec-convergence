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

_MSG_AMOUNT_NOT_NUMBER = "amount must be a number (e.g., 9.99 or 10)."
_MSG_AMOUNT_POSITIVE = "amount must be greater than zero."
_MSG_DESCRIPTION_EMPTY = "description must not be empty."
_MSG_ID_INVALID = "ID must be a positive integer."
_MSG_UNKNOWN_CMD = "unknown command '{command}'. Run 'expense-tracker help' for usage."


def parse_argv(argv: list) -> ParsedCommand | ParseError:
    """Dispatch tokens by subtype."""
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

    return ParseError(_MSG_UNKNOWN_CMD.format(command=cmd))


def _parse_add(args: list) -> ParsedCommand | ParseError:
    """Build add subtype."""
    if len(args) < 2:
        return ParseError("Usage: expense-tracker add <description> <amount>")

    description = args[0].strip()
    if not description:
        return ParseError(_MSG_DESCRIPTION_EMPTY)

    raw_amount = args[1]
    result = parse_amount(raw_amount)
    if isinstance(result, ParseError):
        return result

    return ParsedCommand(command_name="add", arguments=AddArguments(description=description, amount=result))


def _parse_remove(args: list) -> ParsedCommand | ParseError:
    """Build remove subtype."""
    if not args:
        return ParseError("Usage: expense-tracker remove <id>")

    raw_id = args[0].strip()
    try:
        expense_id = int(raw_id)
    except ValueError:
        return ParseError(_MSG_ID_INVALID)

    if expense_id <= 0:
        return ParseError(_MSG_ID_INVALID)

    return ParsedCommand(command_name="remove", arguments=RemoveArguments(expense_id=expense_id))
