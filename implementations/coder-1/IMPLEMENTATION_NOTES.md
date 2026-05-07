# Implementation Notes — Coder 1

## Technology Choices

- **Language**: Go 1.21 (standard library only, zero third-party dependencies)
- **Amount representation**: `int64` cents internally; decimal string (e.g. `"4.50"`) in JSON storage
- **Atomic writes**: Write to temp file, `Sync()`, then `Rename()` for crash safety
- **Storage location**: `$HOME/.expense-tracker/expenses.json` (POSIX) or `%APPDATA%\expense-tracker\expenses.json` (Windows)

## Module Breakdown

| Package | Responsibility |
|---------|---------------|
| `cmd/expense-tracker` | Entry point; parses args, invokes router, handles exit codes |
| `internal/models` | Core data structures (`ExpenseRecord`, `ParsedCommand`, `AppError`, argument types) |
| `internal/algorithms` | Pure computation: `GenerateNextID`, `ParseAmount`, `ComputeMonthlySummary` |
| `internal/storage` | JSON file persistence with atomic writes; `Load`/`Save` interface |
| `internal/idgenerator` | Thin delegation to `algorithms.GenerateNextID` |
| `internal/formatter` | String formatting for all output; no I/O, returns strings only |
| `internal/parser` | CLI argument parsing via `ParseArgv`; validates inputs and returns typed arguments |
| `internal/handlers` | Business logic for each command; injects `io.Writer` and `*storage.Storage` |
| `internal/router` | Dispatches `ParsedCommand` to the right handler; single `Route` export |

## Spec Ambiguities Encountered

1. **`add` argument ordering for validation**: The spec lists error precedence as: missing args → absent/whitespace amount (BEFORE non-numeric) → non-numeric → more than 2 decimals → zero/negative → empty description. Followed this exact ordering in `parseAdd`.

2. **Usage hints vs. error messages**: "Usage: ..." lines must NOT be prefixed with `Error:`. Implemented a `isUsageHint` helper in `main.go` to distinguish these from error messages.

3. **`FormatError` call for remove NotFound**: The spec explicitly states `FormatError` MUST be called and the result written to `io.Writer` for the "not found" case. Implemented this in the router's remove branch.

4. **`Route` single `io.Writer` parameter**: The spec forbids a second `errWriter`. All output (success and error messages) goes to the single `w` parameter. Error messages for known error conditions are formatted and written to `w` by the router/handlers, not to stderr.

5. **Help text exact format**: Reproduced the exact character-for-character help text as specified, including spacing in the commands table.

## Assumptions

- The `add` command validates empty/whitespace-only descriptions AFTER validating the amount, matching the spec's error precedence ordering.
- The `SummarizeExpenses` handler always delegates to `algorithms.ComputeMonthlySummary` with no local grouping logic.
- Storage errors use the template `"storage file contains invalid data: {detail}"` for all storage-layer failures.
- `ParseAmount` with a whitespace-only string returns the "amount must be a number" error (treated as absent).
- The `idgenerator` package is a thin wrapper per spec; actual logic lives in `algorithms`.

## Known Limitations

- No concurrent access protection (file locking). Simultaneous writes from multiple processes could corrupt data.
- The `atomicWrite` function uses a simple random suffix for temp file naming; very low but non-zero collision probability.
- The `add` command assigns today's date automatically; there is no way to specify a custom date via CLI.
- Storage validation is inline in `Load()` per spec; very complex storage files may produce verbose error messages.
