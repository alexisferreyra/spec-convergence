"""Output transformation functions."""
from __future__ import annotations

from decimal import Decimal

from expense_tracker.models import ExpenseRecord, MonthlySummaryRecord

_EMPTY_LIST_MSG = "No expenses recorded."
_EMPTY_SUMMARY_MSG = "No expense data to summarize."


def format_expense_list(records: list[ExpenseRecord]) -> str:
    """Transform list to table."""
    if not records:
        return _EMPTY_LIST_MSG

    id_w = max(len(str(r.id)) for r in records)
    id_w = max(id_w, len("ID"))
    date_w = 10  # YYYY-MM-DD is always 10
    desc_w = max(len(r.description) for r in records)
    desc_w = max(desc_w, len("Description"))
    amt_w = max(len(_fmt_amount(r.amount)) for r in records)
    amt_w = max(amt_w, len("Amount"))

    header = (
        f"{'ID':>{id_w}}   {'Date':<{date_w}}  {'Description':<{desc_w}}  {'Amount':>{amt_w}}"
    )
    lines = [header]
    for r in records:
        lines.append(
            f"{r.id:>{id_w}}   {r.date:<{date_w}}  {r.description:<{desc_w}}  {_fmt_amount(r.amount):>{amt_w}}"
        )
    return "\n".join(lines)


def format_monthly_summary(summaries: list[MonthlySummaryRecord]) -> str:
    """Transform list to table."""
    if not summaries:
        return _EMPTY_SUMMARY_MSG

    month_w = max(len(s.month_label) for s in summaries)
    month_w = max(month_w, len("Month"))
    year_w = max(len(str(s.year)) for s in summaries)
    year_w = max(year_w, len("Year"))
    total_w = max(len(_fmt_amount(s.total)) for s in summaries)
    total_w = max(total_w, len("Total"))

    header = f"{'Month':<{month_w}}   {'Year':>{year_w}}   {'Total':>{total_w}}"
    lines = [header]
    for s in summaries:
        lines.append(
            f"{s.month_label:<{month_w}}   {s.year:>{year_w}}   {_fmt_amount(s.total):>{total_w}}"
        )
    return "\n".join(lines)


def format_add_success(expense_id: int) -> str:
    """Build success line."""
    return f"Expense added successfully (ID: {expense_id})"


def format_remove_success(expense_id: int) -> str:
    """Build success line."""
    return f"Expense {expense_id} removed successfully."


def format_error(message: str) -> str:
    """Prepend prefix to text."""
    return f"Error: {message}"


def format_empty(message: str) -> str:
    """Return text unmodified."""
    return message


def _fmt_amount(value: Decimal) -> str:
    return f"{value:.2f}"
