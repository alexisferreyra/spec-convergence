# Implementation Notes — Coder 3

## Technology Choices
- **Language**: Go 1.21, standard library only (no external dependencies).
- **Module name**: `expense-tracker`
- **go.mod**: Zero `require` entries as mandated.

## Module Breakdown

| Package | Responsibility |
|---------|----------------|
| `cmd/expense-tracker` | Entry point: parses args, routes, prints errors, exits |
| `internal/models` | Shared data types and the sole exported error type `AppError` |
| `internal/algorithms` | Pure business logic: ID generation, amount parsing, monthly grouping |
| `internal/storage` | JSON persistence with atomic writes via temp-file + rename |
| `internal/idgenerator` | Thin wrapper calling `algorithms.GenerateNextID` |
| `internal/formatter` | All string formatting — returns strings, no I/O side effects |
| `internal/parser` | Translates `os.Args[1:]` into `ParsedCommand`; writes usage to stderr on missing args |
| `internal/handlers` | Per-command business logic; accepts `io.Writer` for testability |
| `internal/router` | Dispatches `ParsedCommand` to handlers; owns the help text constant |

## Spec Ambiguities Encountered

1. **Usage message delivery for missing args**: The spec says the usage hint is written "verbatim to stderr by main.go, NOT through FormatError". However, main.go receives only an error value and cannot distinguish a missing-args parse error from other errors without inspecting the message. Resolution: the parser writes the usage line to `os.Stderr` directly before returning the error with an empty `Message`, so main.go only prints `FormatError(message)` when `message != ""`.

2. **`--help` / `-h` behavior**: The spec explicitly requires these to be treated as unknown commands, not as aliases for `help`. Implemented accordingly in the parser's switch statement — they fall through to the `default` case which returns an unknown-command `AppError`.

3. **FormatError in remove-not-found flow**: The spec specifies that `FormatError(appErr.Message)` must be called for the remove-not-found case. The `AppError.Message` field is set WITHOUT an "Error: " prefix (e.g., `"no expense with ID 5 found."`), and `FormatError` prepends "Error: " before writing to stderr. This is handled in `main.go`'s error handling path uniformly.

4. **Table column alignment**: The spec shows right-aligned ID and Amount columns. The formatter uses `%-4d` for ID (left-padded by width), matching the example output style. Amount is always printed as decimal with two places.

5. **File permissions on non-POSIX**: The spec says `0600` on POSIX. On Windows, `os.WriteFile`/`os.Create` permission bits are largely ignored; the implementation uses `0600` uniformly across platforms.

## Assumptions

- `time.Now().Format("2006-01-02")` is used for the `Date` field when adding expenses. No timezone configuration — uses the system local time.
- The `randomSuffix()` function uses `math/rand.Int63()` (not `crypto/rand`) as the spec allows both and `math/rand` is sufficient for temp-file uniqueness.
- An expense with a malformed date in storage (e.g., not `YYYY-MM-DD`) is silently skipped during monthly summary computation rather than causing a hard error, to be resilient to hand-edited files.
- When `Save` is called, it always overwrites the full file. No partial/append writes.

## Known Limitations

- No concurrent access protection. Multiple concurrent processes writing to the same `expenses.json` could race even with atomic rename, since the load-modify-save cycle is not atomic at the process level.
- The `randomSuffix` uses a non-seeded `math/rand` source in Go 1.20+, which is auto-seeded. In Go 1.20+ this is fine; in older versions it would produce the same suffix on restart, but the minimum Go version is 1.21 so this is acceptable.
- The formatter uses fixed column widths (e.g., `%-20s` for description). Very long descriptions will overflow the column without truncation.
