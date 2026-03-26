"""Output text construction."""

from __future__ import annotations

from decimal import Decimal

_EMPTY_LIST_MSG = "No expenses recorded."
_EMPTY_SUMMARY_MSG = "No expense data to summarize."

_LIST_HEADER = "ID   Date        Description          Amount"
_SUMMARY_HEADER = "Month         Year    Total"


def format_expense_list(records: list) -> str:
    """Build tabular output from collection."""
    if not records:
        return _EMPTY_LIST_MSG

    lines = [_LIST_HEADER]
    for r in records:
        id_col = str(r.id).rjust(2)
        date_col = r.date.ljust(10)
        desc_col = r.description.ljust(20)
        amount_col = f"{r.amount:.2f}".rjust(8)
        lines.append(f"{id_col}   {date_col}  {desc_col} {amount_col}")
    return "\n".join(lines)


def format_monthly_summary(summaries: list) -> str:
    """Build tabular output from period data."""
    if not summaries:
        return _EMPTY_SUMMARY_MSG

    lines = [_SUMMARY_HEADER]
    for s in summaries:
        month_col = s.month_label.ljust(13)
        year_col = str(s.year).rjust(4)
        total_col = f"{s.total:.2f}".rjust(9)
        lines.append(f"{month_col} {year_col}  {total_col}")
    return "\n".join(lines)


def format_add_success(expense_id: int) -> str:
    """Build confirmation text."""
    return f"Expense added successfully (ID: {expense_id})"


def format_remove_success(expense_id: int) -> str:
    """Build deletion confirmation."""
    return f"Expense {expense_id} removed successfully."


def format_error(message: str) -> str:
    """Prefix with error indicator."""
    return f"Error: {message}"


def format_empty(message: str) -> str:
    """Return message as-is."""
    return message
