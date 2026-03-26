"""Persistence layer for local data files."""

from __future__ import annotations

import json
import os
import stat
import tempfile
from decimal import Decimal

from expense_tracker.models import ExpenseRecord, StorageConfig, StorageError

_INVALID_DATA_PREFIX = "storage file contains invalid data: "


class Storage:
    def __init__(self, config: StorageConfig):
        self._config = config

    def load(self) -> tuple[list[ExpenseRecord], int]:
        """Read persisted data from disk."""
        path = self._config.storage_file
        if not os.path.exists(path):
            return [], 0

        try:
            with open(path, "r", encoding="utf-8") as f:
                raw = f.read()
        except OSError as exc:
            raise StorageError(f"{_INVALID_DATA_PREFIX}could not read file: {exc}") from exc

        try:
            data = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise StorageError(f"{_INVALID_DATA_PREFIX}not valid JSON: {exc}") from exc

        if not isinstance(data, dict):
            raise StorageError(f"{_INVALID_DATA_PREFIX}root is not a JSON object")

        if "last_id" not in data:
            raise StorageError(f"{_INVALID_DATA_PREFIX}missing 'last_id' field")
        if not isinstance(data["last_id"], int):
            raise StorageError(f"{_INVALID_DATA_PREFIX}'last_id' is not an integer")

        if "expenses" not in data:
            raise StorageError(f"{_INVALID_DATA_PREFIX}missing 'expenses' field")
        if not isinstance(data["expenses"], list):
            raise StorageError(f"{_INVALID_DATA_PREFIX}'expenses' is not a list")

        last_id = data["last_id"]
        records: list[ExpenseRecord] = []

        for idx, item in enumerate(data["expenses"]):
            if not isinstance(item, dict):
                raise StorageError(
                    f"{_INVALID_DATA_PREFIX}expense at index {idx} is not an object"
                )
            for field in ("id", "description", "amount", "date"):
                if field not in item:
                    raise StorageError(
                        f"{_INVALID_DATA_PREFIX}expense record is missing '{field}' field"
                    )
            if not isinstance(item["id"], int):
                raise StorageError(
                    f"{_INVALID_DATA_PREFIX}expense 'id' at index {idx} is not an integer"
                )
            if not isinstance(item["description"], str):
                raise StorageError(
                    f"{_INVALID_DATA_PREFIX}expense 'description' at index {idx} is not a string"
                )
            if not isinstance(item["amount"], str):
                raise StorageError(
                    f"{_INVALID_DATA_PREFIX}expense 'amount' at index {idx} is not a string"
                )
            if not isinstance(item["date"], str):
                raise StorageError(
                    f"{_INVALID_DATA_PREFIX}expense 'date' at index {idx} is not a string"
                )

            try:
                amount = Decimal(item["amount"])
            except Exception:
                raise StorageError(
                    f"{_INVALID_DATA_PREFIX}expense 'amount' at index {idx} is not a valid decimal"
                )

            records.append(ExpenseRecord(
                id=item["id"],
                description=item["description"],
                amount=amount,
                date=item["date"],
            ))

        return records, last_id

    def save(self, records: list[ExpenseRecord], last_id: int) -> None:
        """Write data to disk atomically."""
        storage_dir = self._config.storage_dir
        os.makedirs(storage_dir, exist_ok=True)

        target = self._config.storage_file

        data = {
            "last_id": last_id,
            "expenses": [
                {
                    "id": r.id,
                    "description": r.description,
                    "amount": str(r.amount.quantize(Decimal("0.01"))),
                    "date": r.date,
                }
                for r in records
            ],
        }

        fd, tmp_path = tempfile.mkstemp(dir=storage_dir)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
                f.flush()
                os.fsync(f.fileno())
            # Set restrictive permissions on POSIX
            try:
                os.chmod(tmp_path, stat.S_IRUSR | stat.S_IWUSR)
            except OSError:
                pass
            os.replace(tmp_path, target)
        except BaseException:
            try:
                os.unlink(tmp_path)
            except OSError:
                pass
            raise
