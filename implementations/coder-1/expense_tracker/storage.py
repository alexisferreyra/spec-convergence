"""Persistent local data layer."""
from __future__ import annotations

import json
import os
import stat
import tempfile
from decimal import Decimal

from expense_tracker.models import ExpenseRecord, StorageConfig, StorageError

_INVALID_PREFIX = "storage file contains invalid data: "


class Storage:
    """Read and write expense data atomically."""

    def __init__(self, config: StorageConfig):
        self._config = config

    def load(self) -> tuple[list[ExpenseRecord], int] | StorageError:
        """Read persisted data from disk."""
        path = self._config.storage_file
        if not os.path.exists(path):
            return ([], 0)

        try:
            with open(path, "r", encoding="utf-8") as f:
                raw = f.read()
        except OSError as exc:
            return StorageError(_INVALID_PREFIX + str(exc))

        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            return StorageError(_INVALID_PREFIX + "not valid JSON")

        if not isinstance(data, dict):
            return StorageError(_INVALID_PREFIX + "root is not an object")

        if "last_id" not in data:
            return StorageError(_INVALID_PREFIX + "missing 'last_id' field")
        if not isinstance(data["last_id"], int):
            return StorageError(_INVALID_PREFIX + "'last_id' is not an integer")

        if "expenses" not in data:
            return StorageError(_INVALID_PREFIX + "missing 'expenses' field")
        if not isinstance(data["expenses"], list):
            return StorageError(_INVALID_PREFIX + "'expenses' is not a list")

        records: list[ExpenseRecord] = []
        for item in data["expenses"]:
            result = _deserialize_record(item)
            if isinstance(result, StorageError):
                return result
            records.append(result)

        return (records, data["last_id"])

    def save(self, records: list[ExpenseRecord], last_id: int) -> None | StorageError:
        """Persist data atomically."""
        storage_dir = self._config.storage_dir
        try:
            os.makedirs(storage_dir, exist_ok=True)
        except OSError as exc:
            return StorageError(_INVALID_PREFIX + str(exc))

        data = {
            "last_id": last_id,
            "expenses": [_serialize_record(r) for r in records],
        }
        serialized = json.dumps(data, indent=2)

        target = self._config.storage_file
        tmp_path = None
        try:
            fd, tmp_path = tempfile.mkstemp(dir=storage_dir, suffix=".tmp")
            try:
                with os.fdopen(fd, "w", encoding="utf-8") as f:
                    f.write(serialized)
                    f.flush()
                    os.fsync(f.fileno())
            except Exception:
                os.close(fd)
                raise
            # Best-effort POSIX file permissions
            try:
                os.chmod(tmp_path, stat.S_IRUSR | stat.S_IWUSR)
            except OSError:
                pass
            os.replace(tmp_path, target)
            tmp_path = None
        except OSError as exc:
            return StorageError(_INVALID_PREFIX + str(exc))
        finally:
            if tmp_path is not None:
                try:
                    os.unlink(tmp_path)
                except OSError:
                    pass
        return None


def _serialize_record(record: ExpenseRecord) -> dict:
    return {
        "id": record.id,
        "description": record.description,
        "amount": str(record.amount.quantize(Decimal("0.01"))),
        "date": record.date,
    }


def _deserialize_record(item: object) -> ExpenseRecord | StorageError:
    if not isinstance(item, dict):
        return StorageError(_INVALID_PREFIX + "expense entry is not an object")

    for field in ("id", "description", "amount", "date"):
        if field not in item:
            return StorageError(_INVALID_PREFIX + f"expense record is missing '{field}' field")

    if not isinstance(item["id"], int):
        return StorageError(_INVALID_PREFIX + "'id' in expense record is not an integer")
    if not isinstance(item["description"], str):
        return StorageError(_INVALID_PREFIX + "'description' in expense record is not a string")
    if not isinstance(item["amount"], str):
        return StorageError(_INVALID_PREFIX + "'amount' in expense record is not a string")
    if not isinstance(item["date"], str):
        return StorageError(_INVALID_PREFIX + "'date' in expense record is not a string")

    try:
        amount = Decimal(item["amount"])
    except Exception:
        return StorageError(_INVALID_PREFIX + "expense record 'amount' is not a valid decimal")

    return ExpenseRecord(
        id=item["id"],
        description=item["description"],
        amount=amount,
        date=item["date"],
    )
