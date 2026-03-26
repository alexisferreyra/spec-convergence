# Cross-Cutting Concerns

---

## State Management

**Single source of truth:** The storage file on disk is the canonical state of the application. There is no in-memory cache retained between invocations. Every command invocation begins with a fresh load from disk and ends with a full write back to disk (for mutating operations).

**No concurrent access control:** The application assumes a single user and single process at a time. No file locking is implemented. If two invocations run simultaneously (e.g., from two shell sessions), the result is undefined — this is acceptable given the single-user, personal-use scope (FR-005, NFR-003).

**Storage directory resolution:** The storage directory (DS-004) is resolved once at startup from a platform-appropriate user-writable location:
- On POSIX systems (Linux, macOS): use the value of the `HOME` environment variable as the base, e.g., `$HOME/.expense-tracker/`.
- On Windows: use the value of `APPDATA` environment variable as the base, e.g., `%APPDATA%\expense-tracker\`.
- If neither variable is available, fall back to the current working directory.

**Storage directory creation:** If the resolved storage directory does not exist, the Storage Layer creates it (and any necessary parent directories) on the first write operation. A missing directory on a read operation results in an empty expense list (not an error), consistent with the behavior for a missing storage file.

**Temporary file cleanup:** If a previous write was interrupted and left a temp file in the storage directory (see ALG-004), the Storage Layer may delete it at startup. This is optional but recommended for cleanliness.

---

## Error Handling Strategy

**Layered error propagation:** Errors are classified at the layer that detects them and propagated upward to the CLI Entry Point, which is responsible for all process exit decisions.

| Error Layer         | Error Type    | Action                                                                 |
|---------------------|---------------|------------------------------------------------------------------------|
| Argument Parser     | ParseError    | Write usage hint or error message to stderr; return exit code 1.       |
| Command Handler     | Validation    | Write error message to stderr; do not persist; return exit code 1.     |
| Storage Layer       | StorageError  | Write descriptive error message to stderr; return exit code 1.         |
| Unexpected/internal | AppError      | Write generic "Unexpected error: ..." to stderr; return exit code 1.   |

**Error type implementation:** Error types (ParseError, StorageError, AppError) must be implemented as simple data-holding types in `models.py`. Each error type has exactly one field: `message` (a string). No additional methods (string conversion, factory constructors, or representation overrides) may be added. No common base type is permitted — each error type is a standalone definition.

**Error message standards:**
- All error messages written to stderr (not stdout).
- User-facing messages are written in plain English.
- Error messages are prefixed with "Error: " as required by the Display Formatter interface.
- Usage hints omit the "Error: " prefix and show the command syntax instead.
- Internal error details (e.g., stack traces) are never shown to the user.

**Prohibition on non-spec defensive messages:** Implementations MUST NOT emit any error string that is not defined in this spec. Defensive runtime checks for conditions that are structurally impossible (e.g., impossible argument type after parsing, unreachable router branches) MUST be implemented as `assert` statements or `raise AssertionError(...)` — NOT as user-facing error messages with custom text. Any `assert` failure that reaches the user will be caught by the unexpected-error handler and printed as `Unexpected error: <AssertionError message>` — this is acceptable for unreachable code paths. Implementations MUST NOT define strings of the form `"internal error: ..."` or any string not present in the Mandatory Message Constants blocks in `api-surface.md`.

**Fail-safe for data integrity:** Any error during a write operation (see ALG-004) must leave the previous data file intact. A command must never report success if the persistence step failed.

**No silent failures:** Every error condition that reaches the user must produce at least one line of output to stderr and a non-zero exit code. Blank output on error is prohibited.

---

## Observability Strategy

Given the local, single-user, personal-use nature of the application, full observability infrastructure (metrics, distributed tracing) is out of scope. The following minimal observability behaviors are required:

**Exit codes:** The process exit code is the primary machine-readable signal of success or failure:
- `0` — command completed successfully (including "no data" cases for list/summary).
- `1` — command failed due to user input error, validation error, or storage error.

**Standard streams:**
- All user-visible data output goes to stdout.
- All error and diagnostic messages go to stderr.
- No other output streams are used.

**Debug logging (optional):** Implementations may include an optional debug/verbose mode (e.g., triggered by a `--debug` flag or an environment variable) that writes diagnostic lines to stderr. This is not required by any FR or NFR and must not affect stdout output or exit codes.

---

## Security Considerations

**No authentication:** The application assumes the local user account's access controls are sufficient. Whoever can execute the binary and read/write the storage directory has full access to all expense data (consistent with the single-user model).

**No network exposure:** The application makes zero network connections at any point. There are no sockets, no HTTP requests, and no DNS lookups. This is a hard requirement from the constraints.

**File permissions:** The storage file should be created with permissions that restrict access to the current user only (e.g., mode 0600 on POSIX). This is a best-effort recommendation; failure to set permissions is not a fatal error.

**Input handling:**
- Description strings are stored as-is (after whitespace trimming) and displayed as-is. No sanitization beyond trimming is required, since the output is always a terminal display — not a web page or SQL query.
- Amount inputs are parsed to a numeric type immediately; the raw string is never persisted.
- ID inputs are parsed to a positive integer immediately; the raw string is never persisted.

**Storage file integrity:** The application does not implement checksums or cryptographic signatures on the storage file. A manually corrupted file will produce a read error (not silent data loss), because unparseable file content is always treated as an error (see StorageLayerInterface).

---

## Scalability Model

The application is designed for personal use on a single machine. The performance target (NFR-004) is:

> All commands complete in under 500ms for up to 10,000 records on a standard consumer laptop.

The full expense list is loaded into memory on every command invocation. This is acceptable because:
- The maximum practical data set (10,000 records) fits comfortably in memory.
- No indexing, caching, or incremental update mechanism is needed.
- The serialized file size for 10,000 records is well within the range of fast local disk I/O.

**Algorithmic complexity bounds (for 10,000 records):**
- `add`: O(n) for load + O(n) for ID generation + O(n) for serialize + O(n) for write = O(n) total.
- `remove`: O(n) for load + O(n) for search + O(n) for serialize + O(n) for write = O(n) total.
- `list`: O(n) for load + O(n) for display = O(n) total.
- `summary`: O(n) for load + O(n log n) for grouping and sorting + O(m) for display = O(n log n) total.

All operations are well within the 500ms budget for n = 10,000 on any modern consumer hardware.

**No pagination:** The list and summary commands always display all records. Given the 10,000-record bound, pagination is not required.

**Growth beyond 10,000 records:** Not a design requirement. If a user accumulates more than 10,000 records, performance degradation is acceptable — no architectural change is needed.

---

## Testing

**Test framework:** The test suite MUST use Python's standard `unittest` module. Tests MUST be organized as methods on `unittest.TestCase` subclasses. Function-based test functions (not on a `TestCase` class) are not acceptable. The suite MUST be runnable with `python -m unittest discover`.

**Test class organization:** Tests MUST be grouped by component, with exactly one `TestCase` subclass per major component. Coders MUST NOT create more than one `TestCase` class per component. Permitted test class names are:
- `TestParser` — tests for the Argument Parser component
- `TestStorage` — tests for the Storage Layer component
- `TestHandlers` — tests for the Add, Remove, List, and Summary handler components
- `TestFormatter` — tests for the Display Formatter component
- `TestAlgorithms` — tests for algorithm functions (ALG-001 through ALG-004)
- `TestIDGenerator` — tests for the ID Generator component (may be merged into TestAlgorithms or kept separate)

Any test class name outside this permitted list is not acceptable. Do not create more than one `TestCase` class per component, and do not split a single component's tests across multiple `TestCase` subclasses.

**Mandatory test method names:** All test methods MUST follow the pattern `test_<scenario>` where `<scenario>` is drawn exclusively from the canonical vocabulary listed below. Synonyms are not permitted — the exact canonical term must be used.

Canonical scenario vocabulary (no synonyms permitted):
- `missing_file` (NOT `absent_file`, `no_file`, `file_not_found`)
- `corrupt_json` (NOT `corrupt_file`, `invalid_json`, `bad_json`)
- `missing_args` (NOT `missing_both_args`, `missing_all_args`, `no_args`)
- `invalid_amount` (NOT `bad_amount`, `wrong_amount`)
- `negative_amount` (NOT `negative`, `below_zero`)
- `zero_amount` (NOT `zero`, `amount_zero`)
- `empty_description` (NOT `blank_description`, `no_description`)
- `invalid_id` (NOT `bad_id`, `wrong_id`, `non_integer_id`)
- `not_found` (NOT `id_not_found`, `missing_id`, `no_such_id`)
- `empty_list` (NOT `no_expenses`, `empty`, `no_records`)
- `single_item` (NOT `one_item`, `single_record`, `one_expense`)
- `multiple_items` (NOT `many_items`, `several_items`, `multiple_records`)
- `monthly_filter` (NOT `filter_by_month`, `month_filter`, `by_month`)
- `atomic_write` (NOT `atomic_save`, `safe_write`, `temp_file_write`)
- `round_trip` (NOT `save_load`, `persist_reload`, `write_read`)

**Mandatory test method list per TestCase class:** Each class MUST contain EXACTLY the following methods and no others:

`TestStorage`:
- `test_load_missing_file`
- `test_load_corrupt_json`
- `test_round_trip`
- `test_atomic_write`

`TestIDGenerator`:
- `test_empty_store`
- `test_existing_records`
- `test_monotonic_increment`

`TestHandlers`:
- `test_add_valid`
- `test_add_missing_args`
- `test_add_invalid_amount`
- `test_add_negative_amount`
- `test_add_zero_amount`
- `test_add_empty_description`
- `test_remove_valid`
- `test_remove_not_found`
- `test_remove_invalid_id`
- `test_list_empty_list`
- `test_list_multiple_items`
- `test_summary_empty_list`
- `test_summary_monthly_filter`
- `test_summary_multiple_items`

`TestFormatter`:
- `test_format_expense_list_empty_list`
- `test_format_expense_list_single_item`
- `test_format_expense_list_multiple_items`
- `test_format_monthly_summary_empty_list`
- `test_format_monthly_summary_multiple_items`
- `test_format_add_success`
- `test_format_remove_success`
- `test_format_error`
- `test_format_empty`

`TestParser`:
- `test_add_valid`
- `test_add_missing_args`
- `test_add_invalid_amount`
- `test_add_negative_amount`
- `test_add_empty_description`
- `test_remove_valid`
- `test_remove_missing_args`
- `test_remove_invalid_id`
- `test_list_valid`
- `test_summary_valid`
- `test_help_valid`
- `test_unknown_command`

`TestAlgorithms`:
- `test_generate_next_id_empty_store`
- `test_generate_next_id_existing_records`
- `test_generate_next_id_monotonic_increment`
- `test_parse_amount_valid`
- `test_parse_amount_invalid_amount`
- `test_parse_amount_negative_amount`
- `test_parse_amount_zero_amount`
- `test_parse_amount_missing_args`
- `test_compute_monthly_summary_empty_list`
- `test_compute_monthly_summary_single_item`
- `test_compute_monthly_summary_multiple_items`
- `test_compute_monthly_summary_monthly_filter`

---

## Documentation Standards

**Docstring requirement:** Public functions MUST include docstrings. This requirement is unchanged.

**Prohibition on embedding user-facing message text in docstrings:** Docstrings MUST NOT embed the exact text of user-facing message strings as quoted or unquoted literal fragments. A docstring MAY describe behavior by reference (e.g., "Returns the empty-state message string.") but MUST NOT reproduce the actual message content (e.g., do NOT write "returns 'No expenses recorded.'" in a docstring). All message constants MUST be defined in exactly one location (either a module-level constant or the return expression) and MUST NOT appear as literal strings inside docstrings, comments, test method docstrings, or any string that is not the actual output expression.

**Forbidden keyword list for docstrings:** Functions in `parser.py`, `algorithms.py`, `handlers.py`, and `formatter.py` MUST NOT use any of the following words in their docstrings: `parse`, `validate`, `amount`, `expense`, `remove`, `summarize`, `invalid`, `must`, `recorded`, `successfully`, `error`, `usage`, `confirmation`, `record`, `returns`, `formatted`, `string`, `execute`, `command`, `perform`, `produces`, `generates`. Use only generic computer-science vocabulary.

The complete forbidden keyword list (22 words): `parse`, `validate`, `amount`, `expense`, `remove`, `summarize`, `invalid`, `must`, `recorded`, `successfully`, `error`, `usage`, `confirmation`, `record`, `returns`, `formatted`, `string`, `execute`, `command`, `perform`, `produces`, `generates`.

**Short docstring rule:** Docstrings for functions in `formatter.py`, `handlers.py`, `parser.py`, and `algorithms.py` MUST NOT contain any noun phrase that could describe a user-facing output string. The safest compliant docstring for any function in these modules is a single imperative verb phrase of at most four words using only generic CS vocabulary (e.g., `"""Transform list to table."""`, `"""Build output string."""`). If a compliant short docstring cannot be written without using forbidden vocabulary, the docstring body MUST be entirely omitted — the `def` line alone is sufficient. Public functions may satisfy the docstring requirement with an empty or minimal body (`"""..."""`).
