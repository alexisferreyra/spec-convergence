# Components

---

### Component: CLI Entry Point
- Responsibility: Receive raw command-line arguments from the operating system and pass them to the Argument Parser; terminate the process with an appropriate exit code after the command completes.
- Inputs: Raw argument vector (list of string tokens) provided by the operating system at process start.
- Outputs: Process exit code — 0 for success, non-zero for any error condition.
- Invariants: This component always runs exactly once per process invocation. It does not perform validation or business logic.
- Error conditions: If the Argument Parser or any downstream component raises an unhandled error, this component catches it, writes the error message to standard error, and exits with a non-zero code.
- Depends on: Argument Parser.

---

### Component: Argument Parser
- Responsibility: Parse raw argument tokens into a structured command representation with named fields, and produce usage/help output on request.
- Inputs: Raw list of string tokens (argv).
- Outputs: A parsed command structure (DS-003) containing the command name and its typed arguments; OR a usage/help text string when the user requests help; OR a parse error message when the input is malformed.
- Invariants:
  - Produces exactly one output: either a valid DS-003 or an error/help message.
  - Does not perform business-logic validation (e.g., does not check whether an ID exists).
  - Amount strings are converted to a fixed-point two-decimal numeric value at this stage; non-numeric or out-of-range inputs are rejected here with a usage hint.
- Error conditions:
  - Unknown command name: output usage hint listing valid commands.
  - Missing required argument (description or amount for add; id for remove): output targeted usage hint for that command.
  - Amount that cannot be parsed as a number: output usage hint.
- Depends on: nothing.

---

### Component: Command Router
- Responsibility: Inspect the parsed command name and dispatch execution to the appropriate command handler.
- Inputs: DS-003 (parsed command structure).
- Outputs: Delegates to a handler; returns nothing itself.
- Invariants: Every valid command name maps to exactly one handler. The router never performs business logic.
- Error conditions: If the command name is not recognized (should not occur after Argument Parser validation), raise an internal error.
- Depends on: Add Handler, Remove Handler, List Handler, Summary Handler.

---

### Component: Add Handler
- Responsibility: Validate the add command arguments, assign a unique ID, record the current local date, construct a new expense record, append it to the expense list, and persist the updated list.
- Inputs: Parsed add command (description: string, amount: fixed-point decimal).
- Outputs: On success — confirmation message including the assigned ID. On failure — error message.
- Invariants:
  - Amount must be greater than zero (strictly positive).
  - Description must be a non-empty string after trimming whitespace.
  - The new expense record is appended; existing records are never modified.
  - The generated ID is unique across the entire existing expense list.
  - Persistence occurs before the success message is displayed.
  - I/O prohibition: This handler MUST NOT call print() or write to stdout or stderr directly. It returns its result to the CLI Entry Point. The CLI Entry Point receives the result, passes it to the appropriate formatter method, and writes the returned string to stdout (or stderr for errors).
- Error conditions:
  - Amount is zero or negative: display "Error: amount must be greater than zero." Do not persist.
  - Description is empty after trimming: display "Error: description must not be empty." Do not persist.
  - Storage write fails: display "Error: failed to save expense." Do not report success.
- Depends on: Storage Layer, ID Generator, Display Formatter.

---

### Component: Remove Handler
- Responsibility: Locate an expense record by ID, remove it from the expense list, and persist the updated list.
- Inputs: Parsed remove command (id: positive integer).
- Outputs: On success — confirmation message. On failure — error message.
- Invariants:
  - Exactly one record is removed per successful command.
  - No other records are modified.
  - Removed IDs are never reused (the ID Generator ensures monotonic increment; removed IDs are skipped).
  - Persistence occurs before the success message is displayed.
  - I/O prohibition: This handler MUST NOT call print() or write to stdout or stderr directly. It returns its result to the CLI Entry Point. The CLI Entry Point receives the result, passes it to the appropriate formatter method, and writes the returned string to stdout (or stderr for errors).
- Error conditions:
  - ID not found in the current expense list: display "Error: no expense with ID {id} found." Do not persist.
  - Storage write fails: display "Error: failed to save expense list." Do not report success.
- Depends on: Storage Layer, Display Formatter.

---

### Component: List Handler
- Responsibility: Load all expense records and pass them to the Display Formatter for tabular output.
- Inputs: Parsed list command (no arguments).
- Outputs: Formatted table of all expenses, or an empty-list message.
- Invariants:
  - All records are displayed — no filtering is applied.
  - Display order is stable: records are sorted by ID ascending (which corresponds to insertion order, since IDs are monotonically increasing integers).
  - Does not modify any stored data.
  - I/O prohibition: This handler MUST NOT call print() or write to stdout or stderr directly. It returns its result to the CLI Entry Point. The CLI Entry Point receives the result, passes it to the appropriate formatter method, and writes the returned string to stdout (or stderr for errors).
- Error conditions:
  - Storage read fails: display "Error: could not read expense data." Exit non-zero.
  - No expenses recorded: display "No expenses recorded." (not an error — exit zero).
- Depends on: Storage Layer, Display Formatter.

---

### Component: Summary Handler
- Responsibility: Load all expense records, group them by calendar month and year, sum the amounts within each group, and pass the grouped totals to the Display Formatter.
- Inputs: Parsed summary command (no arguments).
- Outputs: Formatted list of month/year groups with totals, or a no-data message.
- Invariants:
  - Every month present in the expense list appears exactly once in the output.
  - The sum of all monthly totals equals the sum of all individual expense amounts (mathematical correctness).
  - Months are sorted chronologically ascending.
  - Does not modify any stored data.
  - I/O prohibition: This handler MUST NOT call print() or write to stdout or stderr directly. It returns its result to the CLI Entry Point. The CLI Entry Point receives the result, passes it to the appropriate formatter method, and writes the returned string to stdout (or stderr for errors).
- Error conditions:
  - Storage read fails: display "Error: could not read expense data." Exit non-zero.
  - No expenses recorded: display "No expense data to summarize." (not an error — exit zero).
- Depends on: Storage Layer, Display Formatter.

---

### Component: ID Generator
- Responsibility: Compute the next unique integer ID for a new expense record, guaranteeing no reuse even across sessions where all expenses were deleted.
- Inputs: The current list of all expense records (DS-001 list) AND the `last_id` value loaded from the storage file (DS-005); `last_id` is 0 before any expense has ever been assigned.
- Outputs: A positive integer ID not present in any existing record and strictly greater than any previously assigned ID.
- Invariants:
  - The returned ID is strictly greater than all existing IDs (monotonically increasing).
  - The returned ID is strictly greater than `last_id` (no reuse across sessions).
  - If the expense list is empty and last_id is 0, the first ID is 1.
  - IDs are never reused, even after all records are deleted and new ones are added in a later session.
- Error conditions: None — the algorithm always produces a valid result given a valid input list and last_id.
- Depends on: nothing.

---

### Component: Storage Layer
- Responsibility: Read the full expense list from disk into memory, and write an updated expense list from memory to disk atomically.
- Inputs:
  - Read: the storage file path.
  - Write: the storage file path plus the complete updated expense list (DS-001 list).
- Outputs:
  - Read: a list of DS-001 records (empty list if file does not exist yet).
  - Write: success/failure signal.
- Invariants:
  - The on-disk format is always valid after a successful write.
  - A write either fully succeeds or leaves the previous state intact (atomic write via write-to-temp-then-rename).
  - The file location is resolved from the storage path configuration (DS-004) at startup.
- Error conditions:
  - File unreadable (permissions, corrupt data): signal read failure with descriptive message.
  - File unwritable (permissions, disk full): signal write failure with descriptive message.
  - Corrupt/unparseable file content: signal read failure; do not silently return empty list.
- Depends on: Local File System.

---

### Component: Display Formatter
- Responsibility: Convert in-memory data structures into formatted, human-readable text strings for output to standard output or standard error.
- Inputs: One of — a list of DS-001 records, a list of DS-002 summary records, a confirmation message string, or an error message string.
- Outputs: Formatted text written to standard output (for data and confirmations) or standard error (for errors).
- Invariants:
  - Amounts are always displayed with exactly two decimal places.
  - Column alignment is consistent within a table (all rows use the same column widths for a given output type).
  - Error messages are prefixed with "Error: ".
- Error conditions: None — formatting is always possible given valid input data.
- Depends on: nothing (pure transformation).

---

## Python Package Layout

The following directory structure is mandatory for Python implementations. Component responsibilities, interfaces, and algorithm specifications are unchanged — this section maps those abstract components to concrete module files.

```
expense_tracker/          # Python package directory
  __init__.py             # package marker, no exports
  models.py               # DS-001 ExpenseRecord, DS-002 MonthlySummaryRecord, DS-003 ParsedCommand, DS-004 StorageConfig; error types ParseError, StorageError, AppError
  storage.py              # Storage Layer component (StorageLayerInterface implementation)
  id_generator.py         # ID Generator component (IDGeneratorInterface implementation)
  parser.py               # Argument Parser component (ArgumentParserInterface implementation)
  router.py               # Command Router component (CommandRouterInterface implementation)
  handlers.py             # Add, Remove, List, Summary handlers (all four in one file)
  formatter.py            # Display Formatter component (DisplayFormatterInterface implementation)
  algorithms.py           # ALG-001, ALG-002, ALG-003 implementations as module-level functions
expense_tracker.py        # CLI Entry Point — top-level script
tests/                    # Test directory (flat, one file per component)
```

The application is invoked as `python expense_tracker.py <command> [args]`. The package name is `expense_tracker` (underscore).

**Workspace cleanliness:** Before writing any implementation files, remove all files in your workspace that are not Python source files. This includes: `.go` files, `Makefile`, `go.mod`, `go.sum`, and directories named `cmd/`, `internal/`, or `integration/`. Do not preserve files from any previous iteration. Your workspace must contain only Python files when you submit.

**This module list is exhaustive. You MUST NOT add extra modules, entry points, or packaging files beyond what is listed above. Prohibited additions include: `__main__.py`, `cli.py`, `setup.py`, `setup.cfg`, `pyproject.toml`, `data_structures.py`, `argument_parser.py`, and any second entry-point file. The only permitted top-level Python file is `expense_tracker.py`. Any code beyond the mandated 9 modules (`__init__.py` + 8 component modules) must be incorporated into the appropriate existing module.**
