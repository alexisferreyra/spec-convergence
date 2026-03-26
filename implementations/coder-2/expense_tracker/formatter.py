"""Output formatting utilities."""

from __future__ import annotations

from decimal import Decimal


def format_expense_list(records: list) -> str:
    """Transform list to table."""
    if not records:
        return format_empty("No expenses recorded.")
    header = f"{'ID':>4}  {'Date':<10}  {'Description':<20}  {'Amount':>10}"
    lines = [header]
    for r in records:
        amount_str = str(r.amount.quantize(Decimal("0.01")))
        line = f"{r.id:>4}  {r.date:<10}  {r.description:<20}  {amount_str:>10}"
        lines.append(line)
    return "\n".join(lines)


def format_monthly_summary(summaries: list) -> str:
    """Transform list to table."""
    if not summaries:
        return format_empty("No expense data to summarize.")
    header = f"{'Month':<13}  {'Year':>4}  {'Total':>10}"
    lines = [header]
    for s in summaries:
        total_str = str(s.total.quantize(Decimal("0.01")))
        line = f"{s.month_label:<13}  {s.year:>4}  {total_str:>10}"
        lines.append(line)
    return "\n".join(lines)


def format_add_success(expense_id: int) -> str:
    """Build confirmation line."""
    return f"Expense added successfully (ID: {expense_id})"


def format_remove_success(expense_id: int) -> str:
    """Build confirmation line."""
    return f"Expense {expense_id} removed successfully."


def format_error(message: str) -> str:
    """Prepend prefix to message."""
    return f"Error: {message}"


def format_empty(message: str) -> str:
    """Return message as-is."""
    return message
