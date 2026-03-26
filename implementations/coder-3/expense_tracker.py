"""CLI entry point for the expense tracker application."""

from __future__ import annotations

import os
import sys

from expense_tracker.formatter import format_error
from expense_tracker.models import ParseError, StorageConfig
from expense_tracker.parser import parse_argv
from expense_tracker.router import route
from expense_tracker.storage import Storage


def _resolve_storage_dir() -> str:
    if sys.platform == "win32":
        appdata = os.environ.get("APPDATA")
        if appdata:
            return os.path.join(appdata, "expense-tracker")
        return os.path.join(os.getcwd(), ".expense-tracker")
    home = os.environ.get("HOME")
    if home:
        return os.path.join(home, ".expense-tracker")
    return os.path.join(os.getcwd(), ".expense-tracker")


def main() -> None:
    argv = sys.argv[1:]
    result = parse_argv(argv)

    if isinstance(result, ParseError):
        msg = result.message
        if msg.startswith("Usage:"):
            print(msg, file=sys.stderr)
        else:
            print(format_error(msg), file=sys.stderr)
        sys.exit(1)

    storage_dir = _resolve_storage_dir()
    config = StorageConfig(storage_dir=storage_dir, filename="expenses.json")
    storage = Storage(config)

    route(result, storage)


if __name__ == "__main__":
    main()
