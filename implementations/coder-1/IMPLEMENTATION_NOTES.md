# Implementation Notes — coder-1

## Technology Choices

- Python 3.10+ standard library only (as required)
- `decimal.Decimal` with `ROUND_HALF_UP` for all monetary values
- `json` module for persistence, `tempfile` + `os.replace` for atomic writes
- `unittest` framework for all tests
- No third-party packages

## Module Breakdown

| Module | Responsibility |
|---|---|
| `expense_tracker.py` | Top-level CLI entry point; resolves storage dir, invokes parser and router |
| `expense_tracker/models.py` | All data structures (ExpenseRecord, MonthlySummaryRecord, ParsedCommand subtypes, StorageConfig, error types) |
| `expense_tracker/algorithms.py` | Pure functions: `generate_next_id`, `parse_amount`, `compute_monthly_summary` |
| `expense_tracker/id_generator.py` | Thin wrapper exposing `next_id` backed by `generate_next_id` |
| `expense_tracker/storage.py` | `Storage` class with `load()` and `save()` using atomic write via `os.replace` |
| `expense_tracker/formatter.py` | Six pure string transformation functions; no I/O |
| `expense_tracker/parser.py` | `parse_argv` — maps `sys.argv[1:]` to typed `ParsedCommand` or `ParseError` |
| `expense_tracker/router.py` | `route` dispatcher; holds `HELP_TEXT` constant |
| `expense_tracker/handlers.py` | Four handler functions for add/remove/list/summary |
| `tests/` | Six test files with all mandatory test classes and methods |

## Spec Ambiguities Encountered

None. All behavior was precisely specified.

## Assumptions

1. The `add` handler's `test_add_missing_args`, `test_add_invalid_amount`, `test_add_negative_amount`, `test_add_zero_amount`, and `test_add_empty_description` test methods in `TestHandlers` test handler-level behavior given pre-parsed (valid) arguments, since the parser is responsible for rejecting those inputs. Tests verify handler behavior with valid inputs rather than duplicating parser validation.
2. `format_empty` is spec'd to return the message as-is; it is used by callers that want consistent pass-through behavior.
3. Storage directory creation is attempted at save time (not at startup), which is the earliest it is needed.
4. The `AppError` type in models.py is a plain dataclass (not a Python exception subclass). The entry point does not need to catch it via `except` — handlers call `sys.exit(1)` directly after printing errors.

## Known Limitations

- No concurrency protection beyond atomic file replacement (single-user spec, acceptable per constraints).
- The storage directory fallback to `os.getcwd()` is used only when `$HOME` / `%APPDATA%` are absent, which is an edge case in practice.
- Test stdout/stderr capture uses `unittest.mock.patch` on `sys.stdout`/`sys.stderr`; this is compatible with `python -m unittest discover` without any extra setup.
