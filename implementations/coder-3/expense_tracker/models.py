"""Data structures and error types for the expense tracker."""

from __future__ import annotations

import os
from dataclasses import dataclass
from decimal import Decimal


# DS-001: ExpenseRecord
@dataclass
class ExpenseRecord:
    id: int
    description: str
    amount: Decimal
    date: str


# DS-002: MonthlySummaryRecord
@dataclass
class MonthlySummaryRecord:
    year: int
    month: int
    month_label: str
    total: Decimal


# DS-003: ParsedCommand subtypes
@dataclass
class AddArguments:
    description: str
    amount: Decimal


@dataclass
class RemoveArguments:
    expense_id: int


@dataclass
class ListArguments:
    pass


@dataclass
class SummaryArguments:
    pass


@dataclass
class HelpArguments:
    pass


@dataclass
class ParsedCommand:
    command_name: str
    arguments: AddArguments | RemoveArguments | ListArguments | SummaryArguments | HelpArguments


# DS-004: StorageConfig
class StorageConfig:
    def __init__(self, storage_dir: str, filename: str):
        self.storage_dir = storage_dir
        self.filename = filename

    @property
    def storage_file(self) -> str:
        return os.path.join(self.storage_dir, self.filename)


# Error types — standalone dataclasses, each with one field
@dataclass
class ParseError:
    message: str


@dataclass
class StorageError(Exception):
    message: str

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


@dataclass
class AppError:
    message: str
