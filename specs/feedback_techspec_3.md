# Tech Spec Feedback — Iteration 3

## Context

Iteration 3 failed to achieve convergence. The following dimensions failed:

| Dimension | Measured | Threshold | Result |
|-----------|----------|-----------|--------|
| LOC divergence | 32.5% | ≤ 25% | FAIL |
| Class count divergence | 108.7% | ≤ 40% | FAIL |
| API surface similarity | 15.3% | ≥ 70% | FAIL |
| UI text similarity | 35.4% | ≥ 70% | FAIL |

Method count divergence (22.9% ≤ 35%) and cyclomatic complexity divergence (7.6% ≤ 50%) both passed. All failures are interface/architectural — the high-level spec is correct and must NOT be changed.

---

## Required Clarifications

### Clarification 1: Typed argument dataclasses for ParsedCommand.arguments

- **Affects dimension:** class_count_divergence_pct (108.7%) and api_surface_similarity_pct (15.3%)
- **Current spec location:** `data-structures.md`, DS-003 (`ParsedCommand`)
- **Observed divergence:** Coder-1 stored arguments as a plain `dict`. Coders 2 and 3 used typed dataclasses, but defined them differently from each other.
- **Required clarification:** Mandate named dataclasses as required subtypes of `CommandArguments`. The spec MUST define the following dataclasses explicitly:

  ```python
  @dataclass
  class AddArguments(CommandArguments):
      description: str
      amount: Decimal

  @dataclass
  class RemoveArguments(CommandArguments):
      expense_id: int

  @dataclass
  class ListArguments(CommandArguments):
      pass  # no additional fields

  @dataclass
  class SummaryArguments(CommandArguments):
      pass  # no additional fields

  @dataclass
  class HelpArguments(CommandArguments):
      pass  # no additional fields
  ```

  `ParsedCommand.arguments` MUST be typed as `CommandArguments` (the base type). Implementations MUST use these exact class names. Using `dict` or unnamed/anonymous structures for arguments is not acceptable.

- **Do not change:** The `ParsedCommand` structure itself (fields: `command: str`, `arguments: CommandArguments`), the `Expense` dataclass, or `MonthlySummary`.

---

### Clarification 2: Formatter function names, signatures, and return-value convention

- **Affects dimension:** api_surface_similarity_pct (15.3%) and ui_text_similarity_pct (35.4%)
- **Current spec location:** `api-surface.md`, `DisplayFormatterInterface`
- **Observed divergence:** Coder-1 defined `format_expense_list` and `format_monthly_summary` returning strings. Coder-2 defined `format_list` and `format_summary` returning strings (different names). Coder-3 defined `print_list_table` and `print_summary_table` returning `None` and calling `print()` directly inside the formatter.
- **Required clarification:** The `DisplayFormatterInterface` MUST declare the following methods with exact names and signatures:

  ```python
  def format_expense_list(records: List[Expense]) -> str
  def format_monthly_summary(summaries: List[MonthlySummary]) -> str
  def format_add_success(expense_id: int) -> str
  def format_remove_success(expense_id: int) -> str
  def format_error(message: str) -> str
  def format_empty(message: str) -> str
  ```

  ALL formatter methods MUST return `str`. Formatters MUST NOT call `print()`, write to stdout, or write to stderr. The CLI Entry Point is responsible for all terminal I/O: it calls the appropriate formatter method and then writes the returned string to stdout (or stderr for errors).

- **Do not change:** The overall component separation (parser → handler → formatter → entry point), or the storage interface.

---

### Clarification 3: Parser function name and signature

- **Affects dimension:** api_surface_similarity_pct (15.3%)
- **Current spec location:** `api-surface.md`, `ArgumentParserInterface`
- **Observed divergence:** Coder-1 named the public function `parse_args`. Coders 2 and 3 named it `parse_argv`. Three different call sites passed arguments differently.
- **Required clarification:** The public parser function MUST be named `parse_argv` with the exact signature:

  ```python
  def parse_argv(argv: List[str]) -> ParsedCommand
  ```

  `argv` is `sys.argv[1:]` (the argument list without the script name). The function MUST be named `parse_argv` exactly. `parse_args` or any other name is not acceptable. The CLI Entry Point calls this as `parse_argv(sys.argv[1:])`.

- **Do not change:** The `ParsedCommand` return type or the overall parsing logic described in `algorithms.md`.

---

### Clarification 4: Verbatim help text

- **Affects dimension:** ui_text_similarity_pct (35.4%)
- **Current spec location:** `api-surface.md`, Command: `help`
- **Observed divergence:** All three coders wrote different help output. Coder-1 used different command descriptions and formatting. Coder-2 used different indentation. Coder-3 used different wording.
- **Required clarification:** The `help` command MUST output EXACTLY the following text, with no modifications to wording, capitalization, spacing, or line breaks:

  ```
  Usage: expense-tracker <command> [arguments]

  Commands:
    add <description> <amount>   Add a new expense
    list                         List all expenses
    remove <id>                  Remove an expense by ID
    summary                      Show monthly expense summary
    help                         Show this help message
  ```

  This string MUST match character-for-character including the two-space indent before each command, the spacing between the command syntax and description, and the exact capitalization of each description. Any deviation is a spec violation.

- **Do not change:** The behavior of other commands or the overall CLI invocation pattern.

---

### Clarification 5: Error message for empty or whitespace amount

- **Affects dimension:** ui_text_similarity_pct (35.4%)
- **Current spec location:** `api-surface.md`, Command: `add`, error outputs — this case is currently MISSING from the spec
- **Observed divergence:** The three coders used three different messages for an empty or whitespace-only amount: `"amount is required"`, `"amount must not be empty."`, and the same message used for non-numeric amounts.
- **Required clarification:** Add the following to the `add` command's error outputs in `api-surface.md`:

  ```
  Condition: amount argument is absent or contains only whitespace
  Output to stderr: Error: amount must be a number (e.g., 9.99 or 10).
  Exit code: 1
  ```

  This case MUST be checked before the non-numeric check. The error message is `Error: amount must be a number (e.g., 9.99 or 10).` — this exact string including the period and the parenthetical example.

- **Do not change:** The error message for non-numeric amounts (if already defined) or other `add` validations.

---

### Clarification 6: Trailing period policy for error messages

- **Affects dimension:** ui_text_similarity_pct (35.4%)
- **Current spec location:** `api-surface.md`, error outputs section
- **Observed divergence:** Coder-1 omitted periods from stored message strings and added them in the formatter. Coders 2 and 3 included periods in stored message strings. This caused inconsistent output across implementations.
- **Required clarification:** Add the following policy to the error outputs section of `api-surface.md`:

  > The period shown at the end of each error message is part of the message content. All error message strings MUST end with a period exactly as shown in this spec. The `Error: ` prefix MUST appear in the final output written to stderr. Implementations may store messages with or without the `Error: ` prefix internally, but the complete string written to stderr MUST be `Error: <message>` where `<message>` ends with a period.

  Example: the string written to stderr must be `Error: amount must be a number (e.g., 9.99 or 10).` — not `Error: amount must be a number (e.g., 9.99 or 10)` (missing period) and not `amount must be a number (e.g., 9.99 or 10).` (missing `Error: ` prefix).

- **Do not change:** The content of individual error messages themselves (only the formatting policy is being standardized).

---

### Clarification 7: Capitalized "Usage:" in parse error messages

- **Affects dimension:** ui_text_similarity_pct (35.4%)
- **Current spec location:** `api-surface.md`, parse error outputs / usage hint
- **Observed divergence:** Coder-3 used lowercase `"usage:"` in error messages that include a usage hint. Coders 1 and 2 used capitalized `"Usage:"`.
- **Required clarification:** Add the following note to any error message output that includes a usage hint:

  > The string `Usage:` MUST be capitalized exactly as shown. Lowercase `usage:` is not acceptable.

  Any error output that includes a reference to command syntax MUST use `Usage:` (capital U) not `usage:`.

- **Do not change:** The wording of the usage hint itself or the surrounding error message.

---

### Clarification 8: Handler I/O convention — no direct print() calls

- **Affects dimension:** api_surface_similarity_pct (15.3%) and class_count_divergence_pct (108.7%)
- **Current spec location:** `components.md`, handler components
- **Observed divergence:** Coder-3 called `print()` directly inside handler methods. Coders 1 and 2 returned data or delegated to the formatter via the entry point.
- **Required clarification:** Add the following invariant to every handler component definition in `components.md`:

  > Handlers MUST NOT call `print()`, write to `sys.stdout`, or write to `sys.stderr` directly. A handler computes its result and returns it to the caller. All terminal I/O is the exclusive responsibility of the CLI Entry Point: it receives the handler's return value, passes it to the appropriate formatter method, and writes the resulting string to stdout or stderr.

  This separation is required. Any handler that performs I/O directly is non-conformant.

- **Do not change:** The handler's core logic or the data it returns.

---

### Clarification 9: Test framework and organization

- **Affects dimension:** class_count_divergence_pct (108.7%)
- **Current spec location:** `cross-cutting.md`, testing section
- **Observed divergence:** Coder-1 wrote 0 test classes (function-based tests). Coders 2 and 3 wrote `unittest.TestCase` subclasses (38 and 13 classes respectively), but the large gap between 38 and 13 also contributed to divergence.
- **Required clarification:** Update the testing section of `cross-cutting.md` with:

  > The test suite MUST use Python's standard `unittest` module. Tests MUST be organized as methods on `unittest.TestCase` subclasses. Function-based test functions (not on a `TestCase` class) are not acceptable. The suite MUST be runnable with `python -m unittest discover`.

  Additionally, to bound the number of test classes: group tests by component, with one `TestCase` subclass per major component (e.g., `TestParser`, `TestStorage`, `TestHandlers`, `TestFormatter`). Coders MUST NOT create more than one `TestCase` class per component.

- **Do not change:** The requirement to test each command, edge cases for validation, or the use of standard library only.

---

### Clarification 10: ID no-reuse guarantee across sessions — persist last_id

- **Affects dimension:** loc_divergence_pct (32.5%) and api_surface_similarity_pct (15.3%)
- **Current spec location:** `algorithms.md`, ALG-001 (`generate_next_id`)
- **Observed divergence:** Coders 2 and 3 implemented `max(r.id for r in existing_records) + 1`, which resets to ID 1 if all expenses are deleted (because `max()` over an empty set returns 0 or raises an error). Coder-1 persisted a `last_id` field in the storage file, correctly honoring the no-reuse guarantee across sessions.
- **Required clarification:** Update ALG-001 in `algorithms.md`:

  > The no-reuse guarantee applies across sessions. If all expenses are deleted and new ones are added in a future session, the new expenses MUST NOT receive IDs that were previously assigned (even if no current expenses have those IDs).
  >
  > Implementations MUST persist the highest ID ever assigned as a `last_id` field alongside the expense list in the storage file. The storage file schema therefore contains both a `last_id: int` field and the `expenses` list.
  >
  > `generate_next_id` takes `last_id: int` as an additional parameter:
  > ```
  > generate_next_id(existing_records: List[Expense], last_id: int) -> int:
  >     if existing_records is empty:
  >         return last_id + 1
  >     return max(max(r.id for r in existing_records), last_id) + 1
  > ```
  >
  > After assigning a new ID, the storage layer MUST update `last_id` to the newly assigned value before saving.

  Also update `data-structures.md` to add `last_id: int` to the storage file schema definition.

- **Do not change:** The requirement that IDs are positive integers, or the overall storage file format (only add the `last_id` field).
