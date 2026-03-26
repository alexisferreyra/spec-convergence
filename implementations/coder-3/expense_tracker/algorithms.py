"""Core computational routines."""

from __future__ import annotations

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from expense_tracker.models import ExpenseRecord, MonthlySummaryRecord, ParseError

from expense_tracker.models import MonthlySummaryRecord, ParseError

_MONTH_NAMES = [
    "", "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December"
]


def generate_next_id(existing_records: list, last_id: int) -> int:
    """Compute successor integer."""
    if not existing_records:
        return last_id + 1
    current_max = max(r.id for r in existing_records)
    return max(current_max, last_id) + 1


def parse_amount(raw_input: str) -> "Decimal | ParseError":
    """Convert text to numeric value."""
    trimmed = raw_input.strip()
    if not trimmed:
        return ParseError("amount must be a number (e.g., 9.99 or 10).")
    try:
        d = Decimal(trimmed)
    except InvalidOperation:
        return ParseError("amount must be a number (e.g., 9.99 or 10).")
    sign, digits, exponent = d.as_tuple()
    if exponent < -2:
        return ParseError("amount must have at most two decimal places")
    value = d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    if value <= 0:
        return ParseError("amount must be greater than zero.")
    return value


def compute_monthly_summary(records: list) -> list:
    """Aggregate by calendar period."""
    totals: dict[tuple[int, int], Decimal] = {}
    for record in records:
        year_str, month_str, _ = record.date.split("-")
        key = (int(year_str), int(month_str))
        totals[key] = totals.get(key, Decimal("0.00")) + record.amount

    result = []
    for (year, month) in sorted(totals.keys()):
        result.append(MonthlySummaryRecord(
            year=year,
            month=month,
            month_label=_MONTH_NAMES[month],
            total=totals[(year, month)],
        ))
    return result
