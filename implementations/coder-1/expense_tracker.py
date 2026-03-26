"""CLI entry point."""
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
        base = os.environ.get("APPDATA", "")
        if base:
            return os.path.join(base, "expense-tracker")
    else:
        home = os.environ.get("HOME", "")
        if home:
            return os.path.join(home, ".expense-tracker")
    return os.getcwd()


def main() -> None:
    argv = sys.argv[1:]

    parsed = parse_argv(argv)
    if isinstance(parsed, ParseError):
        # Distinguish usage hints from error messages
        msg = parsed.message
        if msg.startswith("Usage:"):
            print(msg, file=sys.stderr)
        else:
            print(format_error(msg), file=sys.stderr)
        sys.exit(1)

    storage_dir = _resolve_storage_dir()
    config = StorageConfig(storage_dir=storage_dir, filename="expenses.json")
    storage = Storage(config)

    route(parsed, storage)


if __name__ == "__main__":
    main()
