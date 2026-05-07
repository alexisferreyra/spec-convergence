# Implementation Notes — Coder 2

## Technology Choices

- **Language**: Go 1.21, standard library only
- **No external dependencies**: `go.mod` has zero `require` entries
- **JSON storage**: `encoding/json` with atomic write pattern (write to temp file, sync, rename)
- **Amount representation**: `int64` cents internally; decimal strings in JSON (e.g., "4.50")

## Module Breakdown

| Package | Responsibility |
|---------|---------------|
| `cmd/expense-tracker` | Entry point: parses args, calls router, handles exit codes |
| `internal/models` | All data structures and `AppError` |
| `internal/algorithms` | `GenerateNextID`, `ParseAmount`, `ComputeMonthlySummary` |
| `internal/storage` | Atomic file I/O, JSON serialization with `storageFile` intermediary |
| `internal/idgenerator` | `NextID` wrapper delegating to `algorithms.GenerateNextID` |
| `internal/formatter` | 6 pure string formatting functions |
| `internal/parser` | `ParseArgv` with unexported `usageError` sentinel type |
| `internal/handlers` | 4 handler functions; `SummarizeExpenses` calls `algorithms.ComputeMonthlySummary` |
| `internal/router` | `Route` (sole export); dispatches parsed command to handlers |

## Spec Ambiguities Encountered

1. **Router error output destination**: The spec says "All output (success and error) goes to single `w`" and "CLI entry point passes `os.Stdout`". However, the `remove not-found` error needs to exit with code 1. Resolved by having the router write the formatted error to `w` (stdout) and return the error so `main` can exit with the correct code without double-printing.

2. **Table column alignment**: The spec describes `ID   Date        Description          Amount` with "right-aligned ID". Implemented with `%4d` for right-aligned integer IDs and `%4s` for the header.

3. **`--help` and `-h` treatment**: Spec is explicit that these are unknown commands, not help aliases. Implemented in the `default` case of `ParseArgv` switch.

4. **Empty description check order**: Parser checks `args < 2` (usage error) before checking empty description — a whitespace-only description with an amount provided correctly returns `"description must not be empty."`.

## Assumptions

- Date is always set to today's date at add time using `time.Now().Format("2006-01-02")`
- The `remove` command writes error output to stdout (via `w`), consistent with the single-writer contract
- Storage file permissions on POSIX: 0600 (read/write for owner only)
- Directory created with 0700 if it doesn't exist
- `atomicWrite` uses `rand.Uint32()` for temp file suffix (sufficient for single-process use)

## Known Limitations

- No concurrent access protection (file-level locking not implemented)
- The `rand` package is used without seeding for the temp file suffix — in Go 1.20+ the global random is auto-seeded, so this is safe
- Amount parsing uses `strconv.ParseFloat` which may have floating-point precision issues for very large amounts; mitigated by rounding with `+0.5` in the cents conversion
