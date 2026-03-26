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

**Argument parsing rule:** The `<description>` argument is a single positional argv token. Users must quote multi-word descriptions at the shell level (e.g., `expense-tracker add "Morning coffee" 4.50`). The parser receives `description` as one string token and `amount` as a separate string token. Do not implement a last-token heuristic that splits multiple argv tokens into description + amount — this is explicitly prohibited.

Success output (to stdout):
```
Expense added successfully (ID: {id})
```

**Error message formatting policy:** The period shown at the end of each error message is part of the message content. All error message strings MUST end with a period exactly as shown in this spec. The `Error: ` prefix MUST appear in the final output written to stderr. Implementations may store messages with or without the `Error: ` prefix internally, but the complete string written to stderr MUST be `Error: <message>` where `<message>` ends with a period. Example: the string written to stderr must be `Error: amount must be a number (e.g., 9.99 or 10).` — not `Error: amount must be a number (e.g., 9.99 or 10)` (missing period) and not `amount must be a number (e.g., 9.99 or 10).` (missing `Error: ` prefix).

Error outputs (to stderr):
- Missing description or amount: `Usage: expense-tracker add <description> <amount>`
  - Note: `Usage:` MUST be capitalized exactly as shown. Lowercase `usage:` is not acceptable.
- Absent or whitespace-only amount (checked BEFORE the non-numeric check): `Error: amount must be a number (e.g., 9.99 or 10).`
- Zero or negative amount: `Error: amount must be greater than zero.`
- Empty description: `Error: description must not be empty.`
- Non-numeric amount: `Error: amount must be a number (e.g., 9.99 or 10).`

**Mandatory Message Constants — `add` command:** Implementations MUST use the following string constants verbatim. Coders MUST copy them exactly, including the trailing period. The `Error: ` prefix is applied by `format_error` at output time and is NOT part of these constants:

```
"amount must be a number (e.g., 9.99 or 10)."
"amount must be greater than zero."
"description must not be empty."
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
- ID not found: `Error: no expense with ID {id} found.`
- Non-integer or non-positive ID: `Error: ID must be a positive integer.`

**Assembly constraint for ID-not-found error message:** The error message for a missing ID MUST be assembled as a single expression. The partial form `"No expense with ID"` MUST NOT appear as a separate string literal, docstring text, intermediate variable, or string concatenation operand anywhere in the codebase. The complete message including the ID value and trailing period MUST be produced in one step, not by concatenating parts.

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
expense-tracker --help
expense-tracker -h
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

---

### Command: unknown (error)

When the user invokes the application with a command name that is not one of `add`, `list`, `remove`, `summary`, `help`, the application MUST write the following to stderr and exit with code 1:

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
  parse_argv(argv: List<String>) -> Result<ParsedCommand, ParseError>
  // Parses the raw argument list into a DS-003 ParsedCommand.
  // argv is the argument list WITHOUT the script name (equivalent to sys.argv[1:]).
  // Returns ParseError if the input is malformed or missing required arguments.
  // Never raises an unhandled exception.

  usage(command_name: Optional<String>) -> String
  // Returns a usage string for the named command, or the full help text if command_name is absent.
}
```

**Mandatory naming rule:** The public function implementing this interface MUST be named `parse_argv`. Its signature is:
```
parse_argv(argv: List<String>) -> ParsedCommand
```
`argv` is the argument list WITHOUT the script name (equivalent to `sys.argv[1:]`). The CLI Entry Point calls this as `parse_argv(sys.argv[1:])`. Any other name (`parse_args`, `parse`, `parse_command`, etc.) is not acceptable.

---

## Interface: CommandRouterInterface (Internal — CLI Entry Point to Router)

```pseudocode
interface CommandRouterInterface {
  route(command: ParsedCommand) -> Result<Void, AppError>
  // Selects the appropriate handler for command.command_name and invokes it.
  // Returns AppError if routing fails for any reason.
}
```

**Mandatory naming rule:** The public function in `router.py` MUST be named `route`. The name `dispatch` is not permitted.

---

## Interface: AddHandlerInterface (Internal — Router to Add Handler)

```pseudocode
interface AddHandlerInterface {
  execute(description: NonEmptyString, amount: FixedDecimal(2)) -> Result<Void, AppError>
  // Validates, assigns ID, records date, appends to list, persists, then formats output.
  // On success: writes confirmation to stdout.
  // On error: writes error message to stderr and returns AppError.
}
```

---

## Interface: RemoveHandlerInterface (Internal — Router to Remove Handler)

```pseudocode
interface RemoveHandlerInterface {
  execute(id: PositiveInteger) -> Result<Void, AppError>
  // Finds the record by ID, removes it, persists, then formats output.
  // On success: writes confirmation to stdout.
  // On error: writes error message to stderr and returns AppError.
}
```

---

## Interface: ListHandlerInterface (Internal — Router to List Handler)

```pseudocode
interface ListHandlerInterface {
  execute() -> Result<Void, AppError>
  // Loads all records, formats them as a table, writes to stdout.
  // On empty list: writes "No expenses recorded." to stdout.
  // On storage error: writes error to stderr and returns AppError.
}
```

---

## Interface: SummaryHandlerInterface (Internal — Router to Summary Handler)

```pseudocode
interface SummaryHandlerInterface {
  execute() -> Result<Void, AppError>
  // Loads all records, computes monthly summary (ALG-003), formats output, writes to stdout.
  // On empty list: writes "No expense data to summarize." to stdout.
  // On storage error: writes error to stderr and returns AppError.
}
```

---

## Interface: StorageLayerInterface (Internal — Handlers to Storage Layer)

```pseudocode
interface StorageLayerInterface {
  load() -> Result<(List<ExpenseRecord>, PositiveInteger), StorageError>
  // Reads and deserializes all expense records and the last_id value from the storage file.
  // Returns (empty list, 0) if the storage file does not exist yet.
  // The second element of the return tuple is the last_id (highest ID ever assigned, or 0 if no expense was ever added).
  // Returns StorageError if the file exists but cannot be read or parsed.

  save(records: List<ExpenseRecord>, last_id: PositiveInteger) -> Result<Void, StorageError>
  // Serializes and atomically writes the complete expense list AND the last_id value to the storage file.
  // Uses ALG-004 (atomic write via temp-file-then-rename).
  // Creates the storage directory if it does not exist.
  // last_id MUST be the highest ID ever assigned (updated to the newly assigned ID if this save follows an add operation).
  // Returns StorageError if the write fails for any reason.
}
```

**Mandatory StorageError Message Strings — JSON Validation Failures:** When `load()` encounters a file that exists but fails JSON structure or field validation, it MUST return a `StorageError` whose `message` field uses the following single template for ALL validation failure cases (invalid top-level structure, missing fields, invalid field values, invalid record fields):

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

The `Error: ` prefix is applied by `format_error` at output time and is NOT part of these string constants. The `load()` and `save()` interface signatures are unchanged. The behavior that a syntactically invalid file is a read error (not silently empty) is unchanged.

---

## Interface: IDGeneratorInterface (Internal — Add Handler to ID Generator)

```pseudocode
interface IDGeneratorInterface {
  next_id(existing_records: List<ExpenseRecord>, last_id: PositiveInteger) -> PositiveInteger
  // Returns the next unique monotonically increasing integer ID (see ALG-001).
  // existing_records: the current in-memory expense list (may be empty).
  // last_id: the highest ID ever assigned, loaded from the storage file (DS-005); pass 0 if no ID has ever been assigned.
  // Always returns a valid result; never raises an error.
}
```

**Mandatory naming rule:** The public wrapper function in `id_generator.py` that delegates to `generate_next_id` MUST be named `next_id`. The name `get_next_id` is not permitted. Signature: `def next_id(records: List[ExpenseRecord], last_id: int) -> int`.

---

## Interface: DisplayFormatterInterface (Internal — Handlers to Display Formatter)

The `DisplayFormatterInterface` MUST expose exactly these six functions with exactly these names and signatures — no more, no fewer:

```pseudocode
interface DisplayFormatterInterface {
  format_expense_list(records: List<ExpenseRecord>) -> String
  // Returns a column-aligned table of all records as a String.
  // Header row: "ID  Date  Description  Amount"
  // Amounts formatted to exactly two decimal places.

  format_monthly_summary(summaries: List<MonthlySummaryRecord>) -> String
  // Returns a column-aligned table of monthly summaries as a String.
  // Header row: "Month  Year  Total"
  // Totals formatted to exactly two decimal places.

  format_add_success(expense_id: PositiveInteger) -> String
  // Returns a success confirmation string for a newly added expense.

  format_remove_success(expense_id: PositiveInteger) -> String
  // Returns a success confirmation string for a removed expense.

  format_error(message: String) -> String
  // Returns a formatted error string prefixed with "Error: ".

  format_empty(message: String) -> String
  // Returns the given message string (used for empty-list messages).
}
```

**Mandatory rules for ALL formatter functions:**
- ALL formatter functions MUST return a `String`. No formatter function may return `Void` or `None`.
- Formatter functions MUST NOT write to stdout, stderr, or call any I/O function (such as `print()`). Formatting is a pure string-transformation operation.
- The CLI Entry Point is responsible for all terminal I/O: it calls the appropriate formatter function and writes the returned string to stdout (success/data) or stderr (errors).
- Any formatter implementation that performs I/O directly is non-conformant.

**Public API constraint:** The formatter module MUST expose EXACTLY these six public functions and no others: `format_expense_list`, `format_monthly_summary`, `format_add_success`, `format_remove_success`, `format_error`, `format_empty`. Additional public functions (e.g., `format_help`) are NOT permitted. The help text string MUST be defined as a module-level constant or inlined directly in `router.py` (the dispatch function), NOT as a named public function in `formatter.py`. No other public function may be added to `formatter.py` under any circumstance.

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
