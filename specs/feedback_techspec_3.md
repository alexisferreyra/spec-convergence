# Tech Spec Feedback — Iteration 3

## Context

These clarifications are needed because the following convergence dimensions failed in iteration 3:

| Dimension | Measured | Threshold | Status |
|-----------|----------|-----------|--------|
| `loc_divergence_pct` | ~24% (corrected; 76.8% includes binary artifact in coder-1's build/) | 15% max | FAIL |
| `method_count_divergence_pct` | 22.9% | 20% max | FAIL |
| `ui_text_similarity_pct` | 78.5% | 100% min | FAIL |

Dimensions that passed and MUST NOT be disturbed: `class_count_divergence_pct` (6.2%), `cyclomatic_complexity_divergence_pct` (14.9%), `api_surface_similarity_pct` (92.6%).

Note on the LOC measurement: the 76.8% divergence figure is a measurement artifact caused by extension-less binary files (`expense-tracker` in addition to `expense-tracker-bin`) in coder-1's `build/` directory being counted as source lines. The real Go-source-only LOC divergence is approximately 24% (coder-1: ~879 lines, median: ~709 lines). The corrected LOC failure still exceeds the 15% threshold. Its root cause is identical to the method count failure: handler duplication of algorithm logic.

---

## Required Clarifications

### Clarification 1: Summary Handler MUST delegate to `algorithms.ComputeMonthlySummary` — no re-implementation permitted

- **Affects dimensions:** `method_count_divergence_pct` (22.9% vs 20% threshold), `loc_divergence_pct` (~24% vs 15% threshold — same root cause)
- **Current spec location:** `components.md`, Component: Summary Handler, "Depends on" line; `algorithms.md`, ALG-003 and Public Function Signatures section
- **Observed divergence:** Coder-1's `handlers.go` contains three private functions (`sortByID`, `computeMonthlySummary`, `parseYearMonth`) that duplicate the logic of `algorithms.ComputeMonthlySummary` rather than calling it. Coder-1 explicitly notes in its IMPLEMENTATION_NOTES that handlers were kept self-contained because the spec did not forbid it. Coders 2 and 3 call `algorithms.ComputeMonthlySummary` directly. The duplication adds approximately 8 extra functions vs the median and approximately 190 extra lines vs the median — the primary driver of both failures.
- **Required clarification:** Add the following mandatory rule to `components.md`, in the **Summary Handler** component section, immediately after the "Invariants" block:

  > **Mandatory delegation rule:** The Summary Handler MUST call `algorithms.ComputeMonthlySummary` directly to compute monthly totals. It MUST NOT define its own monthly-grouping function, month-extraction helper (e.g., `parseYearMonth`), or any private function that duplicates logic already defined in ALG-003. The `handlers` package is explicitly permitted and required to import the `algorithms` package for this purpose. Any private function in the `handlers` package that replicates ALG-003 logic (grouping by year/month, summing totals, building `MonthlySummaryRecord` values) is a spec violation.

  Also add to `algorithms.md`, in the **Public Function Signatures for the Algorithms Module** section, at the end of the `ComputeMonthlySummary` entry:

  > **Mandatory caller:** `SummarizeExpenses` (the Summary Handler's public function) MUST invoke `algorithms.ComputeMonthlySummary` to produce its `[]models.MonthlySummaryRecord` slice. It MUST NOT recompute monthly groupings or totals locally.

- **Do not change:** The ALG-003 pseudocode, the `ComputeMonthlySummary` signature (`func ComputeMonthlySummary(records []models.ExpenseRecord) []models.MonthlySummaryRecord`), the Summary Handler's storage-read responsibility, or any other component's dependency rules.

---

### Clarification 2: Formatter table output MUST NOT include separator lines

- **Affects dimension:** `ui_text_similarity_pct` (78.5% vs 100% threshold — primary cause, responsible for approximately 8 percentage points of the gap)
- **Current spec location:** `api-surface.md`, Interface: DisplayFormatterInterface, `FormatExpenseList` and `FormatMonthlySummary` entries; also the example table output under Command: list and Command: summary
- **Observed divergence:** Coders 2 and 3 each emit a horizontal separator row below the column header. The separator character sequences differ: coder-2 uses fixed-width ASCII dash strings; coder-3 uses a dash-space pattern matching column header widths. Coder-1 emits no separator. The example tables in the spec show no separator line, but the spec did not state this as an explicit prohibition — coders 2 and 3 added separators as a styling choice.
- **Required clarification:** Add the following rule to `api-surface.md`, in the **Interface: DisplayFormatterInterface** section, immediately after the `FormatExpenseList` and `FormatMonthlySummary` pseudocode entries (the rule applies to both):

  > **Mandatory — no separator lines in table output:** The string returned by `FormatExpenseList` and the string returned by `FormatMonthlySummary` MUST consist of exactly one header row followed immediately by zero or more data rows. No separator line, horizontal rule, underline row, or row of dashes, equal signs, spaces, or any other characters serving as a visual divider between the header and data rows (or after the last data row) may appear in the output. The authoritative format is the example table shown in this spec under Command: list and Command: summary: header row, then data rows, nothing else. Any additional row — whether `"------ ---------- -------------------- ------"` or `"-- ---------- ----------- ------"` or any other pattern — is non-conformant.

- **Do not change:** Column header text, column alignment rules, amount formatting to exactly two decimal places, or the empty-state message constants.

---

### Clarification 3: Usage hints MUST NOT carry the `Error:` prefix

- **Affects dimension:** `ui_text_similarity_pct` (78.5% vs 100% threshold — secondary cause, responsible for approximately 5 percentage points of the gap)
- **Current spec location:** `api-surface.md`, Command: add (error outputs), Command: remove (error outputs)
- **Observed divergence:** Coder-2 routes all stderr output through `FormatError`, resulting in:
  - `Error: Usage: expense-tracker add <description> <amount>`
  - `Error: Usage: expense-tracker remove <id>`

  Coders 1 and 3 write these strings directly to stderr without the `Error: ` prefix:
  - `Usage: expense-tracker add <description> <amount>`
  - `Usage: expense-tracker remove <id>`

  The spec specifies `FormatError` for validation and not-found errors but does not explicitly exclude usage hints from it. Coder-2 interpreted this omission as permission to apply `FormatError` uniformly to all stderr writes.
- **Required clarification:** Add the following rule to `api-surface.md`, in the **Command: add** error outputs section, immediately after the "Missing description or amount" usage hint line; and add the identical rule in the **Command: remove** error outputs section immediately after the "Missing ID" usage hint line:

  > **Mandatory — usage hints bypass `FormatError`:** The `Usage:` hint string shown above MUST be written to stderr exactly as shown — it MUST NOT be passed through `FormatError` and MUST NOT be prefixed with `Error: `. A wrong-argument condition writes the usage hint string verbatim to stderr (`fmt.Fprintln(os.Stderr, "Usage: expense-tracker add <description> <amount>")`) and exits with code 1. It does NOT wrap the usage hint in `FormatError`.

  Also add to `cross-cutting.md`, in the Error Handling section:

  > **Mandatory — `Error:` prefix scope:** The `Error: ` prefix (as produced by `FormatError`) applies ONLY to validation error messages (e.g., `"amount must be greater than zero."`), not-found errors (e.g., `"no expense with ID %d found."`), storage errors, and unknown-command errors. It MUST NOT be prepended to usage hint strings. Usage hints (lines beginning with `Usage: expense-tracker`) are written to stderr as-is, without any prefix modification. `FormatError` MUST NOT be called with a usage hint string as its argument.

- **Do not change:** The `FormatError` function signature, the mandatory message constants for validation and not-found errors, the exit code behavior (1 on wrong arguments), or the capitalization rule for `Usage:`.

---

### Clarification 4 (Preventive): Reinforce `AppError` export requirement and prohibit exported interface types from storage package

- **Affects dimension:** `api_surface_similarity_pct` (currently passing at 92.6% vs 90% minimum — only 2.6 points above threshold; this clarification prevents regression in iteration 4)
- **Current spec location:** `api-surface.md`, Interface: StorageLayerInterface section; `components.md`, Implementation Layout section
- **Observed divergence:** Coder-2 omits `AppError` (using `fmt.Errorf` for application-level errors instead of the `AppError` struct from DS-003) and adds an exported `StorageInterface` Go interface type not prescribed by the spec. Coder-3 adds `NewStorageValidationError`, an unexported constructor for `StorageError`. The `components.md` Implementation Layout already contains a "no unspecified exported interface types" rule; this clarification makes it explicit for the storage package.
- **Required clarification:** Add to `api-surface.md`, at the top of the **Interface: StorageLayerInterface** section, before the pseudocode:

  > **Mandatory — no exported Go interface type in the storage package:** The storage package MUST NOT declare any exported Go `interface` type. No type named `StorageInterface`, `Storer`, `Repository`, or any other interface type with an uppercase first letter may be added to the storage package. The storage package exports exactly these concrete types: `Storage` (struct) and `StorageError` (struct). If tests require dependency injection, use `*storage.Storage` directly — do not introduce an interface abstraction.

  Add to `api-surface.md`, at the end of the **Interface: StorageLayerInterface** section, after the existing prohibition on constructor names:

  > **Mandatory — no extra exported constructor functions in the storage package:** The storage package MUST NOT export any function whose name begins with `New` other than `NewStorage()` and `NewStorageAt(path string)`. Concretely: `NewStorageValidationError`, `NewStorageError`, `NewStorageConfig`, and any other `New*` function are prohibited.

  Add to `api-surface.md`, in the **Interface: DisplayFormatterInterface** section (or a dedicated Models/Error Types section if present):

  > **Mandatory — `AppError` must be exported from the models package:** `AppError` (DS-003) MUST be declared as an exported struct in the models package. It MUST be the concrete error type returned when a requested expense ID does not exist (FR-003 not-found case). Using `fmt.Errorf`, `errors.New`, or any anonymous error value in place of a typed `AppError` for the not-found case is not permitted. Handler functions that handle the not-found condition MUST return a value of type `models.AppError` (or `*models.AppError`), not an untyped `error`.

- **Do not change:** The `NewStorage()` and `NewStorageAt(path string)` constructor naming rules, the `storageFile` unexported struct naming rule, the `StorageError` message template, or any other aspect of the storage interface.
