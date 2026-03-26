"""Persistent storage layer with atomic writes."""

from __future__ import annotations

import json
import os
import stat
import tempfile
from decimal import Decimal

from expense_tracker.models import ExpenseRecord, StorageConfig, StorageError

_STORAGE_ERROR_PREFIX = "storage file contains invalid data: "


def _default_storage_config() -> StorageConfig:
    """Resolve platform-appropriate directory."""
    if os.name == "nt":
        base = os.environ.get("APPDATA", ".")
        storage_dir = os.path.join(base, "expense-tracker")
    else:
        home = os.environ.get("HOME", ".")
        storage_dir = os.path.join(home, ".expense-tracker")
    return StorageConfig(storage_dir=storage_dir, filename="expenses.json")


def _validate_storage_data(data: object) -> tuple[list[ExpenseRecord], int] | StorageError:
    """Check structure and types of loaded data."""
    if not isinstance(data, dict):
        return StorageError(_STORAGE_ERROR_PREFIX + "root is not an object")

    if "last_id" not in data:
        return StorageError(_STORAGE_ERROR_PREFIX + "missing 'last_id' field")
    if not isinstance(data["last_id"], int):
        return StorageError(_STORAGE_ERROR_PREFIX + "'last_id' is not an integer")

    if "expenses" not in data:
        return StorageError(_STORAGE_ERROR_PREFIX + "missing 'expenses' field")
    if not isinstance(data["expenses"], list):
        return StorageError(_STORAGE_ERROR_PREFIX + "'expenses' is not a list")

    last_id: int = data["last_id"]
    records: list[ExpenseRecord] = []

    for entry in data["expenses"]:
        if not isinstance(entry, dict):
            return StorageError(_STORAGE_ERROR_PREFIX + "expense record is not an object")
        for field in ("id", "description", "amount", "date"):
            if field not in entry:
                return StorageError(_STORAGE_ERROR_PREFIX + f"expense record is missing '{field}' field")
        if not isinstance(entry["id"], int):
            return StorageError(_STORAGE_ERROR_PREFIX + "expense record 'id' is not an integer")
        if not isinstance(entry["description"], str):
            return StorageError(_STORAGE_ERROR_PREFIX + "expense record 'description' is not a string")
        if not isinstance(entry["amount"], str):
            return StorageError(_STORAGE_ERROR_PREFIX + "expense record 'amount' is not a string")
        if not isinstance(entry["date"], str):
            return StorageError(_STORAGE_ERROR_PREFIX + "expense record 'date' is not a string")
        try:
            amount = Decimal(entry["amount"])
        except Exception:
            return StorageError(_STORAGE_ERROR_PREFIX + "expense record 'amount' is not a valid decimal")
        records.append(ExpenseRecord(
            id=entry["id"],
            description=entry["description"],
            amount=amount,
            date=entry["date"],
        ))

    return records, last_id


class Storage:
    def __init__(self, config: StorageConfig | None = None):
        self._config = config if config is not None else _default_storage_config()

    def load(self) -> tuple[list[ExpenseRecord], int] | StorageError:
        """Read persisted state."""
        path = self._config.storage_file
        if not os.path.exists(path):
            return [], 0
        try:
            with open(path, "r", encoding="utf-8") as f:
                raw = f.read()
        except OSError as e:
            return StorageError(_STORAGE_ERROR_PREFIX + str(e))

        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            return StorageError(_STORAGE_ERROR_PREFIX + "file is not valid JSON")

        return _validate_storage_data(data)

    def save(self, records: list[ExpenseRecord], last_id: int) -> StorageError | None:
        """Atomically persist state."""
        storage_dir = self._config.storage_dir
        os.makedirs(storage_dir, exist_ok=True)

        expenses_list = [
            {
                "id": r.id,
                "description": r.description,
                "amount": str(r.amount.quantize(Decimal("0.01"))),
                "date": r.date,
            }
            for r in records
        ]
        payload = {"last_id": last_id, "expenses": expenses_list}
        serialized = json.dumps(payload, indent=2)

        target = self._config.storage_file
        fd, tmp_path = tempfile.mkstemp(dir=storage_dir, suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(serialized)
                f.flush()
                os.fsync(f.fileno())
            # Best-effort: set file permissions to 0o600 on POSIX
            if os.name != "nt":
                try:
                    os.chmod(tmp_path, stat.S_IRUSR | stat.S_IWUSR)
                except OSError:
                    pass
            os.replace(tmp_path, target)
        except OSError as e:
            try:
                os.unlink(tmp_path)
            except OSError:
                pass
            return StorageError(_STORAGE_ERROR_PREFIX + str(e))
        return None
