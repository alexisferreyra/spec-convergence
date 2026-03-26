# Implementation Notes — coder-3

## Technology Choices

- **Language:** Python 3.10+ (standard library only)
- **Data serialization:** JSON via `json` module
- **Decimal arithmetic:** `decimal.Decimal` with `ROUND_HALF_UP`
- **Atomic writes:** `tempfile.mkstemp` + `os.replace`
- **Testing:** `unittest` framework

## Module Breakdown

| Module | Responsibility |
|--------|---------------|
| `expense_tracker/models.py` | Data structures (ExpenseRecord, MonthlySummaryRecord, ParsedCommand subtypes, StorageConfig) and error types (ParseError, StorageError, AppError) |
| `expense_tracker/algorithms.py` | Pure algorithms: `generate_next_id`, `parse_amount`, `compute_monthly_summary` |
| `expense_tracker/id_generator.py` | Thin wrapper: `next_id` delegates to `generate_next_id` in algorithms.py |
| `expense_tracker/storage.py` | Storage class with `load()` and `save()` implementing atomic write (ALG-004) |
| `expense_tracker/parser.py` | `parse_argv` maps raw argv tokens to typed `ParsedCommand` or `ParseError` |
| `expense_tracker/router.py` | `route` dispatches `ParsedCommand` to the correct handler; holds `HELP_TEXT` constant |
| `expense_tracker/handlers.py` | Four handlers: `handle_add`, `handle_remove`, `handle_list`, `handle_summary` |
| `expense_tracker/formatter.py` | Six pure string-returning functions; no I/O |
| `expense_tracker.py` | CLI entry point: resolves storage dir, calls `parse_argv` then `route` |

## Spec Ambiguities Encountered

1. **Error type raisability:** The spec says error types are standalone dataclasses with no common base class, yet the StorageLayer interface specifies that `load()` raises `StorageError` on corrupt files and handlers catch it. Resolved by making `StorageError` inherit from both `@dataclass` and `Exception` while keeping the single `message: str` field.

2. **Usage messages as ParseErrors:** The spec defines `Usage: expense-tracker add <description> <amount>` as a stderr message (not an error message with "Error: " prefix). The usage messages are returned as `ParseError.message` strings that begin with "Usage:". The entry point detects this and prints them without the "Error: " prefix.

3. **List table column widths:** The spec example shows approximate alignment but doesn't mandate exact column widths. Used fixed-width formatting (ID right-justified to 2, description left-justified to 20, amount right-justified to 8) that matches the spec example for typical inputs.

4. **Summary table column widths:** Used fixed widths (month 13 chars, year 4 chars right-justified, total 9 chars right-justified) matching the spec example output.

## Assumptions

- `parse_amount` returning a `ParseError` rather than raising it is intentional per the spec pseudocode.
- The `expense_id` field name in `RemoveArguments` (not `id`) is mandatory per the spec.
- The `next_id` function in `id_generator.py` is a public wrapper (not an alias) as required.
- Storage directory is created lazily on first `save()`, not on initialization.
- The `last_id` in storage reflects the highest ID ever assigned, surviving deletions.

## Known Limitations

- No concurrent access protection (single-user model as specified).
- File permission setting (0o600) is best-effort and may fail on some POSIX configurations.
- The `add` command always uses `date.today()` — no mechanism to specify a custom date (not in spec).
- Description with internal whitespace is preserved as-is; only leading/trailing whitespace is stripped.
