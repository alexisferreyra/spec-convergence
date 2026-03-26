"""Argv token processing."""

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

_UNKNOWN_COMMAND_TEMPLATE = "unknown command '{command}'. Run 'expense-tracker help' for usage."

_ADD_USAGE = "Usage: expense-tracker add <description> <amount>"
_REMOVE_USAGE = "Usage: expense-tracker remove <id>"
_DESCRIPTION_EMPTY = "description must not be empty."
_ID_MUST_BE_POSITIVE = "ID must be a positive integer."


def parse_argv(argv: list) -> ParsedCommand | ParseError:
    """Map tokens to typed structure."""
    if not argv:
        return ParsedCommand(command_name="help", arguments=HelpArguments())

    command = argv[0]

    if command in ("help", "--help", "-h"):
        return ParsedCommand(command_name="help", arguments=HelpArguments())

    if command == "list":
        return ParsedCommand(command_name="list", arguments=ListArguments())

    if command == "summary":
        return ParsedCommand(command_name="summary", arguments=SummaryArguments())

    if command == "add":
        return _parse_add(argv[1:])

    if command == "remove":
        return _parse_remove(argv[1:])

    message = _UNKNOWN_COMMAND_TEMPLATE.format(command=command)
    return ParseError(message)


def _parse_add(args: list) -> ParsedCommand | ParseError:
    """Build add structure."""
    if len(args) < 2:
        return ParseError(_ADD_USAGE)

    description = args[0].strip()
    if not description:
        return ParseError(_DESCRIPTION_EMPTY)

    raw_amount = args[1]
    result = parse_amount(raw_amount)
    if isinstance(result, ParseError):
        return result

    return ParsedCommand(command_name="add", arguments=AddArguments(description=description, amount=result))


def _parse_remove(args: list) -> ParsedCommand | ParseError:
    """Build removal structure."""
    if not args:
        return ParseError(_REMOVE_USAGE)

    raw_id = args[0].strip()
    try:
        expense_id = int(raw_id)
        if expense_id <= 0:
            raise ValueError
    except ValueError:
        return ParseError(_ID_MUST_BE_POSITIVE)

    return ParsedCommand(command_name="remove", arguments=RemoveArguments(expense_id=expense_id))
