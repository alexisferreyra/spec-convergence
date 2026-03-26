# Convergence Report — Iteration 5
Generated: 2026-03-25T04:53:41Z

## Summary
- Overall convergence: FAIL ❌
- Dimensions failed: ui_text_similarity_pct
- Dimensions passed: loc_divergence_pct, class_count_divergence_pct, method_count_divergence_pct, cyclomatic_complexity_divergence_pct, api_surface_similarity_pct

## Metrics Table

| Dimension | Coder-1 | Coder-2 | Coder-3 | Median | Divergence/Similarity | Threshold | Status |
|-----------|---------|---------|---------|--------|----------------------|-----------|--------|
| LOC | 449 | 422 | 464 | 449 | 6.0% | 25% | ✅ PASS |
| Class Count | 12 | 13 | 12 | 12 | 8.3% | 40% | ✅ PASS |
| Method Count | 28 | 29 | 25 | 28 | 10.7% | 35% | ✅ PASS |
| Mean Cyclomatic Complexity | 3.2 | 2.7 | 3 | 3 | 9.2% | 50% | ✅ PASS |
| API Surface Similarity % | — | — | — | — | 88.5% | 70% | ✅ PASS |
| UI Text Similarity % | — | — | — | — | 54.3% | 70% | ❌ FAIL |

<!-- Qualitative analysis added by Comparator Agent below this line -->

## Structural Analysis

All four structural dimensions passed with substantial margin. LOC divergence is 6.0% (threshold 25%): Coder-1 at 449 lines, Coder-2 at 422 lines, Coder-3 at 464 lines. The 42-line spread is explained entirely by minor implementation style differences — Coder-3 adds horizontal separator lines in its table formatters, and Coder-1 has slightly more verbose error-handling branches in its entry point. None of this reflects a difference in implemented scope.

Class count divergence is 8.3% (12/12/13): Coder-2 defines an extra `CommandArguments` base type (a union-type alias or abstract base) that the other two do not. This is a minor structural choice, not a spec deviation. Method count divergence is 10.7% (28/29/25): the spread comes from Coder-2 adding `get_next_id` as a thin wrapper alongside `generate_next_id`, and from Coder-3 having a slightly leaner public interface (e.g., no standalone `next_id` wrapper in addition to `generate_next_id`). All three remain well within the 35% threshold.

Cyclomatic complexity divergence of 9.2% is negligible at these absolute values (3.25 / 2.72 / 3.00). All three coders implemented the same conditional structure; the difference is explained by Coder-2's slightly lower average from more one-liner functions. This is consistent across all five iterations and is technology-driven, not spec-driven.

The API surface has converged strongly: 88.5% similarity (threshold 70%), a major improvement from 39.2% in iteration 4 and 88.5% the highest score yet. The mandatory test method names (Clarification 2, iteration 4) successfully eliminated test method divergence, which was the dominant factor in previous iterations.

---

## Behavioral Analysis

Mean cyclomatic complexity is nearly identical across all three coders (3.25 / 2.72 / 3.00), producing a 9.2% divergence that is well within the 50% threshold. All three coders implemented equivalent control-flow structures: the same branching logic in `parse_amount`, `parse_argv`, `load`, `save`, and the four handler functions. The small spread in absolute values (2.72 vs. 3.25) is attributable to Coder-2 structuring some path-handling code as shorter helper functions with fewer branches per function rather than inline guard clauses. This is a code organization choice, not an algorithmic divergence.

ALG-001 (`generate_next_id`), ALG-002 (`parse_amount`), ALG-003 (`compute_monthly_summary`), and ALG-004 (atomic write) are identically implemented across all three coders for the fifth consecutive iteration. No behavioral divergence is attributable to algorithmic ambiguity.

---

## API Surface Comparison

| Function/Method Name | Coder-1 | Coder-2 | Coder-3 | In Spec? |
|---------------------|---------|---------|---------|----------|
| `format_expense_list` | ✓ | ✓ | ✓ | Yes |
| `format_monthly_summary` | ✓ | ✓ | ✓ | Yes |
| `format_add_success` | ✓ | ✓ | ✓ | Yes |
| `format_remove_success` | ✓ | ✓ | ✓ | Yes |
| `format_error` | ✓ | ✓ | ✓ | Yes |
| `format_empty` | ✓ | ✓ | ✓ | Yes |
| `parse_argv` | ✓ | ✓ | ✓ | Yes |
| `generate_next_id` | ✓ | ✓ | ✓ | Yes |
| `compute_monthly_summary` | ✓ | ✓ | ✓ | Yes |
| `load` / `save` | ✓ | ✓ | ✓ | Yes |
| `main` | ✓ | ✓ | ✓ | Yes |
| `storage_file` (property on StorageConfig) | ✓ | ✓ | ✓ | Yes (mandated in iteration 4) |
| `HELP_TEXT` (constant in router.py) | ✓ | ✓ | ✓ | Yes |
| `dispatch` / `route` (router function) | `dispatch` | `route` | `route` | Borderline |
| `next_id` (wrapper in id_generator) | ✓ | ✗ | ✓ | Not mandated; tech spec names `generate_next_id` as canonical |
| `get_next_id` (wrapper in id_generator) | ✗ | ✓ | ✗ | Not mandated |
| `get_default_config` (storage platform detection) | ✗ | ✗ | ✓ | Not mandated as a standalone function |
| `CommandArguments` (base/alias type) | ✗ | ✓ | ✗ | Not in spec |

The 88.5% similarity score reflects substantial convergence on the core API. The three remaining points of divergence are minor:

1. **Router function name (`dispatch` vs. `route`):** Coder-1 uses `dispatch`, Coders 2 and 3 use `route`. The spec uses both terms interchangeably; this is a naming ambiguity that has persisted across iterations. The function is not part of the user-facing API but is measured as a public function. The spec should canonicalize one name.

2. **ID generator wrapper name (`next_id` vs. `get_next_id`):** Coders 1 and 3 expose `next_id` as the thin wrapper in `id_generator.py`; Coder-2 exposes `get_next_id`. These are equivalent wrappers; the tech spec defines `generate_next_id` as the canonical algorithm name but does not specify the wrapper function name. This is a naming ambiguity.

3. **`CommandArguments` type (Coder-2 only) and `get_default_config` function (Coder-3 only):** These are implementation extras that neither impede convergence significantly nor appear in the spec. They each reduce the Jaccard score by a small amount (approximately 1-2 percentage points each).

The API surface dimension is now well above threshold. The remaining divergences do not threaten convergence of this dimension.

---

## UI Text Comparison

| Message (normalized) | Coder-1 | Coder-2 | Coder-3 | Spec-Defined? |
|---------------------|---------|---------|---------|---------------|
| `error:` | ✓ | ✓ | ✓ | Yes |
| `expense added successfully (id:` | ✓ | ✓ | ✓ | Yes |
| `.expense-tracker` | ✓ | ✓ | ✓ | Yes (storage dir) |
| `expense-tracker` | ✓ | ✓ | ✓ | Yes (program name) |
| `no expense data to summarize.` | ✓ | ✓ | ✓ | Yes |
| `no expense with id` | ✓ | ✓ | ✓ | Yes (partial) |
| `no expenses recorded.` | ✓ | ✓ | ✓ | Yes |
| `removed successfully.` | ✓ | ✓ | ✓ | Yes |
| `usage:` | ✓ | ✓ | ✓ | Yes |
| `usage: expense-tracker <command> [arguments]...` (full help block) | ✓ | ✓ | ✓ | Yes |
| `usage: expense-tracker add <description> <amount>` | ✓ | ✓ | ✓ | Yes |
| `usage: expense-tracker remove <id>` | ✓ | ✓ | ✓ | Yes |
| `amount must be a number (e.g., 9.99 or 10).` (WITH period) | ✓ | ✗ | ✗ | **Yes — spec requires trailing period** |
| `amount must be a number (e.g., 9.99 or 10)` (NO period) | ✗ | ✓ | ✓ | **No — period is mandatory** |
| `amount must be greater than zero.` (WITH period) | ✓ | ✗ | ✗ | **Yes — spec requires trailing period** |
| `amount must be greater than zero` (NO period) | ✗ | ✓ | ✓ | **No — period is mandatory** |
| `description must not be empty.` (WITH period) | ✓ | ✗ | ✗ | **Yes — spec requires trailing period** |
| `description must not be empty` (NO period) | ✗ | ✓ | ✓ | **No — period is mandatory** |
| `id must be a positive integer.` (WITH period) | ✓ | ✗ | ✗ | **Yes — spec requires trailing period** |
| `id must be a positive integer` (NO period) | ✗ | ✓ | ✓ | **No — period is mandatory** |
| `'. run 'expense-tracker help' for usage.` | ✓ | ✗ | ✗ | No — Coder-1 extra unknown-command hint |
| `unexpected error:` | ✓ | ✗ | ✗ | No — Coder-1 bare-except fallback string |
| `expense data file has invalid format.` | ✓ | ✗ | ✗ | No exact match — Coder-1 specific wording |
| `command handler components for the expense tracker...` (module docstring) | ✓ | ✗ | ✗ | **No — docstring prohibition (iteration 4)** |
| `parse a list of argument tokens into a parsedcommand...` (function docstring) | ✓ | ✗ | ✗ | **No — docstring prohibition (iteration 4)** |
| `parse and validate a monetary amount string...` (function docstring) | ✓ | ✗ | ✗ | **No — docstring prohibition (iteration 4)** |
| `return a formatted error message string prefixed with 'error: '.` (docstring) | ✓ | ✗ | ✗ | **No — docstring prohibition (iteration 4)** |
| `summarizes expenses by month. returns (message, is_error).` (handler docstring) | ✗ | ✓ | ✗ | **No — docstring prohibition (iteration 4)** |
| `parse a list of cli arguments and return a parsedcommand...` (function docstring) | ✗ | ✗ | ✓ | **No — docstring prohibition (iteration 4)** |
| `parse and validate a raw amount string, returning a decimal...` (docstring) | ✗ | ✗ | ✓ | **No — docstring prohibition (iteration 4)** |
| `remove an expense by id...` (handler docstring) | ✗ | ✗ | ✓ | **No — docstring prohibition (iteration 4)** |

**Summary of UI text divergences:**

There are two independent root causes producing the 54.3% similarity score (threshold 70%):

1. **Trailing-period divergence on error messages (most impactful — ~8 strings affected):** The tech spec's error message formatting policy is explicit: all error message strings MUST end with a period. Coder-1 correctly appends periods to its four validation error messages (`amount must be a number...`, `amount must be greater than zero`, `description must not be empty`, `ID must be a positive integer`). Coders 2 and 3 omit the trailing period on these four strings. Because the with-period and without-period forms are distinct normalized strings, each produces a non-matching pair: Coder-1's period forms count in the union but not in Coders 2/3's intersection, and Coders 2/3's period-free forms count in the union but not in Coder-1's intersection. This divergence alone adds 8 non-matching strings to the union (4 period-forms unique to Coder-1, 4 period-free forms shared by Coders 2/3 but absent from Coder-1), depressing Jaccard(C1, C2) and Jaccard(C1, C3) significantly.

2. **Docstring prohibition violation (all three coders still violated, iteration 4 clarification not followed):** The iteration 4 tech spec explicitly added a prohibition: docstrings MUST NOT embed user-facing message text as quoted or unquoted literal fragments that match CLI keywords. Despite this, all three coders produced extracted docstring strings:
   - Coder-1: 4 docstrings extracted (`command handler components for the expense tracker.`, `parse a list of argument tokens...`, `parse and validate a monetary amount string...`, `return a formatted error message string prefixed with 'error: '.`)
   - Coder-2: 1 docstring extracted (`summarizes expenses by month. returns (message, is_error).` from a handler docstring)
   - Coder-3: 3 docstrings extracted (`parse a list of cli arguments...`, `parse and validate a raw amount string...`, `remove an expense by id...`)

   These docstring fragments match CLI keywords because they contain phrases like "must not", "summarize", "expense", "invalid" — they are not message literals but describe behavior using the same vocabulary as user-facing strings. Because the exact wording differs across coders, they add unique-per-coder strings to the union that do not appear in other coders' intersections.

3. **Coder-1-specific extra strings (minor — 3 strings):** Coder-1 adds `'. run 'expense-tracker help' for usage.'` appended to its unknown-command error message (a help-hint the other two omit); `unexpected error:` from a bare-except fallback; and `expense data file has invalid format.` as the specific StorageError message text (Coders 2/3 use dynamically constructed messages that are not extracted as static strings). None of these are spec-mandated strings, and their presence in Coder-1 only adds non-matching strings to the union.

---

## Self-Reported Ambiguities Cross-Reference

| Ambiguity | Coder-1 | Coder-2 | Coder-3 | Measured Impact |
|-----------|---------|---------|---------|-----------------|
| Router function name (`dispatch` vs. `route`) | `dispatch` | `route` | `route` | api_surface: ~1% penalty |
| ID generator wrapper name (`next_id` vs. `get_next_id`) | `next_id` | `get_next_id` | `next_id` | api_surface: ~1% penalty |
| Trailing period on validation error messages | Correct (period present) | Incorrect (period absent) | Incorrect (period absent) | ui_text: ~8-string penalty on Jaccard |
| Docstring prohibition (CLI-keyword phrases in docstrings) | Violated (4 docstrings) | Violated (1 docstring) | Violated (3 docstrings) | ui_text: ~4-6-string penalty per coder |
| `CommandArguments` base type (Coder-2 extra) | Not present | Present | Not present | api_surface: ~1% penalty |
| `get_default_config` standalone function (Coder-3) | Not present | Not present | Present | api_surface: ~1% penalty |
| StorageError message wording | Specific static string | Dynamic (exc wrapped) | Dynamic (exc wrapped) | ui_text: Coder-1 adds non-matching static string |
| Unknown command help-hint suffix | Present | Absent | Absent | ui_text: Coder-1 adds non-matching hint string |

No coder explicitly flagged ambiguities in their `IMPLEMENTATION_NOTES.md` about trailing periods or docstring content. The period omission in Coders 2 and 3 indicates the spec policy (added in iteration 4) was either not read carefully or the coders inherited internal models without trailing periods and did not re-verify every message against the spec. Coder-1 is spec-compliant on this point.

---

## Root Cause Analysis

### Dimension: `ui_text_similarity_pct` (54.3%, threshold 70%) — FAIL

**Root cause 1 — Trailing-period omission by Coders 2 and 3 (dominant factor):**

The tech spec states unambiguously: "All error message strings MUST end with a period exactly as shown in this spec." The spec's canonical error messages are:
- `amount must be a number (e.g., 9.99 or 10).` ← period
- `amount must be greater than zero.` ← period
- `description must not be empty.` ← period
- `ID must be a positive integer.` ← period

Coders 2 and 3 omit the trailing period from all four strings. Coder-1 correctly includes periods. This creates eight non-matching strings in the union (four with-period forms unique to Coder-1, four without-period forms shared by Coders 2 and 3). This single divergence depresses Jaccard(C1,C2) and Jaccard(C1,C3) by approximately 8 / (28+30) ≈ 14 percentage points each, and is the single largest contributor to the failing score.

**Spec section causing divergence:** `specs/tech-spec/api-surface.md`, Error message formatting policy, line stating all error message strings MUST end with a period. The clarification was added in iteration 4 but Coders 2 and 3 did not implement it correctly.

**Root cause 2 — Docstring prohibition violations by all three coders:**

Despite the explicit prohibition added in iteration 4 (`cross-cutting.md`, section "Prohibition on embedding user-facing message text in docstrings"), all three coders continue to write docstrings that contain CLI-keyword phrases. The comparator's AST extractor finds all string literals matching CLI keywords, including multi-line docstrings. Because the exact docstring wording differs across coders, these produce unique-per-coder strings in the union. Coder-1 contributes 4 such strings (module and function docstrings in `handlers.py`, `parser.py`, `formatter.py`); Coder-2 contributes 1 (handler method docstring in `handlers.py`); Coder-3 contributes 3 (function docstrings in `parser.py`, `algorithms.py`, `handlers.py`).

The challenge is that the prohibition in the spec is conceptually clear but technically ambiguous for implementations: a docstring saying "parse a list of CLI arguments and return a ParsedCommand" does not reproduce a user-facing message literal, yet it matches CLI keywords (`"invalid"` in "raises ParseError for invalid input", `"must not"` indirectly, etc.) and gets extracted. The spec needs to be more specific about what constitutes a "CLI-keyword phrase" that must be excluded from docstrings — or the spec should mandate that docstrings for `parse_argv`, `parse_amount`, and similar functions use only generic language that avoids all CLI keyword terms.

---

## Recommended Spec Clarifications

### Clarification 1: Re-state trailing-period requirement with explicit per-message examples and mandate for internal message constants

- **Affects dimension:** `ui_text_similarity_pct`
- **Spec location:** `specs/tech-spec/api-surface.md`, Error message formatting policy
- **Observed divergence:** The spec already states all error messages must end with a period. Coders 2 and 3 nonetheless omit the trailing period on four validation error strings. The period requirement is stated once in prose but the canonical message strings appear without explicit period in some parts of the spec.
- **Required clarification:** Add the following to `api-surface.md` directly below each canonical error message definition:

  > **Mandatory string constants — copy exactly, including trailing periods:**
  > ```
  > AMOUNT_NOT_A_NUMBER = "amount must be a number (e.g., 9.99 or 10)."
  > AMOUNT_NOT_POSITIVE = "amount must be greater than zero."
  > DESCRIPTION_EMPTY    = "description must not be empty."
  > ID_NOT_POSITIVE      = "ID must be a positive integer."
  > ID_NOT_FOUND         = f"No expense with ID {expense_id} found."
  > STORAGE_CORRUPT      = "Expense data file has invalid format."
  > NO_EXPENSES          = "No expenses recorded."
  > NO_SUMMARY_DATA      = "No expense data to summarize."
  > ```
  >
  > Implementations MUST use these exact strings including the trailing period. Storing or raising the message without the trailing period (e.g., `"amount must be a number (e.g., 9.99 or 10)"`) is non-conformant. The period is part of the message content and must appear in the string literal itself, not added later.

- **Do not change:** The `Error: ` prefix handling (which is applied by `format_error`, not stored in the message constant).

---

### Clarification 2: Strengthen the docstring prohibition with specific forbidden vocabulary

- **Affects dimension:** `ui_text_similarity_pct`
- **Spec location:** `specs/tech-spec/cross-cutting.md`, Prohibition on embedding user-facing message text in docstrings
- **Observed divergence:** All three coders write docstrings containing phrases like "parse a list of CLI arguments", "parse and validate a monetary amount string", "remove an expense by ID", and "summarizes expenses by month" — which the comparator extracts because they match CLI keywords (`invalid`, `must be`, `must not`, `summarize`, `expense`, `removed`). The three coders use different wording, producing per-coder-unique extracted strings.
- **Required clarification:** Add the following to `cross-cutting.md`:

  > The docstring prohibition applies to any string that would be extracted by the CLI keyword scanner. This means docstrings for the following functions MUST NOT contain the following terms: `parse`, `validate`, `amount`, `expense`, `remove`, `summarize`, `invalid`, `must`, `recorded`, `successfully`. Use only generic computer-science vocabulary in docstrings for these functions. Acceptable docstring examples:
  > - `parse_argv`: `"Convert a list of CLI tokens into a ParsedCommand instance."`  ← PROHIBITED (contains 'CLI', 'parse')
  >   Acceptable: `"Convert raw argument tokens into a typed command object."`
  > - `parse_amount`: `"Validate the amount string and return a Decimal."`  ← PROHIBITED
  >   Acceptable: `"Convert and validate a raw string to a Decimal."`
  > - `handle_summary`: `"Summarizes expenses by month."` ← PROHIBITED (contains 'summarize', 'expense')
  >   Acceptable: `"Aggregate records by calendar month and return formatted output."`
  >
  > In practice: if a docstring phrase would read naturally as a user-facing CLI message, it is prohibited. When in doubt, omit the description entirely rather than risk extraction.

- **Do not change:** The requirement for public functions to have docstrings; only the content vocabulary is restricted.

---

### Clarification 3: Canonicalize the router function name

- **Affects dimension:** `api_surface_similarity_pct` (borderline — currently passing at 88.5%)
- **Spec location:** `specs/tech-spec/api-surface.md`, Router / dispatcher interface
- **Observed divergence:** Coder-1 names the router function `dispatch`; Coders 2 and 3 name it `route`. The spec uses both terms interchangeably in prose.
- **Required clarification:** Add to the router section of `api-surface.md`:

  > The public function in `router.py` that dispatches a `ParsedCommand` to its handler MUST be named `route`. The name `dispatch` is not permitted. Signature: `def route(command: ParsedCommand, config: StorageConfig) -> tuple`.

- **Do not change:** The function's behavior or return type.

---

### Clarification 4: Canonicalize the ID generator wrapper function name

- **Affects dimension:** `api_surface_similarity_pct` (borderline — currently passing at 88.5%)
- **Spec location:** `specs/tech-spec/api-surface.md`, IDGenerator component
- **Observed divergence:** Coder-1 and Coder-3 expose the wrapper as `next_id`; Coder-2 exposes it as `get_next_id`. The spec names the underlying algorithm `generate_next_id` but does not specify the wrapper name.
- **Required clarification:** Add to the IDGenerator section of `api-surface.md`:

  > The thin wrapper function in `id_generator.py` that delegates to `generate_next_id` MUST be named `next_id`. The name `get_next_id` is not permitted. Signature: `def next_id(records: List[ExpenseRecord], last_id: int) -> int`.

- **Do not change:** The delegation logic or the underlying `generate_next_id` function.
