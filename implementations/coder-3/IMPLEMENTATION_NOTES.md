# Implementation Notes: Coder 3

## Technology Choices
- Language: Go 1.21
- Key libraries/frameworks: Standard library only — `encoding/json` (storage), `os` (filesystem, env, exit), `path/filepath` (path construction), `fmt` (formatting), `strconv` (numeric parsing), `strings` (trimming), `sort` (sorting), `time` (date), `io` (writer abstraction), `testing` (unit tests), `math/rand` (temp file suffix)
- Rationale: Go is mandated by tech-stack.md (MANDATORY directive). The standard library provides all necessary primitives, and Go's explicit error handling, strong typing, and `io.Writer` interfaces make it natural to build a testable, component-isolated CLI with no third-party dependencies.

## Module Breakdown
| Module/File | Spec Reference | Description |
|-------------|---------------|-------------|
| `cmd/expense-tracker/main.go` | Component: CLI Entry Point | Wires storage config, calls ParseArgv, calls Route, calls os.Exit with appropriate code |
| `internal/models/models.go` | DS-001–DS-005, error types | All data structures: ExpenseRecord, MonthlySummaryRecord, ParsedCommand, CommandArguments subtypes, StorageConfig, StorageFileSchema, ParseError, StorageError, AppError, helper functions FormatAmountCents and MonthName |
| `internal/models/platform.go` | NFR-001, DS-004 | Platform-native path separator constant |
| `internal/algorithms/algorithms.go` | ALG-001, ALG-002, ALG-003 | Pure functions: GenerateNextID, ParseAmount, ComputeMonthlySummary; all helpers unexported |
| `internal/storage/storage.go` | Component: Storage Layer, ALG-004, DS-005 | Storage struct with Load and Save; atomic write via temp-file-then-rename; JSON serialization with amount as decimal string |
| `internal/formatter/formatter.go` | Component: Display Formatter | Six public pure functions: FormatExpenseList, FormatMonthlySummary, FormatAddSuccess, FormatRemoveSuccess, FormatError, FormatEmpty |
| `internal/parser/parser.go` | Component: Argument Parser | ParseArgv function dispatching on command name; validates structure and delegates amount parsing to algorithms.ParseAmount |
| `internal/handlers/handlers.go` | Components: Add, Remove, List, Summary Handlers | AddExpense, RemoveExpense, ListExpenses, SummarizeExpenses; all accept io.Writer parameters for testability; no direct os.Stdout/os.Stderr writes |
| `internal/router/router.go` | Component: Command Router | Route function switching on command name; helpText constant for exact help output |
| `internal/algorithms/algorithms_test.go` | Testing: Algorithms | Table-driven tests for GenerateNextID, ParseAmount, ComputeMonthlySummary |
| `internal/storage/storage_test.go` | Testing: Storage | MissingFile, CorruptJSON, RoundTrip, AtomicWrite, subdirectory creation |
| `internal/formatter/formatter_test.go` | Testing: Formatter | All six public formatter functions |
| `internal/parser/parser_test.go` | Testing: Parser | All commands including edge cases: MissingArgs, InvalidAmount, NegativeAmount, ZeroAmount, EmptyDescription, InvalidID, unknown command |
| `internal/handlers/handlers_test.go` | Testing: Handlers | AddExpense (valid, zero amount, negative, missing description), RemoveExpense (valid, NotFound), ListExpenses (EmptyList, MultipleItems), SummarizeExpenses (EmptyList, MonthlyFilter, MultipleItems) |

## Spec Ambiguities Encountered

### Ambiguity 1: StorageConfig.StorageFile() as method vs field
- Spec location: DS-004 — `storage_file` described as "read-only property, public"
- What was unclear: Go has no property syntax; the spec says this must be a "public read-only property computed as platform-native join." It could be implemented as a public field set at construction or as a method.
- Decision made: Implemented as a public method `StorageFile() string` on `StorageConfig`. This is idiomatic Go and satisfies "computed as platform-native join" and "read-only" (no setter).
- Impact: `storage.go` calls `s.config.StorageFile()` as a method call.

### Ambiguity 2: "Error: " prefix for error messages in main vs formatter
- Spec location: CLI Contract — all stderr messages MUST be `Error: <message>`; cross-cutting.md — "All stderr messages prefixed with 'Error: ' (via FormatError)"; but usage hints must omit the prefix.
- What was unclear: The parser returns both usage-hint messages (e.g., `Usage: expense-tracker add ...`) and error messages (e.g., `amount must be a number...`). Both are `ParseError` values but only error messages get the "Error: " prefix.
- Decision made: In `main.go`, check if the ParseError message starts with "Usage:" — if so, print it verbatim; otherwise, wrap it with `formatter.FormatError`. This matches the spec's distinction between usage hints and error messages.
- Impact: `main.go` has an `isUsageHint` helper function.

### Ambiguity 3: io.Writer injection for handlers vs direct os.Stdout
- Spec location: Component: Add Handler — "I/O prohibition: This handler MUST NOT call print() or write to stdout or stderr directly. It returns its result to the CLI Entry Point."
- What was unclear: The spec says handlers must not write directly but pass results to CLI Entry Point. However, the handler interfaces in api-surface.md (`AddExpense(description, amount, store, out, errOut) -> error`) take `out` and `errOut` writers, suggesting handlers do write via those writers rather than returning strings.
- Decision made: Handlers accept `io.Writer` parameters and write via them (consistent with the interface signatures in api-surface.md). The CLI Entry Point passes `os.Stdout`/`os.Stderr` as the writer arguments. This satisfies both "no direct writes" (no `os.Stdout.Write` in handlers) and the interface signature.
- Impact: All handler functions take `io.Writer` parameters; tests use `bytes.Buffer` for capturing output.

### Ambiguity 4: Remove handler with invalid (zero/negative) ID
- Spec location: FR-003, Component: Remove Handler error conditions
- What was unclear: The spec defines an error for "ID not found" but doesn't explicitly define behavior in the Remove Handler when the ID is syntactically invalid (zero/negative) — this is expected to be caught by the Argument Parser first, making it unreachable in the handler.
- Decision made: The Remove Handler still returns an error for ID <= 0 (not-found path will naturally fail since no record has ID <= 0). The parser already blocks such inputs, so this is defensive.
- Impact: `handlers_test.go` includes a test for ID=0 which exercises the not-found path.

### Ambiguity 5: StorageConfig filename constant
- Spec location: DS-004 — `filename: String // compile-time constant`
- What was unclear: The spec doesn't specify what the filename should be; only that it's a compile-time constant.
- Decision made: Used `"expenses.json"` as the filename — consistent with the JSON serialization format described in the storage contract.
- Impact: All storage files are named `expenses.json` in the storage directory.

## Assumptions

1. The `last_id` field in the storage file is always written even when the expense list is empty, preserving monotonic ID guarantees across sessions.
2. Temp files from interrupted writes are not explicitly cleaned up on startup (the spec mentions this as optional in cross-cutting.md) — they will be rare enough to not matter in practice.
3. The `go.mod` file has zero `require` entries, satisfying the MANDATORY constraint of no third-party packages.
4. The `math/rand` package (used for temp file suffix generation) is standard library and acceptable per the MANDATORY constraint.
5. Amount parsing rejects inputs like "9.999" (more than two decimal places) — this is mandated by the spec's resolved constraint on amount precision.

## Known Limitations

1. No explicit startup cleanup of leftover temp files — spec marks this as optional.
2. The summary command's total verification (sum of monthly totals = sum of all individual amounts) is algorithmic and mathematically guaranteed by the implementation but not independently verified at runtime.
3. Windows atomic rename (`os.Rename`) may not be strictly atomic if the target file is locked by another process, but this is a documented limitation for Go on Windows and noted as "best-effort" in the spec.
