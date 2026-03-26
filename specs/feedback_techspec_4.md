# Tech Spec Feedback — Iteration 4

## Context

These clarifications are needed because the following convergence dimensions failed:

- `api_surface_similarity_pct`: 39.2% (threshold: ≥70%) — FAIL
- `ui_text_similarity_pct`: 49.9% (threshold: ≥70%) — FAIL

All structural dimensions passed (LOC 13.8%, Class 5.0%, Method 19.1%, Cyclomatic 6.4%). Re-entering at tech spec only. The high-level spec is correct and must not change.

---

## Required Clarifications

### Clarification 1: Prohibit additional public formatter functions beyond the mandated six

- **Affects dimension:** api_surface_similarity_pct
- **Current spec location:** `api-surface.md`, `DisplayFormatterInterface` / formatter module public API
- **Observed divergence:** Coder-2 added a public `format_help()` function in `formatter.py` to avoid embedding a large help text string in `router.py`. Coders 1 and 3 inlined the help text in `router.py` without a named formatter function. This adds `format_help` to Coder-2's public API surface only, causing divergence.
- **Required clarification:** Add the following constraint to `api-surface.md` under `DisplayFormatterInterface`:

  > The formatter module MUST expose EXACTLY these six public functions and no others: `format_expense_list`, `format_monthly_summary`, `format_add_success`, `format_remove_success`, `format_error`, `format_empty`. Additional public functions (e.g., `format_help`) are NOT permitted. The help text string MUST be defined as a module-level constant or inlined directly in `router.py` (the dispatch function), NOT as a named public function in `formatter.py`. No other public function may be added to `formatter.py` under any circumstance.

- **Do not change:** The six mandated formatter function signatures, their return types, or the help text content itself.

---

### Clarification 2: Mandate exact test method names per TestCase class

- **Affects dimension:** api_surface_similarity_pct (dominant contributor — accounts for ~50% of divergence)
- **Current spec location:** `cross-cutting.md`, testing section
- **Observed divergence:** The three coders wrote 75, 101, and 92 tests respectively with substantially different test method names for the same test cases. Examples: `test_add_missing_all_args` (Coder-1) vs. `test_add_missing_both_args` (Coders 2 & 3); `test_load_corrupt_json_raises_storage_error` (Coder-1) vs. `test_load_corrupt_file_raises_storage_error` (Coder-2) vs. `test_load_raises_storage_error_on_corrupt_json` (Coder-3). The API surface extractor includes all public methods, and the large non-overlapping set of test method names drives the overall Jaccard score below threshold.
- **Required clarification:** Add a mandatory test method naming table to `cross-cutting.md` specifying the required test method name for each scenario. The rules are:

  1. All test methods MUST follow the pattern `test_<scenario>` where `<scenario>` is drawn from the canonical vocabulary below.
  2. Use the following canonical scenario terms (no synonyms permitted):
     - `missing_file` (NOT `absent_file`, `no_file`, `file_not_found`)
     - `corrupt_json` (NOT `corrupt_file`, `invalid_json`, `bad_json`)
     - `missing_args` (NOT `missing_both_args`, `missing_all_args`, `no_args`)
     - `invalid_amount` (NOT `bad_amount`, `wrong_amount`)
     - `negative_amount` (NOT `negative`, `below_zero`)
     - `zero_amount` (NOT `zero`, `amount_zero`)
     - `empty_description` (NOT `blank_description`, `no_description`)
     - `invalid_id` (NOT `bad_id`, `wrong_id`, `non_integer_id`)
     - `not_found` (NOT `id_not_found`, `missing_id`, `no_such_id`)
     - `empty_list` (NOT `no_expenses`, `empty`, `no_records`)
     - `single_item` (NOT `one_item`, `single_record`, `one_expense`)
     - `multiple_items` (NOT `many_items`, `several_items`, `multiple_records`)
     - `monthly_filter` (NOT `filter_by_month`, `month_filter`, `by_month`)
     - `atomic_write` (NOT `atomic_save`, `safe_write`, `temp_file_write`)
     - `round_trip` (NOT `save_load`, `persist_reload`, `write_read`)

  The spec must also mandate the exact number of tests per TestCase class (append to the testing section of `cross-cutting.md`):
  - `TestStorage`: exactly `test_load_missing_file`, `test_load_corrupt_json`, `test_round_trip`, `test_atomic_write`
  - `TestIDGenerator`: exactly `test_empty_store`, `test_existing_records`, `test_monotonic_increment`
  - `TestExpenseManager`: exactly `test_add_valid`, `test_add_missing_args`, `test_add_invalid_amount`, `test_add_negative_amount`, `test_add_zero_amount`, `test_add_empty_description`, `test_remove_valid`, `test_remove_not_found`, `test_remove_invalid_id`, `test_list_empty`, `test_list_multiple_items`, `test_summarize_empty`, `test_summarize_monthly_filter`, `test_summarize_multiple_months`
  - `TestFormatter`: exactly `test_format_expense_list_empty`, `test_format_expense_list_single_item`, `test_format_expense_list_multiple_items`, `test_format_monthly_summary_empty`, `test_format_monthly_summary_multiple_months`, `test_format_add_success`, `test_format_remove_success`, `test_format_error`, `test_format_empty`
  - `TestRouter`: exactly `test_add_command`, `test_remove_command`, `test_list_command`, `test_summary_command`, `test_unknown_command`, `test_help_command`, `test_missing_args`

- **Do not change:** The number of TestCase classes (one per component), which behaviors must be tested, or the assertion logic within tests.

---

### Clarification 3: Define `storage_file` as a mandatory public property on StorageConfig

- **Affects dimension:** api_surface_similarity_pct
- **Current spec location:** `data-structures.md`, `StorageConfig` (DS-004)
- **Observed divergence:** Coders 1 and 2 expose `storage_file` as a public `@property` on `StorageConfig` (computed as `os.path.join(self.storage_dir, self.filename)`). Coder-3 treats the computed path as internal to `Storage.__init__` and does not expose it as a public property at all.
- **Required clarification:** Add the following to the `StorageConfig` definition in `data-structures.md`:

  > `StorageConfig` MUST expose a `storage_file` read-only property decorated with `@property` that returns the full file path as a `str`, computed as `os.path.join(self.storage_dir, self.filename)`. This property MUST be public (no leading underscore). Implementations MUST NOT treat the computed path as an internal detail of `Storage.__init__`; it must be accessible from any code that holds a `StorageConfig` instance.

- **Do not change:** The `storage_dir` and `filename` fields, the platform detection logic in `Storage.__init__`, or any other field on `StorageConfig`.

---

### Clarification 4: Prohibit substring forms of the "No expense with ID" error message

- **Affects dimension:** ui_text_similarity_pct
- **Current spec location:** `api-surface.md`, Command: `remove`, error outputs
- **Observed divergence:** Coder-2 produces both `"No expense with ID {N}"` and `"No expense with ID {N} found."` as distinct extractable string literals, indicating the message is assembled in two steps (e.g., `"No expense with ID " + str(id)` as an intermediate expression and then `... + " found."` appended later, or the partial form appears in a docstring or intermediate variable). Coders 1 and 3 produce only the complete message.
- **Required clarification:** Add the following to `api-surface.md` under the `remove` command error output:

  > The error message for a missing ID MUST be assembled as a single expression using an f-string: `f"No expense with ID {expense_id} found."`. The partial form `"No expense with ID "` MUST NOT appear as a separate string literal, docstring text, intermediate variable, or string concatenation operand anywhere in the codebase. Any helper function that builds this message MUST construct the entire string in one expression and return it directly.

- **Do not change:** The exact wording of the error message `No expense with ID {N} found.` (capital N, period at end).

---

### Clarification 5: Prohibit embedding user-facing message text in docstrings

- **Affects dimension:** ui_text_similarity_pct (dominant contributor — accounts for most of the score depression)
- **Current spec location:** `cross-cutting.md`, documentation/code style section
- **Observed divergence:** Coders 1 and 2 embed user-facing message strings or fragments of them inside function docstrings and test docstrings (e.g., a docstring says `"returns 'No expenses recorded.'"` or references `"Error: "` prefix text). These quoted fragments are extracted by the comparator as additional UI text strings alongside the actual message constants, inflating the Jaccard denominator with non-matching strings. Coder-3 has 28 extracted strings; Coders 1 and 2 have 40 and 32 respectively — the difference is entirely from docstring-embedded fragments.
- **Required clarification:** Add the following rule to `cross-cutting.md` under documentation/code style:

  > Docstrings MUST NOT embed the exact text of user-facing message strings as quoted or unquoted literal fragments. A docstring MAY describe behavior by reference (e.g., `"Returns the empty-state message string."`) but MUST NOT reproduce the actual message content (e.g., do NOT write `"returns 'No expenses recorded.'"` in a docstring). All message constants MUST be defined in exactly one location (either a module-level constant or the return expression) and MUST NOT appear as literal strings inside docstrings, comments, test method docstrings, or any string that is not the actual output expression.

- **Do not change:** The requirement to include docstrings on public functions, or the content of the message strings themselves.
