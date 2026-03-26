# Data Structures

---

### DS-001: ExpenseRecord
Purpose: Represents a single recorded expense with all persistent fields.
```pseudocode
struct ExpenseRecord {
  id:          PositiveInteger    // unique, monotonically increasing integer assigned at creation
  description: NonEmptyString     // free-text description provided by the user; whitespace-trimmed
  amount:      FixedDecimal(2)    // monetary amount; strictly greater than 0.00; stored and displayed to 2 decimal places
  date:        CalendarDate       // local system date (year, month, day) at the time the add command was executed; ISO-8601 format (YYYY-MM-DD) for storage
}
```
Constraints:
- `id` must be unique across all ExpenseRecord instances in a single installation; once assigned, never changes.
- `amount` must satisfy: amount > 0.00 and amount is representable with at most two decimal digits.
- `description` after whitespace trimming must not be empty.
- `date` is always set by the system; users cannot override it.

---

### DS-002: MonthlySummaryRecord
Purpose: Represents the aggregated total of all expenses for a single calendar month and year.
```pseudocode
struct MonthlySummaryRecord {
  year:        PositiveInteger    // four-digit calendar year (e.g., 2026)
  month:       Integer[1..12]     // calendar month number (1 = January, 12 = December)
  month_label: NonEmptyString     // human-readable month name or abbreviation (e.g., "January" or "Jan")
  total:       FixedDecimal(2)    // sum of all expense amounts for this month/year; always >= 0.01
}
```
Constraints:
- This is a computed (derived) structure — it is never persisted; it is produced on demand by the Summary Handler.
- `total` is the arithmetic sum of `amount` fields across all DS-001 records where `date.year == year` and `date.month == month`.
- `month_label` is derived deterministically from `month` (e.g., month 1 always maps to "January").
- Sorting: MonthlySummaryRecord lists are sorted by (year ascending, month ascending).

---

### DS-003: ParsedCommand
Purpose: Intermediate representation of a user command after argument parsing, before dispatch.
```pseudocode
struct ParsedCommand {
  command_name: String             // one of: "add", "remove", "list", "summary", "help"
  arguments:    CommandArguments   // typed subtype — see below; MUST be one of the five named subtypes
}
```

`CommandArguments` is a base type. `ParsedCommand.arguments` MUST use exactly one of the following five named subtypes. Using a plain dict, unnamed structure, or any other representation is not acceptable:

```pseudocode
subtype AddArguments extends CommandArguments {
  description: NonEmptyString    // user-supplied expense description
  amount:      FixedDecimal(2)   // parsed and validated monetary amount
}

subtype RemoveArguments extends CommandArguments {
  expense_id:  PositiveInteger   // ID of expense to delete
}

subtype ListArguments extends CommandArguments {
  // no fields
}

subtype SummaryArguments extends CommandArguments {
  // no fields
}

subtype HelpArguments extends CommandArguments {
  // no fields
}
```

Constraints:
- `command_name` uniquely determines which subtype of `CommandArguments` is present.
- `amount` in AddArguments has already been validated as a positive, two-decimal-place number before being placed in this structure.
- The field name for the remove ID is `expense_id` (not `id`). Implementations MUST use this exact field name.
- Implementations MUST use these exact subtype names: `AddArguments`, `RemoveArguments`, `ListArguments`, `SummaryArguments`, `HelpArguments`.
- This structure is ephemeral — it is not persisted.

---

### DS-004: StorageConfig
Purpose: Configuration resolved at startup that locates the storage file on the file system.
```pseudocode
struct StorageConfig {
  storage_dir:  FilesystemPath    // absolute path to the directory where expense data is stored; resolved from a platform-appropriate user-writable location
  storage_file: FilesystemPath    // absolute path to the expense data file (storage_dir + filename)
  filename:     String            // fixed filename for the expense data file (e.g., "expenses.json" or "expenses.dat")
}
```
Constraints:
- `storage_dir` must be a user-writable directory. If it does not exist, the Storage Layer creates it on first write.
- `storage_file` is always `storage_dir + path_separator + filename`.
- The `filename` is a compile-time constant — not configurable by the user.
- Path construction must use the platform-native path separator to satisfy NFR-001 (portability).
- `StorageConfig` MUST expose `storage_file` as a read-only property that returns the full file path as a string, computed as a platform-native join of `storage_dir` and `filename`. This property MUST be public (no leading underscore). Implementations MUST NOT treat the computed path as an internal detail of the Storage constructor; it must be accessible from any code that holds a `StorageConfig` instance.

---

### DS-005: Storage File Schema
Purpose: Defines the mandatory schema of the on-disk storage file, including the ID no-reuse field.

The storage file MUST contain both of the following top-level fields:

```pseudocode
storage_file_schema {
  last_id:  PositiveInteger        // the highest ID ever assigned to any expense; never decremented or reset
  expenses: List<ExpenseRecord>    // the current list of expense records (DS-001); may be empty
}
```

Constraints:
- `last_id` retains the highest ID ever assigned, even when the `expenses` list becomes empty. It is NEVER reset to 0 after a write.
- On the very first write (when no storage file yet exists), `last_id` is set to the ID of the first expense (1).
- When all expenses are deleted and the list becomes empty, `last_id` remains at the last assigned value. New expenses added in a future session MUST receive IDs strictly greater than this value — IDs previously assigned to deleted expenses MUST NOT be reused.
- The Storage Layer MUST update `last_id` to the newly assigned ID value every time a new expense is added, before persisting.
- This schema applies regardless of the chosen serialization format (JSON or equivalent).
