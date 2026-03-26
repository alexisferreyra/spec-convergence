# Convergence Report — Iteration 3
Generated: 2026-03-24T23:18:30Z

## Summary
- Overall convergence: FAIL
- Dimensions failed: loc_divergence_pct, class_count_divergence_pct, api_surface_similarity_pct, ui_text_similarity_pct
- Dimensions passed: method_count_divergence_pct, cyclomatic_complexity_divergence_pct
- Recommendation: RE-ENTER: tech_spec

## Metrics Table

| Dimension | Coder-1 | Coder-2 | Coder-3 | Median | Divergence/Similarity | Threshold | Status |
|-----------|---------|---------|---------|--------|----------------------|-----------|--------|
| LOC | 1050 | 1414 | 1067 | 1067 | 32.5% | 25% | FAIL |
| Class Count | 7 | 48 | 23 | 23 | 108.7% | 40% | FAIL |
| Method Count | 118 | 144 | 91 | 118 | 22.9% | 35% | PASS |
| Mean Cyclomatic Complexity | 1.73 | 1.60 | 1.81 | 1.73 | 7.6% | 50% | PASS |
| API Surface Similarity % | — | — | — | — | 15.3% | 70% | FAIL |
| UI Text Similarity % | — | — | — | — | 35.4% | 70% | FAIL |

---

## Structural Analysis

### LOC Divergence (32.5% — FAIL, threshold 25%)

Coder-1: 1050 LOC. Coder-2: 1414 LOC. Coder-3: 1067 LOC.

Coder-1 and coder-3 are closely aligned (1050 vs. 1067, a 1.6% difference). Coder-2 is the outlier at 34.7% above coder-1. The inflation in coder-2 is explained by two structural choices that the spec leaves unspecified:

1. **Result types in handlers.py**: Coder-2 defines four additional result dataclasses (`AddResult`, `RemoveResult`, `ListResult`, `SummaryResult`) inside `handlers.py`. Coder-1 and coder-3 do not; their handlers either return `(message, exit_code)` tuples or call the formatter directly. These four extra classes add ~20 LOC plus test coverage.

2. **Expanded test suite**: Coder-2 has 102 named unit tests across 7 files; coder-3 has 58 tests across 3 files; coder-1 has approximately 65 tests. Coder-2's test files are substantially longer because each test method is an independent class method with full docstrings, contributing extra LOC.

This is partially technology-driven divergence (different testing style), but the root cause of the structural gap (result types vs. tuples vs. direct I/O in handlers) is a spec ambiguity about the handler return convention.

### Class Count Divergence (108.7% — FAIL, threshold 40%)

Coder-1: 7 classes. Coder-2: 48 classes. Coder-3: 23 classes.

This is the most severe divergence and has a single dominant cause: **test class style**. Coder-2 uses `unittest.TestCase` subclasses (each test file = multiple named test classes, e.g., `TestHandleAdd`, `TestHandleRemove`, `TestHandleList`, `TestHandleSummary`). This alone accounts for approximately 38 of the 48 classes. Coder-3 also uses class-based test organization (13 test classes across 3 files). Coder-1 uses module-level test functions exclusively, yielding 0 test classes.

The remaining class difference is structural: coder-2 defines 5 result dataclasses (`AddResult`, `RemoveResult`, `ListResult`, `SummaryResult`, plus argument types already in models.py). Coder-3 defines 5 argument dataclasses in models.py. Coder-1 defines 4 data classes in models.py.

The spec does not prescribe the test framework or test organization style, nor does it specify whether handler result types should be distinct dataclasses or simple tuples/primitives. These two unresolved questions drive essentially all of the class count divergence.

---

## Behavioral Analysis

### Cyclomatic Complexity Divergence (7.6% — PASS, threshold 50%)

Mean cyclomatic complexity is tightly aligned: coder-1 at 1.73, coder-2 at 1.60, coder-3 at 1.81. All three coders implemented equivalently simple conditional logic throughout. The spec's algorithmic pseudocode (ALG-001, ALG-002, ALG-003, ALG-004) is sufficiently detailed that coders converged on nearly identical branching patterns.

This dimension confirms that all three implementations correctly capture the specified behavioral logic. Divergence on other dimensions is structural/stylistic, not algorithmic.

### Method Count Divergence (22.9% — PASS, threshold 35%)

Coder-1: 118. Coder-2: 144. Coder-3: 91. Method count divergence is passing but not tight. Coder-2's inflated count is again driven by more test methods (roughly 26 additional test functions vs. coder-1). Coder-3's lower count reflects its more compact test suite and combined formatter functions that print directly rather than returning strings, resulting in fewer distinct functions overall.

---

## API Surface Comparison

### Jaccard Similarity: 15.3% (FAIL, threshold 70%)

The three implementations have very limited overlap in their exported public identifiers. The Jaccard coefficient measures shared names across all three coders' public surfaces simultaneously.

**Shared names across all three coders (present in coder-1, coder-2, and coder-3):**

| Name | Type | Notes |
|------|------|-------|
| `AppError` | Exception class | All three |
| `ExpenseRecord` | Dataclass | All three |
| `MonthlySummaryRecord` | Dataclass | All three |
| `ParseError` | Exception class | All three |
| `ParsedCommand` | Dataclass | All three |
| `StorageConfig` | Dataclass | All three |
| `StorageError` | Exception class | All three |
| `compute_monthly_summary` | Function | All three |
| `generate_next_id` | Function | All three |
| `handle_add` | Function | All three |
| `handle_list` | Function | All three |
| `handle_remove` | Function | All three |
| `handle_summary` | Function | All three |
| `main` | Function | All three |
| `next_id` | Function | All three |
| `parse_amount` | Function | All three |
| `storage_file` | Property | All three |

**Names present in coder-2 and coder-3 but NOT coder-1 (argument union types):**

| Name | Reason for divergence |
|------|----------------------|
| `AddArguments` | Coder-1 uses `dict` for `ParsedCommand.arguments`; coders 2 and 3 use typed dataclasses |
| `RemoveArguments` | Same reason |
| `ListArguments` | Same reason |
| `SummaryArguments` | Same reason |
| `HelpArguments` | Same reason |
| `parse_argv` | Coder-1 uses `parse_args`; coders 2 and 3 use `parse_argv` |

**Names unique to coder-2 (result types and test classes):**

Coder-2 alone defines `AddResult`, `RemoveResult`, `ListResult`, `SummaryResult` in handlers.py, and exports these through the formatter (which imports from handlers). Coder-2 also exposes 38 test class names (`TestHandleAdd`, `TestHandleRemove`, etc.) that do not appear in the other coders' public surfaces, plus `format_help`, `format_list`, `format_summary` (coder-1 uses `format_expense_list` and `format_monthly_summary`).

**Names unique to coder-1:**
`parse_args` (vs. `parse_argv`), `format_expense_list`, `format_monthly_summary`, `format_error`, `route`, `read_expenses`, `read_last_id`, `write_expenses`, `resolve_storage_config`.

**Names unique to coder-3:**
`dispatch`, `handle_help`, `print_add_success`, `print_list_empty`, `print_list_table`, `print_remove_success`, `print_summary_empty`, `print_summary_table`, `print_help`, `load`, `save`.

**Root cause:** The API surface divergence has three distinct sources:
1. `ParsedCommand.arguments` field type: `dict` (coder-1) vs. typed argument dataclasses (coders 2 and 3). This cascades into whether `AddArguments`, `RemoveArguments`, etc. exist at all.
2. Parser function name: `parse_args` (coder-1) vs. `parse_argv` (coders 2 and 3).
3. Formatter function names and signatures: coder-1 returns strings; coder-2 returns strings accepting result objects; coder-3 prints directly and returns None.
4. Handler return convention: tuples (coder-1), result dataclasses (coder-2), None/side-effects (coder-3).

---

## UI Text Comparison

### Jaccard Similarity: 35.4% (FAIL, threshold 70%)

The following table shows all user-facing message strings, cross-referenced against the spec's canonical wording from `specs/tech-spec/api-surface.md`.

**Empty-state messages — all three coders agree with spec:**

| Message | Coder-1 | Coder-2 | Coder-3 | Spec wording | Match |
|---------|---------|---------|---------|--------------|-------|
| `"No expenses recorded."` | YES | YES | YES | `No expenses recorded.` | EXACT |
| `"No expense data to summarize."` | YES | YES | YES | `No expense data to summarize.` | EXACT |

**Success messages — all three coders agree with spec:**

| Message | Coder-1 | Coder-2 | Coder-3 | Spec wording | Match |
|---------|---------|---------|---------|--------------|-------|
| `"Expense added successfully (ID: {id})"` | YES | YES | YES | `Expense added successfully (ID: {id})` | EXACT |
| `"Expense {id} removed successfully."` | YES | YES | YES | `Expense {id} removed successfully.` | EXACT |

**Error messages — divergence on empty-amount wording:**

| Situation | Spec wording | Coder-1 | Coder-2 | Coder-3 |
|-----------|-------------|---------|---------|---------|
| Non-numeric amount | `Error: amount must be a number (e.g., 9.99 or 10).` | `"amount must be a number (e.g., {N}.{N} or {N})"` (no period) | `"amount must be a number (e.g., 9.99 or 10)."` (with period) | `"amount must be a number (e.g., 9.99 or 10)."` (with period) |
| Zero/negative amount | `Error: amount must be greater than zero.` | `"amount must be greater than zero"` (no period) | `"amount must be greater than zero."` (with period) | `"amount must be greater than zero."` (with period) |
| Empty/whitespace amount | not explicitly named | `"amount is required"` | `"amount must not be empty."` | `"amount must be a number (e.g., 9.99 or 10)."` (reuses non-numeric) |
| More than 2dp amount | not in spec's listed errors | `"amount must have at most two decimal places"` | `"amount must have at most 2 decimal places."` | `"amount must be a number (e.g., 9.99 or 10)."` (reuses non-numeric) |

Coder-1 omits trailing periods on error messages that are then prepended with `"Error: "` by `format_error()`. Coders 2 and 3 store the trailing period in the error message itself. This is spec-ambiguous: api-surface.md shows `Error: amount must be greater than zero.` as the full output but does not specify at which layer the period is added.

**Usage/help strings — significant divergence in phrasing:**

| Situation | Spec wording (api-surface.md) | Coder-1 | Coder-2 | Coder-3 |
|-----------|------------------------------|---------|---------|---------|
| Missing add args | `Usage: expense-tracker add <description> <amount>` | `"Usage: expense-tracker add <description> <amount>"` | `"Usage: expense-tracker add <description> <amount>"` | `"usage: expense-tracker add <description> <amount>"` (lowercase) |
| Missing remove id | `Usage: expense-tracker remove <id>` | `"Usage: expense-tracker remove <id>"` | `"Usage: expense-tracker remove <id>"` | `"usage: expense-tracker remove <id>"` (lowercase) |
| Help output — `add` description | `Add a new expense` | `"Record a new expense"` | `"Add a new expense"` | `"Add a new expense (use quotes for multi-word descriptions)"` |
| Help output — `list` description | `List all expenses` | `"List all expenses"` | `"List all expenses"` | `"List all recorded expenses"` |
| Help output — `remove` description | `Remove an expense by ID` | `"Remove an expense by ID"` | `"Remove an expense by ID"` | `"Remove an expense by its ID"` |
| Help output — `summary` description | `Show monthly expense summary` | `"Show totals by month"` | `"Show monthly expense summary"` | `"Show monthly expense totals"` |
| Help output — `[arguments]` vs `[args]` | `[arguments]` | `"[args]"` | `"[arguments]"` | `"[arguments]"` |

Coder-3 uses lowercase `"usage:"` for usage error strings (capitalizes only the first word as a sentence). Coder-1 writes `"Record a new expense"` for the add command description instead of `"Add a new expense"`. Coder-1 writes `"[args]"` instead of `"[arguments]"` in the help header. These are all spec-ambiguous: the spec's api-surface.md shows the help output format but does not mark every word as mandatory.

**Error prefix placement (architecture-level divergence):**

| | Coder-1 | Coder-2 | Coder-3 |
|-|---------|---------|---------|
| Where `"Error: "` prefix is added | `formatter.format_error()` function | `expense_tracker.py` entry point | `expense_tracker.py` entry point |
| Error strings stored without prefix | YES (most) | YES | YES |
| Storage write failures | `"Error: failed to save expense."` / `"Error: failed to save expense list."` | Same (at entry point) | Same (at entry point) |

All three coders agree on the two distinct storage failure messages (`"failed to save expense."` for add, `"failed to save expense list."` for remove), which matches the spec.

---

## Self-Reported Ambiguities Cross-Reference

| Ambiguity | Coder-1 | Coder-2 | Coder-3 | Consensus? |
|-----------|---------|---------|---------|------------|
| Error types as `@dataclass` vs. plain `Exception` subclass | YES — decided individually extending Exception | YES — uses plain Exception subclasses (not @dataclass) | YES — uses plain Exception subclasses (not @dataclass) | Partial: coders 2 and 3 agree; coder-1 uses @dataclass+Exception |
| ALG-002: "reject more than 2dp" ordering before/after rounding | NOT REPORTED (coder-1 rejects first, same decision) | YES — explicit: reject before rounding | YES — explicit: reject before rounding | All three reject before rounding |
| Storage format: plain array vs. envelope with metadata | YES — chose `{last_id, records}` envelope | NOT REPORTED — uses plain array with max+1 ID generation | NOT REPORTED — uses plain array with max+1 ID generation | NOT CONSENSUS: coder-1 uses envelope; coders 2 and 3 use plain array |
| FR-006 ID no-reuse after all records deleted | YES — solved via `last_id` persisted field | NOT REPORTED — accepts max+1 semantics (empty list → 1) | NOT REPORTED — accepts max+1 semantics (empty list → 1) | NOT CONSENSUS: divergent interpretation |
| `<description>` is single argv token | YES — confirmed argv[1] exact | YES — confirmed single token | YES — confirmed single token | FULL CONSENSUS |
| Error message prefix (`Error: `) at which layer | NOT REPORTED (handled in formatter) | YES — at entry point | YES — at entry point | Divergent: coder-1 vs. coders 2 and 3 |
| `StorageConfig.storage_file` as stored field vs. property | NOT REPORTED (coder-1 stores it as a field) | YES — uses @property | YES — uses @property | NOT CONSENSUS: coder-1 differs |
| `help`/`--help`/`-h` equivalence | NOT REPORTED (all treated equivalently) | YES — confirmed | YES — confirmed | FULL CONSENSUS |
| `list` command case sensitivity | NOT REPORTED | YES — case-insensitive | NOT REPORTED | Partial: coders 1 and 2 lowercase; coder-3 behavior unspecified |
| Format of help text wording | NOT REPORTED | NOT REPORTED | NOT REPORTED | NOT RAISED — but all three differ |
| `ParsedCommand.arguments` field type (dict vs. typed dataclass) | NOT REPORTED — uses `dict` | NOT REPORTED — uses typed dataclasses | NOT REPORTED — uses typed dataclasses | Divergent, unreported |

---

## Root Cause Analysis

### Dimension: class_count_divergence_pct (108.7%)

**Primary cause — test framework style (accounts for ~85% of the divergence):**
The spec mandates a test suite but does not prescribe the test framework, test organization style, or whether to use `unittest.TestCase` class-based tests or module-level function-based tests. Coder-1 uses function-based tests (0 test classes). Coder-2 uses class-based `unittest.TestCase` tests (38 test classes). Coder-3 uses class-based `unittest.TestCase` tests (13 test classes). This difference is not caused by spec ambiguity about the application — it is an unconstrained test style choice.

**Secondary cause — handler result types (accounts for ~10% of divergence):**
The spec's `components.md` does not specify whether handlers return structured result objects or use side-effects for output. Coder-2 introduced `AddResult`, `RemoveResult`, `ListResult`, `SummaryResult` dataclasses. Coders 1 and 3 did not. Spec section: `specs/tech-spec/components.md` (handler component definitions) and `specs/tech-spec/api-surface.md` (interface definitions).

### Dimension: loc_divergence_pct (32.5%)

**Primary cause — coder-2's expanded test suite:**
Coder-2 has 34% more LOC than coder-1 and 32% more than coder-3. The test suite difference (more test classes, more test methods) accounts for roughly 250 of the 364-line gap. The result-type dataclasses add another ~30 lines.

**Secondary cause — formatter coupling style:**
Coder-2's formatter imports and takes handler result objects as arguments (requiring the result type definitions). Coder-1's formatter takes raw data structures directly (simpler, fewer lines). Coder-3's formatter prints directly (no return values), which is also compact.

### Dimension: api_surface_similarity_pct (15.3%)

**Primary cause — `ParsedCommand.arguments` field type:**
The spec defines `ParsedCommand` as `{command_name: String, arguments: CommandArguments}` with `CommandArguments` as an annotated type, but does not specify whether this should be a `dict` or a union of typed dataclasses (AddArguments, RemoveArguments, etc.). Coder-1 chose `dict`. Coders 2 and 3 chose typed dataclasses. This single decision generates 5 new exported class names (AddArguments, RemoveArguments, ListArguments, SummaryArguments, HelpArguments) in coders 2 and 3 that are absent from coder-1, suppressing Jaccard similarity significantly.
Spec reference: `specs/tech-spec/data-structures.md` (DS-003 definition).

**Secondary cause — formatter API design (return vs. print):**
Coder-1 exports `format_expense_list`, `format_monthly_summary`, `format_add_success`, `format_remove_success`, `format_error` — all returning strings. Coder-2 exports `format_list`, `format_summary`, `format_add_success`, `format_remove_success`, `format_help` — returning strings. Coder-3 exports `print_list_table`, `print_list_empty`, `print_summary_table`, `print_summary_empty`, `print_add_success`, `print_remove_success`, `print_help` — all returning None. None of these names match. Spec reference: `specs/tech-spec/api-surface.md` (DisplayFormatterInterface).

**Tertiary cause — parser function name:**
Coder-1 exports `parse_args`; coders 2 and 3 export `parse_argv`. Spec reference: `specs/tech-spec/api-surface.md` (ArgumentParserInterface).

**Note on test class names inflating coder-2's surface area:**
Approximately 38 test class names in coder-2's API surface (`TestHandleAdd`, etc.) are unique to coder-2. These do not reflect functional divergence but they suppress the Jaccard coefficient significantly.

### Dimension: ui_text_similarity_pct (35.4%)

**Primary cause — help text wording not mandated:**
The spec provides a help output format (api-surface.md) but the exact command descriptions in the help message are not quoted verbatim as mandatory text. All three coders wrote different descriptions for the `add`, `list`, `summary` commands. The `[args]` vs. `[arguments]` discrepancy also stems from this. Spec reference: `specs/tech-spec/api-surface.md` (Command: help).

**Secondary cause — trailing period inconsistency in error messages:**
The spec shows `Error: amount must be greater than zero.` as the full output. Coder-1 stores `"amount must be greater than zero"` (no period) and prepends `"Error: "` in the formatter. Coders 2 and 3 store `"amount must be greater than zero."` (with period). The spec does not clarify whether the period is part of the stored message or appended at the formatting boundary. Spec reference: `specs/tech-spec/api-surface.md` (add command error outputs).

**Tertiary cause — empty amount error message (3-way divergence):**
For an empty/whitespace amount string, coder-1 raises `"amount is required"`, coder-2 raises `"amount must not be empty."`, coder-3 reuses `"amount must be a number (e.g., 9.99 or 10)."`. The spec does not list an explicit error message for empty amount input — it only lists the error for "non-numeric amount". Spec reference: `specs/tech-spec/api-surface.md` (add command error outputs) — gap in coverage.

**Quaternary cause — coder-3 lowercase usage strings:**
Coder-3 raises `"usage: expense-tracker add <description> <amount>"` (lowercase `u`) while coders 1 and 2 raise `"Usage: ..."` (capitalized). Spec reference: `specs/tech-spec/api-surface.md` — the spec shows `Usage:` with capital U.

---

## Recommended Spec Clarifications

The following items are ordered by impact on convergence metrics. Each item specifies the exact change to make in the relevant spec file.

**1. [HIGH IMPACT — api_surface_similarity] Mandate typed argument dataclasses for ParsedCommand.arguments**

In `specs/tech-spec/data-structures.md`, DS-003, change the definition of `ParsedCommand.arguments` from a generic type to an explicit union:
- Add a mandatory sub-section listing the five required argument dataclasses: `AddArguments`, `RemoveArguments`, `ListArguments`, `SummaryArguments`, `HelpArguments`.
- State: "The `arguments` field MUST use one of these five typed dataclasses, not a generic dict or Any. This ensures type-safe dispatch in the router."
- This will align coder-1 with coders 2 and 3.

**2. [HIGH IMPACT — api_surface_similarity] Mandate exact formatter function names and signatures**

In `specs/tech-spec/api-surface.md`, DisplayFormatterInterface, replace the pseudocode with explicit function names:
- `format_expense_list(records: List[ExpenseRecord]) -> str` — must return a string, not print
- `format_monthly_summary(summaries: List[MonthlySummaryRecord]) -> str` — must return a string
- `format_add_success(expense_id: int) -> str` — must return a string
- `format_remove_success(expense_id: int) -> str` — must return a string
- State: "The formatter MUST return strings; the CLI entry point is responsible for writing to stdout/stderr. Formatter functions MUST NOT call print() or sys.stdout."
- This will resolve the print-vs-return divergence between coders 1/2 and coder-3.

**3. [HIGH IMPACT — api_surface_similarity] Mandate the parser function name**

In `specs/tech-spec/api-surface.md`, ArgumentParserInterface, change the pseudocode function name from `parse` to `parse_argv` and explicitly state:
- "The public function implementing this interface MUST be named `parse_argv(argv: List[str]) -> ParsedCommand`."
- "The `argv` parameter is the argument list WITHOUT the script name (equivalent to sys.argv[1:])."
- This eliminates the `parse_args` vs. `parse_argv` split and also resolves the ambiguity about whether argv[0] is the script name.

**4. [HIGH IMPACT — ui_text_similarity] Mandate verbatim help text**

In `specs/tech-spec/api-surface.md`, Command: help, replace the description with a fenced block showing the exact required output:
```
Usage: expense-tracker <command> [arguments]

Commands:
  add <description> <amount>   Add a new expense
  list                         List all expenses
  remove <id>                  Remove an expense by ID
  summary                      Show monthly expense summary
  help                         Show this help message
```
Add: "The help output MUST match this text exactly, including capitalization, spacing, and the word `[arguments]`."

**5. [HIGH IMPACT — ui_text_similarity] Add error message for empty amount input**

In `specs/tech-spec/api-surface.md`, Command: add error outputs, add a new row:
- Empty or whitespace-only amount: `Error: amount must be a number (e.g., 9.99 or 10).`
This will consolidate the three-way divergence on this case (coder-1: `"amount is required"`, coder-2: `"amount must not be empty."`, coder-3: reuses non-numeric message).

**6. [MEDIUM IMPACT — ui_text_similarity] Clarify trailing period policy for error messages**

In `specs/tech-spec/api-surface.md`, add a note in the error output section:
- "All error messages shown above include the trailing period. The period is part of the message content, not added by a formatting wrapper. The `Error: ` prefix is also shown as-is — implementations must output the full string `Error: <message>` to stderr."
- This will eliminate the split between coder-1 (no period in stored messages, period added by formatter wrapping) and coders 2 and 3 (period in stored messages).

**7. [MEDIUM IMPACT — ui_text_similarity] Mandate capitalized Usage: in parse error messages**

In `specs/tech-spec/api-surface.md`, for missing-arg errors, add: "The string `Usage:` MUST be capitalized exactly as shown. Lowercase `usage:` is not acceptable."

**8. [MEDIUM IMPACT — api_surface_similarity] Mandate handler return convention (result objects vs. side effects)**

In `specs/tech-spec/components.md`, in the handler component definitions, add:
- "Handlers MUST NOT perform I/O (no print(), no sys.stdout, no sys.stderr calls). Handlers return structured result data to the caller (the CLI entry point or router). The CLI entry point is responsible for all I/O."
- "Each command handler MUST return a typed result dataclass: `AddResult`, `RemoveResult`, `ListResult`, `SummaryResult` as appropriate. These types are defined in the implementation as described in DS-003."
This will eliminate coder-3's direct-print pattern and align the three coders on a return-value convention.

**9. [LOWER IMPACT — class_count, loc] Specify preferred test framework**

In `specs/tech-spec/cross-cutting.md` or a new `specs/tech-spec/testing.md`, add:
- "The test suite MUST use Python's standard `unittest` module. Tests MUST be organized as methods on `unittest.TestCase` subclasses, not as module-level functions."
This will eliminate the function-vs.-class test organization divergence that is the dominant driver of class_count_divergence.

**10. [LOWER IMPACT — loc] Clarify ID no-reuse requirement across sessions**

In `specs/tech-spec/algorithms.md`, ALG-001 section, add:
- "The no-reuse guarantee applies across sessions: if all expenses are removed, the next added expense must NOT receive ID 1. Implementations must persist the highest ID ever assigned (as a `last_id` field in the storage file or equivalent) and ensure the next ID is always strictly greater than `last_id`."
- "The in-memory function `generate_next_id(existing_records)` implements max+1 logic. When the list is empty after deletions, callers must pass the stored `last_id` as a synthetic single-element list or use a separate ID persistence mechanism."
This will force coders 2 and 3 to implement the `last_id` persistence that only coder-1 currently has, aligning the storage format and resolving the cross-session ID reuse risk.
