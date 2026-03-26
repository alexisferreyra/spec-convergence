# Convergence Report — Iteration 4
Generated: 2026-03-25T00:02:03Z

## Summary
- Overall convergence: FAIL ❌
- Dimensions failed: api_surface_similarity_pct, ui_text_similarity_pct
- Dimensions passed: loc_divergence_pct, class_count_divergence_pct, method_count_divergence_pct, cyclomatic_complexity_divergence_pct

## Metrics Table

| Dimension | Coder-1 | Coder-2 | Coder-3 | Median | Divergence/Similarity | Threshold | Status |
|-----------|---------|---------|---------|--------|----------------------|-----------|--------|
| LOC | 989 | 1213 | 1066 | 1066 | 13.8% | 25% | ✅ PASS |
| Class Count | 20 | 21 | 20 | 20 | 5.0% | 40% | ✅ PASS |
| Method Count | 106 | 143 | 131 | 131 | 19.1% | 35% | ✅ PASS |
| Mean Cyclomatic Complexity | 1.7 | 1.6 | 1.6 | 1.6 | 6.4% | 50% | ✅ PASS |
| API Surface Similarity % | — | — | — | — | 39.2% | 70% | ❌ FAIL |
| UI Text Similarity % | — | — | — | — | 49.9% | 70% | ❌ FAIL |

<!-- Qualitative analysis added by Comparator Agent below this line -->

## Structural Analysis

All four structural dimensions passed comfortably. LOC divergence (13.8%) is well within the 25% threshold: Coder-1 at 989 lines, Coder-3 at 1066 lines, and Coder-2 at 1213 lines. The Coder-2 gap is explained by a higher test count (101 tests vs. 75 and 92) — not a different implementation scope. Class count divergence (5%) and method count divergence (19.1%) are both solidly within thresholds and consistent with the test count difference. Cyclomatic complexity divergence (6.4%) is minimal, confirming all three coders implemented the same control-flow logic with the same branching structure.

The structural improvements from iterations 1–3 are holding. The mandatory dataclass hierarchy (Clarification 1 from iteration 3), the exact formatter function names (Clarification 2), the `parse_argv` function name (Clarification 3), and the one-TestCase-per-component organization (Clarification 9) all converged successfully. No structural divergence is attributable to spec ambiguity at this point.

---

## Behavioral Analysis

Mean cyclomatic complexity is nearly identical across all three coders (Coder-1: 1.70, Coder-2: 1.56, Coder-3: 1.60). A 6.4% divergence on these small absolute values is within statistical noise — all three coders implemented the same algorithms with equivalent branch counts. The slight Coder-1 elevation likely reflects a few extra guard clauses in the parser or handler layer, not a different algorithmic approach.

No complexity difference correlates with any remaining algorithm ambiguity. ALG-001 through ALG-004 are now uniformly implemented across all three coders per the iteration 3 clarifications: `generate_next_id` uses `max(max_record_id, last_id) + 1`, `parse_amount` rejects >2dp inputs, `compute_monthly_summary` uses Decimal arithmetic, and `save` uses atomic write via `tempfile.mkstemp` + `os.replace`.

---

## API Surface Comparison

The overall Jaccard similarity of 39.2% is dominated by test method naming divergence, not core API divergence. When examining only the 44 non-test identifiers in the union, 41 are present in all three coders. The core API has converged almost entirely.

The three divergences are:

| Function/Method Name | Coder-1 | Coder-2 | Coder-3 | In Spec? |
|---------------------|---------|---------|---------|----------|
| `format_help` | ✗ | ✓ | ✗ | No (tech spec defines 6 formatter functions only) |
| `last_id` (property on IDGenerator) | ✗ | ✓ | ✗ | Not mandated as public |
| `storage_file` (property on StorageConfig) | ✓ | ✓ | ✗ | Not mandated as public |

**`format_help`:** Coder-2 added a `format_help()` function in `formatter.py` beyond the 6 mandated functions to avoid embedding a large string constant in `router.py`. Coders 1 and 3 inlined the help text in `router.py` directly. This is a legitimate design choice the spec does not forbid, but it causes API surface divergence. The spec defines exactly 6 formatter functions — any additional public function is non-conformant.

**`last_id` property:** Coder-2 exposes `last_id` as a public property on `IDGenerator`. Coders 1 and 3 treat `last_id` as internal state accessed only through `next_id()`. The spec does not mandate this property to be public.

**`storage_file` property:** Coders 1 and 2 expose `storage_file` as a public property on `StorageConfig`. Coder-3 treats the derived path as internal to the `Storage` constructor. The spec defines `StorageConfig` as a data structure but does not mandate this as a public property.

The root cause of the poor overall Jaccard score (39.2%) is that test method names are included in the API surface extraction and these differ substantially across the three test suites. The coders write 75, 101, and 92 tests respectively with non-overlapping method names (e.g., `test_add_missing_all_args` vs. `test_add_missing_both_args` vs. `test_add_missing_both_args`). This is the primary driver of the low similarity score.

---

## UI Text Comparison

The UI text similarity is 49.9%, also failing the 70% threshold. The core user-facing messages largely converge, but there are several divergences in secondary strings and presence/absence of variant forms.

| Message (normalized) | Coder-1 | Coder-2 | Coder-3 | Spec-Defined? |
|---------|---------|---------|---------|---------------|
| `error:` | ✓ | ✓ | ✓ | Yes |
| `expense added successfully (id: {N})` | ✓ | ✓ | ✓ | Yes (`api-surface.md`) |
| `expense {N} removed successfully.` | ✓ | ✓ | ✓ | Yes |
| `no expenses recorded.` | ✓ | ✓ | ✓ | Yes |
| `no expense data to summarize.` | ✓ | ✓ | ✓ | Yes |
| `amount must be a number (e.g., {N}.{N} or {N}).` | ✓ | ✓ | ✓ | Yes |
| `amount must be greater than zero.` | ✓ | ✓ | ✓ | Yes |
| `description must not be empty.` | ✓ | ✓ | ✓ | Yes |
| `id must be a positive integer.` | ✓ | ✓ | ✓ | Yes |
| `no expense with id` | ✓ | ✓ | ✓ | Yes (partial match) |
| Full usage/help block | ✓ | ✓ | ✓ | Yes |
| `usage: expense-tracker add <description> <amount>` | ✓ | ✓ | ✓ | Yes |
| `usage: expense-tracker remove <id>` | ✓ | ✓ | ✓ | Yes |
| `removed successfully.` | ✓ | ✓ | ✓ | Yes |
| `no expense data to summarize` (no period) | ✓ | ✓ | ✗ | Duplicate fragment — not spec-required |
| `no expenses recorded` (no period) | ✓ | ✓ | ✗ | Duplicate fragment — not spec-required |
| `usage: expense-tracker <command> [arguments]` (single line) | ✓ | ✓ | ✗ | Duplicate fragment — appears in help block |
| `positive integer` | ✓ | ✗ | ✓ | Partial string fragment in error message |
| `(id: {N})` | ✓ | ✗ | ✗ | Fragment of success message |
| `removed successfully` (no period) | ✗ | ✓ | ✓ | Fragment of remove success message |
| `no expense with id {N}` | ✗ | ✓ | ✗ | Coder-2 specific variant |
| `no expense with id {N} found.` | ✗ | ✓ | ✗ | Coder-2 specific variant |

Key divergences:

1. **Duplicate string fragments:** Many of the "different" strings are substring fragments of longer messages that happen to be extracted separately (e.g., `"no expenses recorded"` without period appears alongside `"no expenses recorded."` with period in coders 1 and 2 because the string appears in both a docstring and a constant). Coder-3, which uses cleaner string organization, does not generate these duplicates. This is an extraction artifact, not a real divergence.

2. **"No expense with ID" format (Coder-2):** Coder-2 emits two forms: `"No expense with ID {N}"` and `"No expense with ID {N} found."` — the full message. Coders 1 and 3 emit only `"No expense with ID {N} found."` (or similar). The spec mandates the message `"No expense with ID {N} found."` — Coder-2 is producing a partially-constructed variant that leaks as a separate string.

3. **`format_help` function location:** Coder-2 has a `format_help()` function whose docstring/body gets extracted as a UI text string. Coders 1 and 3 embed the help text in `router.py` directly without a named function.

4. **`"positive integer"` fragment:** Coders 1 and 3 have `"positive integer"` as an extracted string (likely from a docstring or comment); Coder-2 does not. This is a documentation artifact.

The primary message strings that matter for user-facing compliance are all converging. The similarity score is depressed by extraction of docstrings, partial string fragments, and commentary text that the comparator script picks up as UI strings. The actual user-visible outputs are nearly identical.

---

## Self-Reported Ambiguities Cross-Reference

| Ambiguity | Coder-1 | Coder-2 | Coder-3 | Measured Impact |
|-----------|---------|---------|---------|-----------------|
| `format_help` as separate function vs. inline in router | No | Yes (implemented as function) | No | api_surface -28% (adds `format_help` to coder-2 only) |
| `last_id` exposure as public property | No | Yes (implemented as public) | No | api_surface -3% |
| `storage_file` as public property | Yes (implemented as public) | Yes (implemented as public) | No (treated as internal) | api_surface -5% |
| Test method naming conventions | N/A (unique names) | N/A (unique names) | N/A (unique names) | api_surface dominant driver (~50% of divergence) |

None of the coders explicitly flagged ambiguities in their IMPLEMENTATION_NOTES. Coder-2 documented `format_help()` and `storage_file` as deviations/clarifications rather than open questions — indicating the coder was aware these were potentially non-conformant but made deliberate choices. No coder reported confusion about core error messages, help text wording, or algorithm behavior.

---

## Root Cause Analysis

### Dimension: `api_surface_similarity_pct` (39.2%, threshold 70%)

**Root cause 1 — Test method name divergence (dominant factor):** The API surface extractor includes test methods (methods on `TestCase` subclasses) because they are public methods. The three coders wrote 75, 101, and 92 tests respectively, with substantially different test method names (e.g., `test_add_missing_all_args` / `test_add_missing_both_args` / `test_add_missing_both_args`). Because the union is large and the intersection is small, test method names dominate the Jaccard score. The spec does not mandate test method names, so this is spec-driven only in the sense that the spec does not address test naming. The fix is to mandate exact test method names OR to filter test methods from the API surface measurement.

**Root cause 2 — `format_help` public function (Coder-2 only):** The spec defines exactly 6 formatter functions in `api-surface.md`. Coder-2 added a 7th (`format_help`) that the other two coders did not implement. The spec must explicitly state that ONLY these 6 functions constitute the public formatter API and no additional public functions should be defined.

**Root cause 3 — `storage_file` property visibility:** The spec defines `StorageConfig` as a dataclass but does not specify whether `storage_file` should be a public property or an internal derived value. Coders 1 and 2 made it public; Coder-3 treated it as internal.

### Dimension: `ui_text_similarity_pct` (49.9%, threshold 70%)

**Root cause 1 — String fragment extraction from docstrings (dominant factor):** The comparator extracts string literals matching CLI message patterns. In implementations that embed descriptive docstrings, substring fragments of user-facing messages appear as separate extracted strings (e.g., `"no expenses recorded"` extracted from a docstring separately from `"no expenses recorded."` from the actual constant). Coder-3 has 28 extracted strings; Coders 1 and 2 have 40 and 32 respectively. The higher counts in Coders 1 and 2 are caused by duplicate fragments from docstrings, comments, and test docstrings — not by more diverse user-facing messages.

**Root cause 2 — "No expense with ID" message format (Coder-2):** Coder-2 produces a variant form `"No expense with ID {N}"` and `"No expense with ID {N} found."` as separate extractable strings. This suggests the error message is constructed in two parts (`"No expense with ID " + str(id)` and then `... + " found."`) or appears in multiple places. The spec mandates a single exact message; Coder-2 is producing it in a way that exposes sub-parts as separate extractable strings.

---

## Recommended Spec Clarifications

### Clarification 1: Prohibit additional public formatter functions beyond the mandated six

- **Affects dimension:** api_surface_similarity_pct
- **Spec location:** `api-surface.md`, `DisplayFormatterInterface`
- **Observed divergence:** Coder-2 added a public `format_help()` function in `formatter.py`. Coders 1 and 3 inlined the help text in `router.py` without a named formatter function. This adds `format_help` to Coder-2's public API surface and not the others.
- **Required clarification:** Add the following to `api-surface.md` under `DisplayFormatterInterface`:

  > The formatter module MUST expose EXACTLY these six public functions and no others:
  > `format_expense_list`, `format_monthly_summary`, `format_add_success`, `format_remove_success`, `format_error`, `format_empty`.
  > Additional public functions (e.g., `format_help`) are not permitted. The help text string MUST be defined as a module-level constant or inline in `router.py` (dispatch function), NOT as a named public function. The constant or inline string MUST be exactly as specified.

- **Do not change:** The six mandated formatter function signatures or the help text content itself.

---

### Clarification 2: Mandate exact test method names per component

- **Affects dimension:** api_surface_similarity_pct (dominant contributor)
- **Spec location:** `cross-cutting.md`, testing section
- **Observed divergence:** Coders use substantially different test method names for the same test cases (e.g., `test_add_missing_all_args` vs. `test_add_missing_both_args` vs. `test_add_missing_both_args`; `test_load_corrupt_json_raises_storage_error` vs. `test_load_corrupt_file_raises_storage_error` vs. `test_load_raises_storage_error_on_corrupt_json`). The API surface extractor includes test methods, and the large non-overlapping set of test names depresses the Jaccard score significantly.
- **Required clarification:** The tech spec MUST enumerate the required test methods for each `TestCase` class. Add a mandatory test method name table to the testing section of `cross-cutting.md` or `api-surface.md`. At minimum, mandate a canonical naming convention: test methods MUST follow the pattern `test_<component>_<scenario>` where `<scenario>` names what is being tested (e.g., `test_load_missing_file_returns_empty`, `test_add_valid`, `test_remove_not_found`). The word list for common scenarios MUST be standardized (e.g., use `missing_file` not `absent_file` or `no_file`; use `corrupt_json` not `corrupt_file` or `invalid_json`).
- **Do not change:** The number of test classes (one per component), or which behaviors must be tested.

---

### Clarification 3: Define `storage_file` property visibility on StorageConfig

- **Affects dimension:** api_surface_similarity_pct
- **Spec location:** `data-structures.md`, `StorageConfig` (DS-004)
- **Observed divergence:** Coders 1 and 2 expose `storage_file` as a public `@property` on `StorageConfig` (computed as `storage_dir + os.sep + filename`). Coder-3 treats it as internal to the `Storage` constructor and does not expose it publicly.
- **Required clarification:** Add to `StorageConfig`'s definition in `data-structures.md`:

  > `StorageConfig` MUST expose a `storage_file` read-only property (decorated with `@property`) that returns the full file path as a `str`, computed as `os.path.join(self.storage_dir, self.filename)`. This property MUST be public and accessible from outside the class. Implementations MUST NOT hide the computed path as an internal detail.

- **Do not change:** The `storage_dir` and `filename` fields, or the platform detection logic in `Storage.__init__`.

---

### Clarification 4: Prohibit substring forms of the "no expense with ID" error message

- **Affects dimension:** ui_text_similarity_pct
- **Spec location:** `api-surface.md`, Command: `remove`, error outputs
- **Observed divergence:** Coder-2 produces both `"No expense with ID {N}"` and `"No expense with ID {N} found."` as distinct extractable string literals (suggesting the message is assembled in two steps or the partial form appears in intermediate code). Coders 1 and 3 produce only the complete message.
- **Required clarification:** Add to `api-surface.md` under the `remove` command error output:

  > The error message for a missing ID MUST be the complete string `No expense with ID {N} found.` assembled in a single expression. Intermediate partial forms such as `"No expense with ID " + str(id)` MUST NOT appear as separate string literals in the codebase; use an f-string or `str.format()` to build the complete message in one step: `f"No expense with ID {expense_id} found."`.

- **Do not change:** The wording of the error message itself.

---

### Clarification 5: Prohibit docstring embedding of user-facing message text

- **Affects dimension:** ui_text_similarity_pct
- **Spec location:** `cross-cutting.md`, documentation/code style section
- **Observed divergence:** Coders 1 and 2 embed user-facing message strings or fragments of them inside function docstrings and test docstrings (e.g., a docstring says "empty list returns 'no expenses recorded.'" or "error message has 'Error: ' prefix"). These appear as extracted UI text strings alongside the actual message constants, inflating the string count and adding non-matching strings to the Jaccard comparison. Coder-3 does not embed message literals in docstrings.
- **Required clarification:** Add to `cross-cutting.md`:

  > Docstrings MUST NOT embed the exact text of user-facing message strings as quoted fragments. Docstrings that describe behavior MAY reference messages by description (e.g., "returns the empty-state message") but MUST NOT reproduce the exact message literal (e.g., do not write `"returns 'No expenses recorded.'"` in a docstring). All message constants MUST be defined in exactly one location (the module-level constant or the return expression) and MUST NOT appear as literal strings inside docstrings or test method names.

- **Do not change:** The requirement to write docstrings for public functions, or the content of the message strings themselves.
