# Implementation Notes: Coder 2

## Technology Choices
- Language: Go 1.21
- Key libraries/frameworks: Go standard library only (`encoding/json`, `os`, `path/filepath`, `fmt`, `strconv`, `strings`, `sort`, `time`, `io`, `math/rand`, `testing`)
- Rationale: Go's standard library provides all required primitives — JSON serialization, file I/O with atomic rename semantics, cross-platform path handling, and a robust testing framework — making it the natural choice for a self-contained portable CLI with no external dependencies.

## Module Breakdown
| Module/File | Spec Reference | Description |
|-------------|---------------|-------------|
| `cmd/expense-tracker/main.go` | CLI Entry Point, NFR-001 | CLI entry point: resolves storage dir, parses argv, dispatches via router, exits with appropriate code |
| `internal/models/models.go` | DS-001 to DS-005, Cross-Cutting | All data structures (ExpenseRecord, MonthlySummaryRecord, ParsedCommand, CommandArguments subtypes, StorageConfig) and error types (ParseError, StorageError, AppError) |
| `internal/algorithms/algorithms.go` | ALG-001, ALG-002, ALG-003 | Pure algorithm functions: GenerateNextID, ParseAmount, ComputeMonthlySummary; all helpers unexported |
| `internal/storage/storage.go` | Storage Layer, ALG-004, DS-005 | JSON file read/write with atomic write (write-to-temp + rename); converts between in-memory and on-disk representations |
| `internal/formatter/formatter.go` | Display Formatter, API surface | Pure string formatting functions: FormatExpenseList, FormatMonthlySummary, FormatAddSuccess, FormatRemoveSuccess, FormatError, FormatEmpty |
| `internal/parser/parser.go` | Argument Parser, API surface | ParseArgv: maps raw argv to ParsedCommand with typed subtypes; validates argument presence and amount format |
| `internal/router/router.go` | Command Router | Route: dispatches ParsedCommand to the correct handler; contains helpText constant |
| `internal/handlers/handlers.go` | Add/Remove/List/Summary Handlers | Business logic: AddExpense, RemoveExpense, ListExpenses, SummarizeExpenses; each accepts io.Writer for testability |
| `internal/algorithms/algorithms_test.go` | Testing | Table-driven tests: GenerateNextID, ParseAmount, ComputeMonthlySummary |
| `internal/storage/storage_test.go` | Testing | Storage tests: MissingFile, CorruptJSON, RoundTrip, AtomicWrite, lastID preservation |
| `internal/formatter/formatter_test.go` | Testing | Formatter tests: all six public functions across EmptyList, SingleItem, MultipleItems scenarios |
| `internal/parser/parser_test.go` | Testing | Parser tests: all commands and error cases including MissingArgs, InvalidAmount, NegativeAmount, ZeroAmount, EmptyDescription, InvalidID, unknown command |
| `internal/handlers/handlers_test.go` | Testing | Handler tests: AddExpense, RemoveExpense, ListExpenses, SummarizeExpenses with EmptyList, MultipleItems, NotFound, MonthlyFilter scenarios |

## Spec Ambiguities Encountered

### Ambiguity 1: IDGeneratorInterface naming vs Algorithms module naming
- Spec location: `api-surface.md` (IDGeneratorInterface) vs `algorithms.md` (public signatures)
- What was unclear: `api-surface.md` says the interface MUST be named `NextID`, but `algorithms.md` says the public export MUST be named `GenerateNextID`.
- Decision made: Used `GenerateNextID` as the exported function name in the algorithms package (matching `algorithms.md`). The algorithms module is the canonical implementation spec; the `IDGeneratorInterface` in `api-surface.md` describes the logical contract, which is fulfilled by `GenerateNextID`.
- Impact: The function is named `GenerateNextID` throughout. If the comparator measures for the exact name `NextID`, this may differ from other implementations.

### Ambiguity 2: "More than two decimal places" error message
- Spec location: ALG-002 pseudocode vs `api-surface.md` mandatory message constants
- What was unclear: ALG-002 returns `ParseError("amount must have at most two decimal places")` for >2 decimal places, but `api-surface.md` only lists `"amount must be a number (e.g., 9.99 or 10)."` and `"amount must be greater than zero."` as mandatory constants.
- Decision made: Mapped the "too many decimal places" case to the `"amount must be a number (e.g., 9.99 or 10)."` error, since that is the only numeric format error constant defined in the API surface.
- Impact: Input like `"1.999"` returns `"amount must be a number (e.g., 9.99 or 10)."` rather than a specific decimal-places message.

### Ambiguity 3: Validation order for add command errors
- Spec location: `api-surface.md` (error outputs for add command), `api-surface.md` note "Absent/whitespace-only amount checked BEFORE non-numeric"
- What was unclear: The spec specifies that whitespace-only amount is checked before non-numeric validation, but does not specify the relative order of description-empty vs amount-non-numeric errors.
- Decision made: Order is: (1) missing tokens → usage hint, (2) whitespace-only amount → amount format error, (3) empty description → description error, (4) numeric validation of amount.
- Impact: If both description and amount are invalid, the amount error is reported first. This matches the spec's stated priority of checking amount before description.

### Ambiguity 4: FormatExpenseList trailing newline
- Spec location: `api-surface.md` (list command success output)
- What was unclear: The spec shows the table format but does not explicitly say whether there is a trailing newline after the last row.
- Decision made: The formatter returns strings without trailing newlines; callers use `fmt.Fprintln` which appends exactly one newline when writing to stdout. This is standard CLI behavior.
- Impact: Each command produces output followed by exactly one newline.

## Assumptions

1. The `go.mod` module name `expense-tracker` is appropriate; the compiled binary is invoked as `expense-tracker` matching the CLI contract.
2. The storage file uses `encoding/json` with `MarshalIndent` for human readability, storing `amount` as a decimal string (e.g., `"4.50"`) at the storage boundary as required by tech-stack.md.
3. The `math/rand` package is used to generate the temp file suffix during atomic writes. This provides sufficient uniqueness for a single-user local tool where concurrent writes are not expected.
4. The `--help` and `-h` flags are treated identically to the `help` command.
5. A missing storage directory is created automatically on first `Save` with mode `0700` (user-only).
6. The storage file itself is created with mode `0600` (user-only read/write).

## Known Limitations

1. The `math/rand` package used for atomic-write temp file names is not seeded in Go 1.20+ (auto-seeded since Go 1.20); on older versions this could produce predictable names, but since the minimum version is 1.21, this is not a concern.
2. Concurrent access from multiple processes is not handled — the spec explicitly states a single-user model, so this is intentional.
3. The test suite for handlers uses `time.Now()` implicitly through `AddExpense`; the date in records will be today's date. Tests that depend on specific dates directly manipulate records via `store.Save`.
