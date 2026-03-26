"""Monotonic identifier assignment."""

from __future__ import annotations

from expense_tracker.algorithms import generate_next_id


def next_id(records: list, last_id: int) -> int:
    """Assign successor key."""
    return generate_next_id(records, last_id)
