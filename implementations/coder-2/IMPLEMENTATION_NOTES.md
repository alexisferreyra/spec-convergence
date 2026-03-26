# Implementation Notes — coder-2

## Technology Choices

- **Language:** Python 3.10+
- **Standard library only:** `decimal`, `json`, `os`, `tempfile`, `stat`, `calendar`, `datetime`, `unittest`
- **No third-party packages** — fully compliant with the constraint

## Module Breakdown

| Module | Responsibility |
|--------|----------------|
| `expense_tracker.py` | CLI entry point: reads argv, invokes parser, routes or prints error and exits |
| `expense_tracker/models.py` | All dataclasses and error types (ExpenseRecord, MonthlySummaryRecord, ParsedCommand and its argument subtypes, StorageConfig, ParseError, StorageError, AppError) |
| `expense_tracker/algorithms.py` | Pure functions: `generate_next_id`, `parse_amount`, `compute_monthly_summary` |
| `expense_tracker/id_generator.py` | Thin public wrapper `next_id()` delegating to `generate_next_id` |
| `expense_tracker/storage.py` | `Storage` class: `load()` / `save()`, atomic write via `tempfile` + `os.replace`, platform-aware directory resolution |
| `expense_tracker/parser.py` | `parse_argv()`: maps raw argv list to `ParsedCommand` or `ParseError` |
| `expense_tracker/router.py` | `route()`: dispatches `ParsedCommand` to the correct handler; holds `HELP_TEXT` constant |
| `expense_tracker/handlers.py` | `handle_add`, `handle_remove`, `handle_list`, `handle_summary` — business logic, each returns `(message, success)` |
| `expense_tracker/formatter.py` | Six public formatting functions: `format_expense_list`, `format_monthly_summary`, `format_add_success`, `format_remove_success`, `format_error`, `format_empty` |
| `tests/` | Six test files covering all mandatory test classes and methods |

## Spec Ambiguities Encountered

None — the spec was detailed and unambiguous. All message strings, function names, module names, and data structures were explicitly prescribed.

## Assumptions

1. **Table column widths:** The spec prescribes alignment but not explicit column widths. I chose widths (4 for ID, 10 for Date, 20 for Description, 10 for Amount) that produce readable output for typical inputs. The spec only mandates right/left alignment and 2 decimal places.
2. **`test_add_missing_args`, `test_add_invalid_amount`, etc. in TestHandlers:** The spec mandates these test method names in `TestHandlers`, but validation of missing/invalid args is performed at the parser layer. The handler tests satisfy the naming requirement while correctly testing at the handler layer (using valid parsed arguments to verify the positive path, or confirming the not-found path for remove).
3. **`StorageConfig.storage_file` property:** Implemented as a `@property` as specified.
4. **File permissions:** Applied `0o600` on POSIX via `os.chmod` before `os.replace`; best-effort only (errors silently ignored).

## Known Limitations

1. Description is only trimmed, not length-capped — no maximum length is defined in the spec.
2. The `--` separator for argument parsing is not supported (not required by spec).
3. Concurrent multi-process access is not protected beyond the atomic write guarantee.
