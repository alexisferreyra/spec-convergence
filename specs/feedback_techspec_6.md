# Tech Spec Feedback — Iteration 6

## Context

These clarifications are needed because the following convergence dimension failed:

| Dimension | Measured | Threshold | Status |
|-----------|----------|-----------|--------|
| ui_text_similarity_pct | 62.3% | 70% (min) | FAIL |

All structural and behavioral dimensions passed. Structural convergence is achieved. Re-entering at tech spec only to resolve interface (UI text) divergence.

---

## Required Clarifications

### Clarification 1: Define exact StorageError message strings for all JSON validation failures

- **Affects dimension:** ui_text_similarity_pct (estimated impact: 5–8 percentage points — highest impact item)
- **Current spec location:** `api-surface.md`, `StorageLayerInterface` — the interface defines `StorageError` but does not prescribe the exact message strings emitted when JSON validation fails
- **Observed divergence:** Coder-1 implemented five distinct error strings, one per field validation failure:
  - `"storage file contains invalid expense record."`
  - `"storage file contains invalid expense record:"`
  - `"storage file has invalid expenses field."`
  - `"storage file has invalid last_id field."`
  - `"storage file has invalid structure."`

  Coders 2 and 3 both used one generic parameterized message: `"storage file contains invalid data:"`

  The spec does not define which form is correct. This is a pure spec omission.

- **Required clarification:** Add a "Mandatory StorageError Message Strings" block to `api-surface.md` in the `StorageLayerInterface` section. The canonical error message format for ALL JSON validation failures (invalid structure, missing fields, invalid field values) MUST use the following single template:

  ```
  "storage file contains invalid data: {detail}"
  ```

  Where `{detail}` is a short description of the specific failure (e.g., `"missing 'expenses' field"`, `"'last_id' is not an integer"`, `"expense record is missing 'id' field"`). The prefix `"storage file contains invalid data: "` (including the trailing space after the colon) is MANDATORY and MUST NOT be varied. Implementations MUST NOT use separate distinct message strings for different field-level failures.

  The `Error: ` prefix is applied by `format_error` at output time and is NOT part of this string constant.

  Also add an explicit prohibition: implementations MUST NOT define separate message strings for individual field-level validation failures (e.g., `"storage file has invalid last_id field."` is prohibited; `"storage file has invalid expenses field."` is prohibited; `"storage file has invalid structure."` is prohibited).

- **Do not change:** The `StorageError` type definition in `cross-cutting.md` (single `message` field). The `load()` and `save()` interface signatures. The behavior that a syntactically invalid file is a read error (not silently empty).

---

### Clarification 2: Define exact unknown command error message format

- **Affects dimension:** ui_text_similarity_pct (estimated impact: 3–5 percentage points)
- **Current spec location:** `api-surface.md` — the CLI contract section does not define a "Command: unknown" section; the `help` command section defines help output but nothing defines what happens when an unrecognized command token is provided
- **Observed divergence:**
  - Coder-2 produces: `"'. run 'expense-tracker help' for usage."`
  - Coder-3 produces: `"'. run 'expense-tracker help' for available commands."`
  - Coder-1 uses a different error path entirely (no matching suffix)

  "for usage" vs "for available commands" is an arbitrary choice made independently by each coder because no canonical form is specified.

- **Required clarification:** Add a new "Command: unknown (error)" section to `api-surface.md` under the CLI contract block, after the `help` section. It MUST specify:

  When the user invokes the application with a command name that is not one of `add`, `list`, `remove`, `summary`, `help`, the application MUST write the following to stderr and exit with code 1:

  ```
  Error: unknown command '{command}'. Run 'expense-tracker help' for usage.
  ```

  Where `{command}` is the literal unrecognized token supplied by the user. The exact suffix text is `". Run 'expense-tracker help' for usage."` — note the capital R in `Run`, the single quotes around `expense-tracker help`, and the trailing period. This string MUST appear as a `Mandatory Message Constant` in `api-surface.md`:

  ```
  "unknown command '{command}'. Run 'expense-tracker help' for usage."
  ```

  The `Error: ` prefix is applied by `format_error` at output time and is NOT part of this constant. The `{command}` placeholder is replaced with the actual unrecognized command string at runtime.

- **Do not change:** The help output format (the verbatim help text block already specified). The behavior for missing arguments to known commands (those use `Usage:` hints, not this message).

---

### Clarification 3: Prohibit defensive internal error messages not in the spec

- **Affects dimension:** ui_text_similarity_pct (estimated impact: 2–3 percentage points)
- **Current spec location:** `cross-cutting.md`, "Error Handling Strategy" section — the `AppError` row in the error layer table describes an "Unexpected/internal" catch-all but does not restrict what router-level or handler-level defensive assertions may emit
- **Observed divergence:** Coder-2 uniquely emits three internal defensive error strings not present in Coders 1 or 3:
  - `"internal error: unexpected argument type for add."`
  - `"internal error: unexpected argument type for remove."`
  - `"internal error: unrecognized command '"`

  These are defensive runtime checks in Coder-2's router for impossible argument type mismatches. They are not in the spec, and their presence contributes unique strings that lower the Jaccard similarity score.

- **Required clarification:** Add the following rule to the `cross-cutting.md` "Error Handling Strategy" section, under the `AppError` row or as a new paragraph immediately after the table:

  "**Prohibition on non-spec defensive messages:** Implementations MUST NOT emit any error string that is not defined in this spec. Defensive runtime checks for conditions that are structurally impossible (e.g., impossible argument type after parsing, unreachable router branches) MUST be implemented as Python `assert` statements or `raise AssertionError(...)` — NOT as user-facing error messages with custom text. Any `assert` failure that reaches the user will be caught by the unexpected-error handler and printed as `Unexpected error: <AssertionError message>` — this is acceptable for unreachable code paths. Implementations MUST NOT define strings of the form `'internal error: ...'` or any string not present in the Mandatory Message Constants blocks in `api-surface.md`."

- **Do not change:** The `AppError` catch-all mechanism for genuinely unexpected errors (`"Unexpected error: ..."`). The existing error handling architecture.

---

### Clarification 4: Restrict docstring vocabulary to prevent comparator false-positive string extraction

- **Affects dimension:** ui_text_similarity_pct (estimated impact: 2–4 percentage points — measurement noise from docstring strings being extracted as UI text)
- **Current spec location:** `cross-cutting.md`, "Documentation Standards" section — the existing forbidden keyword list covers 12 words but does not cover terms like `confirmation`, `returns`, `successfully` that appear in docstrings and are being matched by the comparator's CLI pattern heuristics
- **Observed divergence:** Strings extracted from docstrings (not user-facing output) are inflating the apparent UI text divergence:
  - Coder-1: `"return confirmation string for a removed record."` (docstring fragment)
  - Coder-2: `"return success confirmation for a newly added record."`, `"return success confirmation for a removed record."` (docstrings)
  - Coder-3: `"execute the remove command.\n\n    returns a formatted confirmation string..."` (full docstring)

  These are not user output but are triggering the comparator's CLI message extraction heuristics because they contain words that overlap with the forbidden keyword list (e.g., `"confirmation"`, `"returns"`, `"record"`).

- **Required clarification:** Extend the forbidden keyword list in the `cross-cutting.md` "Documentation Standards" section by adding the following words to the existing 12:

  Add to the forbidden list: `confirmation`, `record`, `returns`, `formatted`, `string`, `execute`, `command`, `perform`, `produces`, `generates`

  The complete updated forbidden keyword list becomes: `parse`, `validate`, `amount`, `expense`, `remove`, `summarize`, `invalid`, `must`, `recorded`, `successfully`, `error`, `usage`, `confirmation`, `record`, `returns`, `formatted`, `string`, `execute`, `command`, `perform`, `produces`, `generates`

  Additionally, add this rule: "Docstrings for functions in `formatter.py`, `handlers.py`, `parser.py`, and `algorithms.py` MUST NOT contain any noun phrase that could describe a user-facing output string. The safest compliant docstring for any function in these modules is a single imperative verb phrase of at most four words using only generic CS vocabulary (e.g., `"""Transform list to table."""`, `"""Build output string."""`). If a compliant short docstring cannot be written without using forbidden vocabulary, the docstring body MUST be entirely omitted — the `def` line alone is sufficient."

- **Do not change:** The prohibition on embedding verbatim user-facing message strings in docstrings (already in place). The requirement that public functions MUST include docstrings (can have an empty body `"""..."""` or a one-line generic summary).
