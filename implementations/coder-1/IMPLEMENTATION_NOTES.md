# Implementation Notes: Coder 1

## Technology Choices
- Language: Go 1.21
- Key libraries/frameworks: Standard library only — `encoding/json`, `os`, `path/filepath`, `fmt`, `strconv`, `strings`, `sort`, `time`, `io`, `math/rand`, `testing`
- Rationale: Go is mandatory per tech-stack.md (MANDATORY directive). The standard library provides all primitives needed: JSON serialization, file I/O, atomic file operations via rename, and a strong testing framework.

## Module Breakdown
| Module/File | Spec Reference | Description |
|-------------|----------------|-------------|
| `cmd/expense-tracker/main.go` | Component: CLI Entry Point | Entry point — parses argv, creates storage, routes command, sets exit code |
| `internal/models/models.go` | DS-001 through DS-005 | All data structure types (ExpenseRecord, MonthlySummaryRecord, ParsedCommand, StorageConfig, CommandArguments subtypes) and error types (ParseError, StorageError, AppError) |
| `internal/algorithms/algorithms.go` | ALG-001, ALG-002, ALG-003 | GenerateNextID, ParseAmount, ComputeMonthlySummary — pure functions with no I/O |
| `internal/parser/parser.go` | Component: Argument Parser, API: ParseArgv | ParseArgv — parses raw argv into ParsedCommand; validates amount format and ID type |
| `internal/router/router.go` | Component: Command Router, API: Route | Route — dispatches ParsedCommand to the appropriate handler; contains help text constant |
| `internal/handlers/handlers.go` | Components: Add Handler, Remove Handler, List Handler, Summary Handler | AddExpense, RemoveExpense, ListExpenses, SummarizeExpenses — business logic with io.Writer output |
| `internal/storage/storage.go` | Component: Storage Layer, DS-004, DS-005, ALG-004 | Storage.Load, Storage.Save — JSON persistence with atomic write-then-rename; StorageConfig resolution |
| `internal/formatter/formatter.go` | Component: Display Formatter | FormatExpenseList, FormatMonthlySummary, FormatAddSuccess, FormatRemoveSuccess, FormatError, FormatEmpty — pure string formatting |

## Spec Ambiguities Encountered

### Ambiguity 1: Handler I/O model
- Spec location: `components.md` (I/O prohibition note) vs `api-surface.md` (interface signatures with `out, errOut` parameters)
- What was unclear: `components.md` says handlers "return their result to the CLI Entry Point" but `api-surface.md` defines handler interfaces with `io.Writer` parameters for output. These are two different models.
- Decision made: Followed the `api-surface.md` interface definition as authoritative. Handlers write to `io.Writer` parameters and return an error value. The CLI Entry Point handles exit codes. This matches the interface signatures exactly.
- Impact: All four handlers (AddExpense, RemoveExpense, ListExpenses, SummarizeExpenses) take `out io.Writer, errOut io.Writer` parameters.

### Ambiguity 2: "Too many decimal places" error message
- Spec location: ALG-002 in `algorithms.md` vs `api-surface.md` mandatory message constants
- What was unclear: ALG-002 specifies returning `ParseError("amount must have at most two decimal places")` for inputs with >2 decimal places, but `api-surface.md` does not list this as a separate error output — only `"amount must be a number (e.g., 9.99 or 10)."` is specified for invalid/non-numeric amounts.
- Decision made: Kept the more descriptive message `"amount must have at most two decimal places."` as specified in the algorithm definition, since it provides better user feedback.
- Impact: Users entering amounts like "9.999" see a specific message rather than the generic number format hint.

### Ambiguity 3: Formatter output trailing newline
- Spec location: `api-surface.md` (CLI Contract, list and summary outputs)
- What was unclear: The spec shows formatted table examples without specifying whether the output ends with a trailing newline. The handlers call `fmt.Fprintln` which adds one newline after the formatter's return value.
- Decision made: Formatter functions return strings without trailing newlines; the handlers call `fmt.Fprintln` to write the output, which adds a single trailing newline. This matches standard Unix CLI output conventions.
- Impact: All handlers use `fmt.Fprintln(out, formatter.FormatXxx(...))`.

### Ambiguity 4: Date column header alignment in list output
- Spec location: `api-surface.md` (list command output format)
- What was unclear: The spec specifies "ID: right-aligned integer" and "Amount: right-aligned" but does not explicitly state the alignment of "Date" and "Description" column headers. The sample output shows them left-aligned with spaces.
- Decision made: Date and Description columns are left-aligned; ID and Amount are right-aligned. This matches the visual appearance in the spec's sample output.
- Impact: `formatter.FormatExpenseList` uses `%*d` for ID, `%-*s` for Date and Description, `%*s` for Amount.

## Assumptions
1. The `rand.Int63()` call for temp file naming does not need to be seeded — Go 1.20+ auto-seeds `math/rand`. For Go 1.21, this is safe.
2. The `os.MkdirAll` with mode `0700` is appropriate for the storage directory — only the owner can read/write/execute.
3. Records are sorted by ID before storage write, ensuring stable ordering on disk.
4. When listing/summarizing, records are sorted by ID ascending in memory after loading — the sort in `handlers.go` handles any edge cases where on-disk order might differ.

## Known Limitations
1. No cleanup of orphaned temp files from interrupted writes at startup (cross-cutting.md mentions this is optional).
2. `math/rand` is used for temp file naming — this is non-cryptographic and acceptable for temp file names.
3. No `--debug` or `--verbose` flag implemented (cross-cutting.md says "Optional debug/verbose mode is permitted but not required").
4. The `AppError` type is defined but not used in the current implementation — all errors are either `ParseError` or `StorageError`. It's kept for future extensibility per the spec's error type definitions.
