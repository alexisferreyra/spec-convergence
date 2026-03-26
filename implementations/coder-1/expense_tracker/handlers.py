"""Business logic for each operation type."""
from __future__ import annotations

import sys
from datetime import date
from decimal import Decimal

from expense_tracker.algorithms import compute_monthly_summary
from expense_tracker.formatter import (
    format_add_success,
    format_empty,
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
    ParsedCommand,
    RemoveArguments,
    StorageError,
    SummaryArguments,
)
from expense_tracker.storage import Storage


def handle_add(arguments: AddArguments, storage: Storage) -> None:
    """Append new item to store."""
    loaded = storage.load()
    if isinstance(loaded, StorageError):
        print(format_error(loaded.message), file=sys.stderr)
        sys.exit(1)

    records, last_id = loaded
    new_id = next_id(records, last_id)
    today = date.today().isoformat()
    record = ExpenseRecord(
        id=new_id,
        description=arguments.description,
        amount=arguments.amount,
        date=today,
    )
    records.append(record)

    err = storage.save(records, new_id)
    if isinstance(err, StorageError):
        print(format_error(err.message), file=sys.stderr)
        sys.exit(1)

    print(format_add_success(new_id))


def handle_remove(arguments: RemoveArguments, storage: Storage) -> None:
    """Delete item by key from store."""
    loaded = storage.load()
    if isinstance(loaded, StorageError):
        print(format_error(loaded.message), file=sys.stderr)
        sys.exit(1)

    records, last_id = loaded
    target_id = arguments.expense_id

    matching = [r for r in records if r.id == target_id]
    if not matching:
        print(format_error(f"no expense with ID {target_id} found."), file=sys.stderr)
        sys.exit(1)

    updated = [r for r in records if r.id != target_id]
    err = storage.save(updated, last_id)
    if isinstance(err, StorageError):
        print(format_error(err.message), file=sys.stderr)
        sys.exit(1)

    print(format_remove_success(target_id))


def handle_list(arguments: ListArguments, storage: Storage) -> None:
    """Emit all stored items."""
    loaded = storage.load()
    if isinstance(loaded, StorageError):
        print(format_error(loaded.message), file=sys.stderr)
        sys.exit(1)

    records, _ = loaded
    print(format_expense_list(records))


def handle_summary(arguments: SummaryArguments, storage: Storage) -> None:
    """Emit grouped totals."""
    loaded = storage.load()
    if isinstance(loaded, StorageError):
        print(format_error(loaded.message), file=sys.stderr)
        sys.exit(1)

    records, _ = loaded
    summaries = compute_monthly_summary(records)
    print(format_monthly_summary(summaries))
