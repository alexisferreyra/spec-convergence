"""Business logic for each operation."""

from __future__ import annotations

import datetime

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


def handle_add(arguments: AddArguments, storage: Storage) -> tuple[str, bool]:
    """Append new item."""
    result = storage.load()
    if isinstance(result, StorageError):
        return format_error(result.message), False

    records, last_id = result
    new_id = next_id(records, last_id)
    today = datetime.date.today().strftime("%Y-%m-%d")

    new_record = ExpenseRecord(
        id=new_id,
        description=arguments.description,
        amount=arguments.amount,
        date=today,
    )
    records.append(new_record)
    err = storage.save(records, new_id)
    if err is not None:
        return format_error(err.message), False

    return format_add_success(new_id), True


def handle_remove(arguments: RemoveArguments, storage: Storage) -> tuple[str, bool]:
    """Delete by identifier."""
    result = storage.load()
    if isinstance(result, StorageError):
        return format_error(result.message), False

    records, last_id = result
    target_id = arguments.expense_id
    matching = [r for r in records if r.id == target_id]
    if not matching:
        return format_error(f"no expense with ID {target_id} found."), False

    updated = [r for r in records if r.id != target_id]
    err = storage.save(updated, last_id)
    if err is not None:
        return format_error(err.message), False

    return format_remove_success(target_id), True


def handle_list(arguments: ListArguments, storage: Storage) -> tuple[str, bool]:
    """Retrieve all items."""
    result = storage.load()
    if isinstance(result, StorageError):
        return format_error(result.message), False

    records, _ = result
    return format_expense_list(records), True


def handle_summary(arguments: SummaryArguments, storage: Storage) -> tuple[str, bool]:
    """Aggregate by period."""
    result = storage.load()
    if isinstance(result, StorageError):
        return format_error(result.message), False

    records, _ = result
    summaries = compute_monthly_summary(records)
    return format_monthly_summary(summaries), True
