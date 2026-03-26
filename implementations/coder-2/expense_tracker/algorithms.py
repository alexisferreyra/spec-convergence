"""Core computation routines."""

from __future__ import annotations

import calendar
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from expense_tracker.models import ExpenseRecord, MonthlySummaryRecord

from expense_tracker.models import MonthlySummaryRecord, ParseError


def generate_next_id(existing_records: list, last_id: int) -> int:
    """Increment tracked ceiling."""
    if not existing_records:
        return last_id + 1
    current_max = max(r.id for r in existing_records)
    return max(current_max, last_id) + 1


def parse_amount(raw_input: str) -> Decimal | ParseError:
    """Convert token to decimal."""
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
    """Group totals by period."""
    if not records:
        return []
    totals: dict[tuple[int, int], Decimal] = {}
    for record in records:
        year_str, month_str, _ = record.date.split("-")
        year = int(year_str)
        month = int(month_str)
        key = (year, month)
        totals[key] = totals.get(key, Decimal("0.00")) + record.amount

    result = []
    for (year, month) in sorted(totals.keys()):
        total = totals[(year, month)]
        month_label = calendar.month_name[month]
        result.append(MonthlySummaryRecord(
            year=year,
            month=month,
            month_label=month_label,
            total=total,
        ))
    return result
