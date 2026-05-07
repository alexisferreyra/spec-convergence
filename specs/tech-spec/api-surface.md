# API Surface

---

## Interface: CLI Contract (External — User to Application)

The application is invoked as a single executable. The command syntax follows a sub-command pattern. All commands share the same executable name (referred to here as `expense-tracker`).

### Command: add

```
expense-tracker add <description> <amount>
```

| Parameter     | Type              | Required | Description                                          |
|---------------|-------------------|----------|------------------------------------------------------|
| description   | Quoted string     | Yes      | Free-text label for the expense. Must not be empty.  |
| amount        | Decimal number    | Yes      | Monetary amount. Must be > 0.00. Max 2 decimal places.|

**Argument parsing rule:** The `<description>` argument is a single positional argv token. Users must quote multi-word descriptions at the shell level (e.g., `expense-tracker add "Morning coffee" 4.50`). The parser receives `description` as one string token (`os.Args[2]`) and `amount` as a separate string token (`os.Args[3]`). Do not implement a last-token heuristic that splits multiple argv tokens into description + amount — this is explicitly prohibited.

Success output (to stdout):
```
Expense added successfully (ID: {id})
```

**Error message formatting policy:** The period shown at the end of each error message is part of the message content. All error message strings MUST end with a period exactly as shown in this spec. The `Error: ` prefix MUST appear in the final output written to stderr. Implementations may store messages with or without the `Error: ` prefix internally, but the complete string written to stderr MUST be `Error: <message>` where `<message>` ends with a period. Example: the string written to stderr must be `Error: amount must be a number (e.g., 9.99 or 10).` — not `Error: amount must be a number (e.g., 9.99 or 10)` (missing period) and not `amount must be a number (e.g., 9.99 or 10).` (missing `Error: ` prefix).

Error outputs (to stderr):
- Missing description or amount: `Usage: expense-tracker add <description> <amount>`
  - Note: `Usage:` MUST be capitalized exactly as shown. Lowercase `usage:` is not acceptable.
  - **Mandatory — usage hints bypass `FormatError`:** The `Usage:` hint string shown above MUST be written to stderr exactly as shown — it MUST NOT be passed through `FormatError` and MUST NOT be prefixed with `Error: `. A wrong-argument condition writes the usage hint string verbatim to stderr and exits with code 1. It does NOT wrap the usage hint in `FormatError`.
- Absent or whitespace-only amount (checked BEFORE the non-numeric check): `Error: amount must be a number (e.g., 9.99 or 10).`
- Zero or negative amount: `Error: amount must be greater than zero.`
- Empty description: `Error: description must not be empty.`
- Non-numeric amount: `Error: amount must be a number (e.g., 9.99 or 10).`
- Amount with more than two decimal places (checked AFTER confirming the input is a parseable number, BEFORE the range check): `Error: amount must have at most two decimal places.`

**Mandatory Message Constants — `add` command:** Implementations MUST use the following string constants verbatim. Coders MUST copy them exactly, including the trailing period. The `Error: ` prefix is applied by `format_error` at output time and is NOT part of these constants:

```
"amount must be a number (e.g., 9.99 or 10)."
"amount must be greater than zero."
"description must not be empty."
"amount must have at most two decimal places."
```

Exit codes: 0 on success, 1 on error.

---

### Command: list

```
expense-tracker list
```

| Parameter | Type | Required | Description      |
|-----------|------|----------|------------------|
| (none)    | —    | —        | No arguments.    |

Success output (to stdout) when expenses exist — aligned table:
```
ID   Date        Description          Amount
1    2026-03-01  Coffee               1.50
2    2026-03-10  Office lunch         12.00
```

Column ordering: ID, Date, Description, Amount.
- ID column: right-aligned integer.
- Date column: ISO-8601 date (YYYY-MM-DD).
- Description column: left-aligned string.
- Amount column: right-aligned, always two decimal places, no currency symbol.

Success output when no expenses exist:
```
No expenses recorded.
```

**Mandatory Message Constant — `list` command empty state:** The following string constant MUST be used verbatim. Coders MUST copy it exactly, including the trailing period:

```
"No expenses recorded."
```

Exit codes: 0 in all cases (empty list is not an error).

---

### Command: remove

```
expense-tracker remove <id>
```

| Parameter | Type            | Required | Description                           |
|-----------|-----------------|----------|---------------------------------------|
| id        | Positive integer| Yes      | The unique ID of the expense to delete.|

Success output (to stdout):
```
Expense {id} removed successfully.
```

Error outputs (to stderr):
- Missing ID: `Usage: expense-tracker remove <id>`
  - Note: `Usage:` MUST be capitalized exactly as shown. Lowercase `usage:` is not acceptable.
  - **Mandatory — usage hints bypass `FormatError`:** The `Usage:` hint string shown above MUST be written to stderr exactly as shown — it MUST NOT be passed through `FormatError` and MUST NOT be prefixed with `Error: `. A wrong-argument condition writes the usage hint string verbatim to stderr and exits with code 1. It does NOT wrap the usage hint in `FormatError`.
- ID not found: `Error: no expense with ID {id} found.`
  — The `AppError.Message` field MUST be set to `fmt.Sprintf("no expense with ID %d found.", id)` per the assembly constraint below. `FormatError` is then called on that message to produce `"Error: no expense with ID <id> found."`, which is written to the io.Writer. The `"Error: "` prefix MUST NOT be embedded in the `fmt.Sprintf` template string or in `AppError.Message` — it is applied exclusively by `FormatError` at output time.
- Non-integer or non-positive ID: `Error: ID must be a positive integer.`

**Assembly constraint for ID-not-found error message:** The error message for a missing ID MUST be assembled as a single `fmt.Sprintf` expression. The partial string literal `"no expense with ID"` MUST NOT appear as a separate constant, variable, or string concatenation operand anywhere in the codebase. The complete message including the ID value and trailing period MUST be produced in one step: `fmt.Sprintf("no expense with ID %d found.", id)`.

**Mandatory — `FormatError` is required for remove not-found output:** The `RemoveExpense` handler MUST pass the `AppError.Message` value through `FormatError` before writing to the `io.Writer`. The string written to the writer MUST be `"Error: no expense with ID <id> found.\n"`. Implementations that write `"no expense with ID <id> found.\n"` (without the `Error: ` prefix) are non-conformant.

**Mandatory Message Constant — `remove` command:** The following string constant MUST be used verbatim (see also the Mandatory Message Constants block in the `add` command). Coders MUST copy it exactly, including the trailing period. The `Error: ` prefix is applied by `format_error` at output time and is NOT part of this constant:

```
"ID must be a positive integer."
```

Exit codes: 0 on success, 1 on error.

---

### Command: summary

```
expense-tracker summary
```

| Parameter | Type | Required | Description   |
|-----------|------|----------|---------------|
| (none)    | —    | —        | No arguments. |

Success output (to stdout) when expenses exist:
```
Month         Year    Total
January       2026    45.75
February      2026    120.00
March         2026    13.50
```

Column ordering: Month, Year, Total.
- Month column: full month name (e.g., "January"), left-aligned.
- Year column: four-digit integer, right-aligned.
- Total column: right-aligned, always two decimal places, no currency symbol.
- Rows sorted chronologically ascending (oldest month first).

Success output when no expenses exist:
```
No expense data to summarize.
```

**Mandatory Message Constant — `summary` command empty state:** The following string constant MUST be used verbatim. Coders MUST copy it exactly, including the trailing period:

```
"No expense data to summarize."
```

Exit codes: 0 in all cases.

---

### Command: help (implicit)

```
expense-tracker help
expense-tracker    (invoked with no arguments)
```

Output: Written to stdout. Exit code 0.

The `help` command MUST output EXACTLY the following text — character-for-character:
```
Usage: expense-tracker <command> [arguments]

Commands:
  add <description> <amount>   Add a new expense
  list                         List all expenses
  remove <id>                  Remove an expense by ID
  summary                      Show monthly expense summary
  help                         Show this help message
```

This output MUST match character-for-character. The two-space indent before each command, the column alignment between command syntax and description, and the exact capitalization of each description are all mandatory. Any deviation (different indentation, different wording, different capitalization) is a spec violation.

**Mandatory rule — bare invocation output:** When the program is invoked with no arguments, it MUST print the help text (identical to the output of `expense-tracker help`) to stdout and exit with code 0. It MUST NOT print any additional line such as `"Run 'expense-tracker help' for usage."`, `"Use --help for more information."`, or any other supplementary hint line after the help text. The output MUST consist of exactly the lines defined in the help text specification above and nothing else. The total line count of the bare-invocation output MUST equal the total line count of the `help` subcommand output.

**Mandatory rule — --help and -h are NOT recognized command aliases:** The only valid top-level token that produces help output is `help` (the literal string). The flag forms `--help` and `-h` are NOT recognized command aliases and MUST NOT be treated as synonyms for the `help` command. If the user invokes `expense-tracker --help` or `expense-tracker -h`, the application MUST treat these as unknown commands and respond identically to any other unknown command: write `Error: unknown command '--help'. Run 'expense-tracker help' for usage.` (substituting the actual token) to stderr and exit with code 1. The command router checks the first positional argument against the set {`add`, `list`, `remove`, `summary`, `help`} only. Any token not in this set — including `--help`, `-h`, `--version`, or any other flag-style input — falls through to the unknown-command handler.

---

### Command: unknown (error)

When the user invokes the application with a command name that is not one of `add`, `list`, `remove`, `summary`, `help`, the application MUST write the following to stderr and exit with code 1:

**Mandatory — exhaustive set of recognized commands:** The command router MUST recognize EXACTLY the following five command tokens: `add`, `list`, `remove`, `summary`, `help`. Any other token — including flag-style inputs such as `--help`, `-h`, `--version`, or any string not in this exact set — MUST be treated as an unknown command and routed to the unknown-command handler. This means `expense-tracker --help` and `expense-tracker -h` produce the unknown-command error output (exit code 1), NOT the help text (exit code 0).

```
Error: unknown command '{command}'. Run 'expense-tracker help' for usage.
```

Where `{command}` is the literal unrecognized token supplied by the user.

**Mandatory Message Constant — unknown command:** The following string constant MUST be used verbatim. The exact suffix text is `". Run 'expense-tracker help' for usage."` — note the capital `R` in `Run`, the single quotes around `expense-tracker help`, and the trailing period. The `Error: ` prefix is applied by `format_error` at output time and is NOT part of this constant:

```
"unknown command '{command}'. Run 'expense-tracker help' for usage."
```

The `{command}` placeholder is replaced with the actual unrecognized command string at runtime. This message applies only to unrecognized command names; it does NOT apply to missing arguments to known commands (those use `Usage:` hints).

Exit code: 1.

---

## Interface: ArgumentParserInterface (Internal — CLI Entry Point to Argument Parser)

```pseudocode
interface ArgumentParserInterface {
  ParseArgv(args: List<String>) -> Result<ParsedCommand, ParseError>
  // Parses the raw argument list into a DS-003 ParsedCommand.
  // args is the argument list WITHOUT the program name (equivalent to argv[1:]).
  // Returns ParseError if the input is malformed or missing required arguments.
  // Never raises an unhandled exception or panic.
}
```

**Mandatory naming rule:** The public function implementing this interface MUST be named `ParseArgv`. Any other name (`ParseArgs`, `Parse`, `ParseCommand`, etc.) is not acceptable. See `specs/tech-stack.md` for the exact language-specific signature.

---

## Interface: CommandRouterInterface (Internal — CLI Entry Point to Router)

```pseudocode
interface CommandRouterInterface {
  Route(cmd: ParsedCommand, store: Storage, w: io.Writer) -> Result<Void, AppError>
  // Selects the appropriate handler for cmd.CommandName and invokes it.
  // Returns AppError if routing fails for any reason.
  // w is the single io.Writer to which all output (success and error) is written.
}
```

**Mandatory naming rule:** The public function implementing this interface MUST be named `Route`. The name `Dispatch` is not permitted.

**Mandatory rule — Route MUST accept exactly one io.Writer parameter:** The Go signature of `Route` is:
```go
func Route(cmd models.ParsedCommand, store *storage.Storage, w io.Writer) error
```
There is NO second `errWriter` or `stderr` parameter. The router writes all output — both success output (via handlers) and error output (via `FormatError`) — to the single `w` parameter. The CLI entry point passes `os.Stdout` as `w`; it does NOT pass `os.Stderr` as a second writer to `Route`. Any implementation that adds a second `io.Writer` parameter to `Route` (for error output or any other purpose) is non-conformant.

**Mandatory rule — Route is the sole exported function of the router package:** The router package MUST export EXACTLY ONE public function: `Route`. No convenience wrapper function that supplies default writers — such as `RouteDefault`, `RouteWithDefaults`, `RouteToStdout`, or any other variant — shall be exported from the router package or from any other package. `Route` is the sole exported entry point of the router package. The CLI entry point calls `Route` directly, passing `os.Stdout` as the writer.

**Mandatory rule — no RouteResult type:** The `Route` function MUST return only the standard error return type. No wrapper type named `RouteResult`, `RoutingResult`, `CommandResult`, or any similar name is defined or permitted as an exported type. If a result wrapper is needed internally, it MUST be unexported.

---

## Mandatory io.Writer Injection Rule (All Handler Interfaces)

Every handler function MUST accept an `io.Writer` as its first parameter and write all user-visible output to that writer. Handler functions MUST NOT communicate results to the router via exported package-level variables, global state, or any mechanism other than the `io.Writer` parameter and the `error` return value. The `handlers` package MUST NOT export any package-level variable. Exported package-level variables with names such as `LastAddedID`, `LastListEmpty`, `LastListOutput`, `LastSummaryEmpty`, `LastSummaryOutput`, or any name beginning with `Last` are prohibited. The router MUST pass `os.Stdout` (or the configured writer) to each handler at the call site.

---

## Interface: AddHandlerInterface (Internal — Router to Add Handler)

```pseudocode
interface AddHandlerInterface {
  AddExpense(w: io.Writer, description: NonEmptyString, amount: FixedDecimal(2), store: Storage) -> Result<Void, AppError>
  // Validates, assigns ID, records date, appends to list, persists, then writes confirmation to w.
  // On success: writes confirmation to w.
  // On error: writes error message to w (stderr path) and returns AppError.
}
```

**Mandatory naming rule:** The public function implementing this interface MUST be named `AddExpense`.

---

## Interface: RemoveHandlerInterface (Internal — Router to Remove Handler)

```pseudocode
interface RemoveHandlerInterface {
  RemoveExpense(w: io.Writer, id: PositiveInteger, store: Storage) -> Result<Void, AppError>
  // Finds the record by ID, removes it, persists, then writes confirmation to w.
  // On success: writes confirmation to w.
  // On error: writes error message to w (stderr path) and returns AppError.
}
```

**Mandatory naming rule:** The public function implementing this interface MUST be named `RemoveExpense`.

---

## Interface: ListHandlerInterface (Internal — Router to List Handler)

```pseudocode
interface ListHandlerInterface {
  ListExpenses(w: io.Writer, store: Storage) -> Result<Void, AppError>
  // Loads all records, formats them as a table, writes output to w.
  // On empty list: writes "No expenses recorded." to w.
  // On storage error: writes error to w (stderr path) and returns AppError.
}
```

**Mandatory naming rule:** The public function implementing this interface MUST be named `ListExpenses`.

---

## Interface: SummaryHandlerInterface (Internal — Router to Summary Handler)

```pseudocode
interface SummaryHandlerInterface {
  SummarizeExpenses(w: io.Writer, store: Storage) -> Result<Void, AppError>
  // Loads all records, computes monthly summary (ALG-003), formats output, writes to w.
  // On empty list: writes "No expense data to summarize." to w.
  // On storage error: writes error to w (stderr path) and returns AppError.
}
```

**Mandatory naming rule:** The public function implementing this interface MUST be named `SummarizeExpenses`.

---

## Interface: StorageLayerInterface (Internal — Handlers to Storage Layer)

**Mandatory — no exported Go interface type in the storage package:** The storage package MUST NOT declare any exported interface type. No type named `StorageInterface`, `Storer`, `Repository`, or any other interface type with an uppercase first letter may be added to the storage package. The storage package exports exactly these concrete types: `Storage` (struct) and `StorageError` (struct). If tests require dependency injection, use `*storage.Storage` directly — do not introduce an interface abstraction.

**Mandatory — no exported configuration type in the storage package:** The storage package MUST NOT export any configuration type. A type named `StorageConfig`, or any other struct or type whose purpose is to hold storage path or initialization configuration, MUST NOT be exported from the storage package. Storage path configuration is an internal implementation detail. The only exported types from the storage package are `Storage` (struct) and `StorageError` (struct). Any configuration data needed to construct a `Storage` instance is passed as primitive parameters to `NewStorage()` and `NewStorageAt(path string)` — not via an exported configuration struct.

```pseudocode
interface StorageLayerInterface {
  Load() -> Result<(List<ExpenseRecord>, PositiveInteger), StorageError>
  // Reads and deserializes all expense records and the last_id value from the storage file.
  // Returns (empty list, 0) if the storage file does not exist yet.
  // The second element of the return tuple is last_id (highest ID ever assigned, or 0).
  // Returns StorageError if the file exists but cannot be read or parsed.

  Save(records: List<ExpenseRecord>, last_id: PositiveInteger) -> Result<Void, StorageError>
  // Serializes and atomically writes the complete expense list AND the last_id value to the storage file.
  // Uses ALG-004 (atomic write via temp-file-then-rename).
  // Creates the storage directory if it does not exist.
  // last_id MUST be the highest ID ever assigned (updated to the newly assigned ID if this save follows an add operation).
  // Returns StorageError if the write fails for any reason.
}
```

**Mandatory naming rule — Storage constructors:** The public constructor that creates a Storage instance using the default path MUST be named `NewStorage()`. The public constructor that accepts an explicit file path MUST be named `NewStorageAt(path string)`. No other constructor names are acceptable. The names `New`, `NewWithPath`, `NewStorageConfig`, `NewFileStorage`, `NewFileStorageAt`, and any other variant are explicitly prohibited.

**Mandatory — `*Storage` exports exactly four identifiers.** The `storage` package MUST expose EXACTLY the following four exported identifiers: `NewStorage()`, `NewStorageAt(path string)`, `Load()`, and `Save(records []models.ExpenseRecord, lastID int64) error`. No additional exported method, function, or field may be added to the storage package or to the `*Storage` type. Concretely: `StoragePath() string`, `Path() string`, `FilePath() string`, and any other getter or utility method are explicitly prohibited.

**Mandatory naming rule — Storage schema struct:** The struct used to serialize and deserialize the top-level storage file (the struct whose fields map to `last_id` and `expenses` as defined in DS-005) MUST be named `storageFile` (lowercase first letter — unexported). It MUST reside in the storage package and MUST NOT be exported. The names `StorageFile`, `storageRecord`, `StorageRecord`, `StorageFileSchema`, `StorageData`, `StorageJSON`, and any other variant (capitalized or not) are explicitly prohibited.

**Mandatory StorageError Message Strings — JSON Validation Failures:** When `Load()` encounters a file that exists but fails JSON structure or field validation, it MUST return a `StorageError` whose message uses the following single template for ALL validation failure cases (invalid top-level structure, missing fields, invalid field values, invalid record fields):

```
"storage file contains invalid data: {detail}"
```

Where `{detail}` is a short description of the specific failure. Examples of conformant detail strings: `"missing 'expenses' field"`, `"'last_id' is not an integer"`, `"expense record is missing 'id' field"`. The prefix `"storage file contains invalid data: "` (including the trailing space after the colon) is MANDATORY and MUST NOT be varied across failure cases.

**Prohibition on separate per-field message strings:** Implementations MUST NOT define separate distinct message strings for individual field-level validation failures. The following forms are explicitly prohibited and MUST NOT appear anywhere in the codebase:
- `"storage file contains invalid expense record."` (prohibited)
- `"storage file contains invalid expense record:"` (prohibited)
- `"storage file has invalid expenses field."` (prohibited)
- `"storage file has invalid last_id field."` (prohibited)
- `"storage file has invalid structure."` (prohibited)

All JSON validation failures MUST use the single `"storage file contains invalid data: {detail}"` template.

The `Error: ` prefix is applied by `FormatError` at output time and is NOT part of these string constants. The `Load()` and `Save()` interface signatures are unchanged. The behavior that a syntactically invalid file is a read error (not silently empty) is unchanged.

**Mandatory — no extra exported constructor functions in the storage package:** The storage package MUST NOT export any function whose name begins with `New` other than `NewStorage()` and `NewStorageAt(path string)`. Concretely: `NewStorageValidationError`, `NewStorageError`, `NewStorageConfig`, and any other `New*` function are prohibited.

**Mandatory — exhaustive list of permitted private (unexported) functions in the `storage` package:**
The storage package MUST NOT define a `validateStorageFile` function or any equivalent private function that encapsulates JSON structure validation logic. JSON field validation for the `Load()` operation MUST be performed inline in the `Load()` function body — it MUST NOT be extracted into a separate private helper.

The permitted private functions in the storage package are:
- `defaultStoragePath() string` — resolves the OS-specific default file path
- `atomicWrite(targetPath string, data []byte) error` — implements ALG-004
- `randomSuffix() string` — generates the random suffix for the temp file name (used by `atomicWrite`)
- At most two amount-conversion helpers if needed for JSON round-trip: one function to convert an integer cents value to a decimal string (e.g., `centsToString(cents int64) string`) and one to parse a decimal string to integer cents (e.g., `stringToCents(s string) (int64, error)`)

No other private function is permitted in the storage package. In particular, private helpers for character-level parsing (`splitOnDot`, `isDigits`, `stringToInt64`, `parseInt`, or equivalent) are prohibited — use `strconv.ParseInt`, `strconv.ParseFloat`, `strings.Split`, or `strings.Contains` from the standard library directly.

**Mandatory codebase-wide prohibition — `NewStorageValidationError` must not be exported from any package:** `NewStorageValidationError` MUST NOT be exported from any package in the codebase. This prohibition applies to all packages including but not limited to `storage`, `models`, `expense`, and any other package a coder might introduce. If a validation error type is defined, its constructor function MUST be unexported (e.g., `newStorageValidationError`) regardless of which package it resides in. The prohibition is codebase-wide, not scoped to any single package. Only the constructor function must be unexported; this does not affect whether the validation error type itself is exported.

---

## Interface: IDGeneratorInterface (Internal — Add Handler to ID Generator)

```pseudocode
interface IDGeneratorInterface {
  NextID(existingRecords: List<ExpenseRecord>, lastID: PositiveInteger) -> PositiveInteger
  // Returns the next unique monotonically increasing integer ID (see ALG-001).
  // existingRecords: the current in-memory expense list (may be empty).
  // lastID: the highest ID ever assigned, loaded from the storage file (DS-005); pass 0 if no ID has ever been assigned.
  // Always returns a valid result; never returns an error.
}
```

**Mandatory naming rule:** The public function implementing this interface MUST be named `NextID`. The names `GetNextID`, `GenerateID`, `GenerateNextID`, and any other variant are not permitted.

**Important distinction:** `GenerateNextID` is the name of the function exported by the `algorithms` package (ALG-001). The `id_generator` package wraps or delegates to it but MUST export its own function under the name `NextID`. These are two different functions in two different packages. Do NOT use `GenerateNextID` as the exported name of the `id_generator` package's public function.

---

## Interface: DisplayFormatterInterface (Internal — Handlers to Display Formatter)

The Display Formatter module MUST expose EXACTLY these six public functions with exactly these names — no more, no fewer:

```pseudocode
interface DisplayFormatterInterface {
  FormatExpenseList(records: List<ExpenseRecord>) -> String
  // Returns a column-aligned table of all records as a String.
  // Header row: "ID  Date  Description  Amount"
  // Amounts formatted to exactly two decimal places.

  FormatMonthlySummary(summaries: List<MonthlySummaryRecord>) -> String
  // Returns a column-aligned table of monthly summaries as a String.
  // Header row: "Month  Year  Total"
  // Totals formatted to exactly two decimal places.

  FormatAddSuccess(expenseID: PositiveInteger) -> String
  // Returns a success confirmation string for a newly added expense.

  FormatRemoveSuccess(expenseID: PositiveInteger) -> String
  // Returns a success confirmation string for a removed expense.

  FormatError(message: String) -> String
  // Returns a formatted error string prefixed with "Error: ".

  FormatEmpty(message: String) -> String
  // Returns the given message string (used for empty-list messages).
}
```

**Mandatory — no separator lines in table output:** The string returned by `FormatExpenseList` and the string returned by `FormatMonthlySummary` MUST consist of exactly one header row followed immediately by zero or more data rows. No separator line, horizontal rule, underline row, or row of dashes, equal signs, spaces, or any other characters serving as a visual divider between the header and data rows (or after the last data row) may appear in the output. The authoritative format is the example table shown in this spec under Command: list and Command: summary: header row, then data rows, nothing else. Any additional row — whether `"------ ---------- -------------------- ------"` or `"-- ---------- ----------- ------"` or any other pattern — is non-conformant.

**Mandatory rules for ALL formatter functions:**
- ALL formatter functions MUST return a `String`. No formatter function may return `Void` or perform I/O.
- Formatter functions MUST NOT write to stdout, stderr, or call any I/O function. Formatting is a pure string-transformation operation.
- The CLI Entry Point is responsible for all terminal I/O: it calls the appropriate formatter function and writes the returned string to stdout (success/data) or stderr (errors).
- Any formatter implementation that performs I/O directly is non-conformant.

**Public API constraint:** The formatter module MUST expose EXACTLY these six public functions and no others. Additional public functions are NOT permitted under any name. Explicitly prohibited: `FormatHelp`, `HelpText`, `GetHelpText`, `PrintHelp`, `HelpString`, and any other public function not in the above list of six. The help text string MUST be defined as an unexported module-level constant or inlined directly in the router module — it MUST NOT be a public function, method, or variable in the formatter module.

**Mandatory — `AppError` must be exported from the models package:** `AppError` (DS-003) MUST be declared as an exported struct in the models package. It MUST be the concrete error type returned when a requested expense ID does not exist (FR-003 not-found case). Using `fmt.Errorf`, `errors.New`, or any anonymous error value in place of a typed `AppError` for the not-found case is not permitted. Handler functions that handle the not-found condition MUST return a value of type `models.AppError` (or `*models.AppError`), not an untyped `error`.

**Mandatory — AppError is the ONLY exported error type; no exported constructors or helpers:** The error handling subsystem exports EXACTLY ONE error type: `AppError` (a struct implementing the `error` interface). No additional exported error types are permitted — types named `StorageError` exported from the `models` package, `ParseError` exported from the `models` package, or any other supplementary exported error struct are prohibited from the models package (note: `StorageError` remains a permitted export of the `storage` package only, as specified in `StorageLayerInterface`). No exported constructor functions for error types are permitted anywhere in the codebase — `NewAppError`, `NewStorageError`, `NewParseError`, and any other `New*Error` function MUST NOT be exported. No exported predicate helpers are permitted — `IsUsageError`, `IsStorageError`, `IsNotFound`, and any other exported boolean-returning helper about error classification MUST NOT be exported. Internal (unexported) helpers are allowed. The `AppError` struct fields are: `Code int` (process exit code) and `Message string` (human-readable error text); an optional `Err error` field for wrapped causes (may be nil) is also permitted.

**Mandatory — no umbrella CommandArguments type in the models package:** The models package MUST NOT export any umbrella, base, union, or grouping type named `CommandArguments` (or any equivalent name). The only exported argument types from the models package are the five concrete per-command structs: `AddArguments`, `RemoveArguments`, `ListArguments`, `SummaryArguments`, and `HelpArguments`. No base interface, embedded base struct, or union/sum type encompassing these five is permitted as an exported type from the models package.

---

## Storage Serialization Contract

The Storage Layer reads and writes expense records using a self-describing text format. The format must satisfy all of these properties:
- Human-readable and human-editable (e.g., JSON or equivalent structured text).
- Contains two top-level fields: `last_id` (the highest ID ever assigned; see DS-005) and `expenses` (the list of expense records).
- Preserves all DS-001 fields exactly within each expense record: `id`, `description`, `amount` (as a decimal string to two places), `date` (as ISO-8601 YYYY-MM-DD string).
- Deterministic field ordering within each record.
- A missing file is treated as an empty expense list with `last_id = 0` (not an error).
- A file with syntactically invalid content is a read error (not silently treated as empty).

The exact format (JSON, CSV, etc.) is an implementation decision — but the above constraints must be respected.

**Mandatory JSON encoding rule:** The `ExpenseRecord` type (defined in the models package) MUST NOT implement `json.Marshaler` or `json.Unmarshaler`. That is, methods named `MarshalJSON` or `UnmarshalJSON` MUST NOT be defined as methods on `ExpenseRecord`. The Storage Layer MUST use an unexported (lowercase) intermediary struct (`storageFile` for the top-level object; an unexported record struct for individual expense entries) when encoding and decoding JSON. No JSON-intermediary type may be exported from the storage package.
