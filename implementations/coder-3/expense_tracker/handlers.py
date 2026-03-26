"""Business logic dispatch units."""

from __future__ import annotations

import sys
from datetime import date

from expense_tracker.algorithms import compute_monthly_summary
from expense_tracker.formatter import (
    format_add_success,
    format_error,
    format_expense_list,
    format_monthly_summary,
    format_remove_success,
)
from expense_tracker.id_generator import next_id
from expense_tracker.models import (
    AddArguments,
    AppError,
    ExpenseRecord,
    ListArguments,
    RemoveArguments,
    StorageError,
    SummaryArguments,
)
from expense_tracker.storage import Storage

_NOT_FOUND_TEMPLATE = "no expense with ID {id} found."


def handle_add(args: AddArguments, storage: Storage) -> None:
    """Insert new item into store."""
    try:
        records, last_id = storage.load()
    except StorageError as exc:
        print(format_error(exc.message), file=sys.stderr)
        sys.exit(1)

    new_id = next_id(records, last_id)
    today = date.today().isoformat()

    new_record = ExpenseRecord(
        id=new_id,
        description=args.description,
        amount=args.amount,
        date=today,
    )
    records.append(new_record)

    try:
        storage.save(records, new_id)
    except StorageError as exc:
        print(format_error(exc.message), file=sys.stderr)
        sys.exit(1)

    print(format_add_success(new_id))


def handle_remove(args: RemoveArguments, storage: Storage) -> None:
    """Delete item from store."""
    try:
        records, last_id = storage.load()
    except StorageError as exc:
        print(format_error(exc.message), file=sys.stderr)
        sys.exit(1)

    target_id = args.expense_id
    filtered = [r for r in records if r.id != target_id]

    if len(filtered) == len(records):
        msg = _NOT_FOUND_TEMPLATE.format(id=target_id)
        print(format_error(msg), file=sys.stderr)
        sys.exit(1)

    try:
        storage.save(filtered, last_id)
    except StorageError as exc:
        print(format_error(exc.message), file=sys.stderr)
        sys.exit(1)

    print(format_remove_success(target_id))


def handle_list(args: ListArguments, storage: Storage) -> None:
    """Retrieve and display items."""
    try:
        records, _ = storage.load()
    except StorageError as exc:
        print(format_error(exc.message), file=sys.stderr)
        sys.exit(1)

    print(format_expense_list(records))


def handle_summary(args: SummaryArguments, storage: Storage) -> None:
    """Aggregate and display period totals."""
    try:
        records, _ = storage.load()
    except StorageError as exc:
        print(format_error(exc.message), file=sys.stderr)
        sys.exit(1)

    summaries = compute_monthly_summary(records)
    print(format_monthly_summary(summaries))
