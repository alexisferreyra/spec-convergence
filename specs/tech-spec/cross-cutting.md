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

**Error type implementation:** Error types (ParseError, StorageError, AppError) must be implemented as simple data-holding types in the models module. Each error type has exactly one field: `message` (a string). Additional methods required by the language's standard error interface are permitted (e.g., an `Error() string` method if the language mandates it for error protocol conformance), but no factory constructors, representation overrides, or extra fields may be added. No common base type is permitted — each error type is a standalone, independent definition. See `specs/tech-stack.md` for the language-specific error type implementation.

**Error message standards:**
- All error messages written to stderr (not stdout).
- User-facing messages are written in plain English.
- Error messages are prefixed with "Error: " as required by the Display Formatter interface.
- Usage hints omit the "Error: " prefix and show the command syntax instead.
- Internal error details (e.g., stack traces) are never shown to the user.

**Prohibition on non-spec defensive messages:** Implementations MUST NOT emit any error string that is not defined in this spec. Defensive runtime checks for conditions that are structurally impossible (e.g., impossible argument type after parsing, unreachable router branches) MUST be implemented using the language's standard assertion or panic mechanism — NOT as user-facing error messages with custom text. Any assertion failure that propagates to the user is caught by the unexpected-error handler and printed as `Unexpected error: <message>` — this is acceptable for unreachable code paths. Implementations MUST NOT define strings of the form `"internal error: ..."` or any string not present in the Mandatory Message Constants blocks in `api-surface.md`.

**Mandatory — `Error:` prefix scope:** The `Error: ` prefix (as produced by `FormatError`) applies ONLY to validation error messages, not-found errors, storage errors, and unknown-command errors. It MUST NOT be prepended to usage hint strings. Usage hints (lines beginning with `Usage: expense-tracker`) are written to stderr as-is, without any prefix modification. `FormatError` MUST NOT be called with a usage hint string as its argument.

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

**Test framework:** The test suite MUST use the language's standard testing framework (see `specs/tech-stack.md`). Tests MUST be grouped by component, with exactly one test group (class, suite, or file, depending on the language) per major component. The suite MUST be runnable with a single command from the workspace root.

**Test groups and scenarios:** Tests MUST be grouped by component. Each group MUST cover the canonical scenario vocabulary listed below. The exact test function/method naming convention for the implementation language is specified in `specs/tech-stack.md`.

Canonical scenario vocabulary (no synonyms permitted):
- `MissingFile` — storage: file does not exist at all
- `CorruptJSON` — storage: file exists but has invalid/unparseable content
- `MissingArgs` — parser: required arguments omitted
- `InvalidAmount` — non-numeric or otherwise unparseable amount string
- `NegativeAmount` — amount that is less than or equal to zero
- `ZeroAmount` — amount equal to exactly zero
- `EmptyDescription` — description is empty or whitespace-only
- `InvalidID` — ID that is not a positive integer
- `NotFound` — remove: ID that does not exist in the expense list
- `EmptyList` — list/summary: no records exist
- `SingleItem` — list/summary/formatter: exactly one record
- `MultipleItems` — list/summary/formatter: two or more records
- `MonthlyFilter` — summary: records spanning multiple months
- `AtomicWrite` — storage: write succeeds atomically; interrupted write leaves prior state intact
- `RoundTrip` — storage: save followed by load produces the original data

**Mandatory scenario coverage:** The following scenarios MUST be covered per component. For each scenario listed, at least one test function/method must exercise it:

Storage: `MissingFile`, `CorruptJSON`, `RoundTrip`, `AtomicWrite`
IDGenerator: `EmptyList` (no prior records), `MultipleItems` (existing records), monotonic increment (no ID reuse after delete)
Handlers: `AddExpense` — valid, `MissingArgs`, `InvalidAmount`, `NegativeAmount`, `ZeroAmount`, `EmptyDescription`; `RemoveExpense` — valid, `NotFound`, `InvalidID`; `ListExpenses` — `EmptyList`, `MultipleItems`; `SummarizeExpenses` — `EmptyList`, `MonthlyFilter`, `MultipleItems`
Formatter: `FormatExpenseList` — `EmptyList`, `SingleItem`, `MultipleItems`; `FormatMonthlySummary` — `EmptyList`, `MultipleItems`; `FormatAddSuccess`, `FormatRemoveSuccess`, `FormatError`, `FormatEmpty`
Parser (`ParseArgv`): add — valid, `MissingArgs`, `InvalidAmount`, `NegativeAmount`, `EmptyDescription`; remove — valid, `MissingArgs`, `InvalidID`; list — valid; summary — valid; help — valid; unknown command
Algorithms: `GenerateNextID` — empty store, existing records, monotonic increment; `ParseAmount` — valid, `InvalidAmount`, `NegativeAmount`, `ZeroAmount`, `MissingArgs`; `ComputeMonthlySummary` — `EmptyList`, `SingleItem`, `MultipleItems`, `MonthlyFilter`

---

## Documentation Standards

**Documentation requirement:** Public API members (functions, types, and methods) MUST include a brief documentation comment describing their purpose.

**Prohibition on embedding user-facing message text in documentation comments:** Documentation comments MUST NOT embed the exact text of user-facing message strings as quoted literal fragments. A comment MAY describe behavior by reference (e.g., "returns the empty-state message") but MUST NOT reproduce the actual message content. All message constants MUST be defined in exactly one location and MUST NOT appear as literal strings inside documentation comments or test descriptions.
