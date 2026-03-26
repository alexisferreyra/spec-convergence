"""CLI entry point for the expense tracker."""

from __future__ import annotations

import sys

from expense_tracker.formatter import format_error
from expense_tracker.models import ParseError
from expense_tracker.parser import parse_argv
from expense_tracker.router import route


def main() -> None:
    argv = sys.argv[1:]
    result = parse_argv(argv)

    if isinstance(result, ParseError):
        msg = result.message
        # Usage hints are not prefixed with "Error: "
        if msg.startswith("Usage:"):
            print(msg, file=sys.stderr)
        else:
            print(format_error(msg), file=sys.stderr)
        sys.exit(1)

    route(result)


if __name__ == "__main__":
    main()
