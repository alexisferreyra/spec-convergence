# Tech Spec Feedback — Iteration 6

## Context

Three dimensions failed in iteration 6. All failures have a root cause traceable to tech spec under-specification, not scope ambiguity — re-entry is at `tech_spec`, not `high_level_spec`.

| Dimension | Measured | Threshold | Result |
|---|---|---|---|
| loc_divergence_pct | 39.9% | ≤15% | FAIL |
| method_count_divergence_pct | 43.8% | ≤20% | FAIL |
| ui_text_similarity_pct | 94.9% | ≥100% | FAIL |

**Passed:** class_count_divergence_pct (0.0%), cyclomatic_complexity_divergence_pct (4.3%), api_surface_similarity_pct (98.0%).

Root cause summary:
- LOC and method count failures are caused entirely by coder-1 adding private helper functions for numeric parsing in the algorithms package and JSON validation in the storage package. These helpers are not required nor prohibited by the current spec — this clarification makes them explicitly prohibited.
- The UI text failure is a single missing `"Error: "` prefix in coder-3's remove not-found output. The existing spec specifies the full output string but the assembly constraint around `fmt.Sprintf` and `FormatError` was ambiguous enough that coder-3 stored the complete message in `AppError.Message` including the trailing `.` but without the `"Error: "` prefix being applied by `FormatError`.

---

## Required Clarifications

### Clarification 1: Tighten the remove not-found error assembly rule to eliminate "Error: " prefix ambiguity

- Affects dimension: `ui_text_similarity_pct` (94.9%, threshold 100%)
- Current spec location: `specs/tech-spec/api-surface.md` — RemoveExpense handler, Error outputs section; "Assembly constraint for ID-not-found error message" block; "Error message formatting policy" block under the `add` command section
- Observed divergence: Coder-1 and coder-2 emit `"Error: no expense with ID <id> found."` to stderr (correct). Coder-3 emits `"no expense with ID <id> found."` — the `"Error: "` prefix is missing. The existing assembly constraint mandates `fmt.Sprintf("no expense with ID %d found.", id)` for the message content but does not make sufficiently explicit that the full stderr output MUST be `"Error: no expense with ID <id> found."` — i.e., that `FormatError` must be applied before writing.
- Required clarification:
  1. In the Error outputs section for the `remove` command, expand the existing entry for "ID not found" to read:

     > ID not found: `Error: no expense with ID {id} found.`
     > — The `AppError.Message` field MUST be set to `fmt.Sprintf("no expense with ID %d found.", id)` per the assembly constraint below. `FormatError` is then called on that message to produce `"Error: no expense with ID <id> found."`, which is written to stderr. The `"Error: "` prefix MUST NOT be embedded in the `fmt.Sprintf` template string or in `AppError.Message` — it is applied exclusively by `FormatError` at output time.

  2. Add a **Mandatory Message Template** note immediately after the assembly constraint block:

     > **Mandatory — `FormatError` is required for remove not-found output:** The `RemoveExpense` handler MUST pass the `AppError.Message` value through `FormatError` before writing to the `io.Writer`. The string written to the writer MUST be `"Error: no expense with ID <id> found.\n"`. Implementations that write `"no expense with ID <id> found.\n"` (without the `Error: ` prefix) are non-conformant.

- Do not change: The `fmt.Sprintf("no expense with ID %d found.", id)` assembly rule. The prohibition on splitting `"no expense with ID"` as a separate literal. The `FormatError` contract. The existing error message formatting policy block under the `add` command section (it already mandates `Error: ` prefix for all error output — this clarification makes the same requirement explicit for the remove not-found case specifically).

---

### Clarification 2: Explicitly cap private helper functions in the algorithms package

- Affects dimensions: `loc_divergence_pct` (39.9%, threshold 15%), `method_count_divergence_pct` (43.8%, threshold 20%)
- Current spec location: `specs/tech-spec/algorithms.md` — Public Function Signatures section, at the end after the mandatory exhaustive whitelist paragraph
- Observed divergence: Coder-1 defines 6 private helpers in `algorithms.go`: `isDigits`, `parseDigits`, `extractYearMonth`, `parseInt4`, `parseInt2`, `monthNumberToLabel`. Coders-2 and 3 use standard library functions (`strconv.ParseFloat`, `strings.Contains`, etc.) directly and define at most one private helper (`monthNumberToLabel` or equivalent). The extra helpers in coder-1 add ~80 lines and inflate the function count by 5 compared to the other coders.
- Required clarification: In `algorithms.md`, append the following rule immediately after the existing "Mandatory exhaustive whitelist — algorithms package exports" paragraph:

  > **Mandatory — exhaustive list of permitted private (unexported) functions in the `algorithms` package:**
  > The algorithms package MUST contain AT MOST ONE private (unexported) function beyond the three exported ones: a month-number-to-label mapping helper (e.g., `monthLabel(m int) string` or equivalent) used by `ComputeMonthlySummary`. No other private function is permitted.
  >
  > Specifically:
  > - `ParseAmount` MUST be implemented as a single function body using Go standard library functions directly — `strings.TrimSpace`, `strings.Contains`, `strings.Index`, `strconv.ParseFloat` or `strconv.ParseInt`, `strings.Split`. It MUST NOT delegate to private numeric-parsing helpers. The following private function names — and all functional equivalents — are explicitly prohibited: `isDigits`, `parseDigits`, `parseInt4`, `parseInt2`, `extractYearMonth`, `parseYear`, `parseMonth`, `parseTwoDigits`, and any other private function that parses or validates numeric character sequences.
  > - `GenerateNextID` MUST be implemented as a single function body. No private helper is permitted for this function.
  > - `ComputeMonthlySummary` MAY delegate to a single private month-label helper (e.g., `monthLabel(m int) string`). This is the only permitted private function in the package.
  >
  > The total function count of the algorithms package MUST be 3 (exported) + at most 1 (private) = at most 4 functions.

- Do not change: The three exported functions (`GenerateNextID`, `ParseAmount`, `ComputeMonthlySummary`) and their signatures. The pseudocode logic of each algorithm. The behavior of `ParseAmount` (validation order, error messages, fixed-point representation).

---

### Clarification 3: Explicitly cap private helper functions in the storage package

- Affects dimensions: `loc_divergence_pct` (39.9%, threshold 15%), `method_count_divergence_pct` (43.8%, threshold 20%)
- Current spec location: `specs/tech-spec/api-surface.md` — StorageLayerInterface section; `specs/tech-spec/algorithms.md` — ALG-004 atomic write description
- Observed divergence: Coder-1 defines 5 private helpers in `storage.go` beyond the exported ones: `validateStorageFile`, `atomicWrite`, `randomSuffix`, `splitOnDot`, `isDigits`, `stringToInt64`. Coders-2 and 3 define at most 3 private helpers (atomic write machinery and amount conversion). The extra validation helper `validateStorageFile` alone adds ~40 lines.
- Required clarification: In `api-surface.md`, in the StorageLayerInterface section, immediately after the "Mandatory — no extra exported constructor functions in the storage package" rule, add:

  > **Mandatory — exhaustive list of permitted private (unexported) functions in the `storage` package:**
  > The storage package MUST NOT define a `validateStorageFile` function or any equivalent private function that encapsulates JSON structure validation logic. JSON field validation for the `Load()` operation MUST be performed inline in the `Load()` function body — it MUST NOT be extracted into a separate private helper.
  >
  > The permitted private functions in the storage package are:
  > - `defaultStoragePath() string` — resolves the OS-specific default file path
  > - `atomicWrite(targetPath string, data []byte) error` — implements ALG-004
  > - `randomSuffix() string` — generates the random suffix for the temp file name (used by `atomicWrite`)
  > - At most two amount-conversion helpers if needed for JSON round-trip: one function to convert an integer cents value to a decimal string (e.g., `centsToString(cents int64) string`) and one to parse a decimal string to integer cents (e.g., `stringToCents(s string) (int64, error)`)
  >
  > No other private function is permitted in the storage package. In particular, private helpers for character-level parsing (`splitOnDot`, `isDigits`, `stringToInt64`, `parseInt`, or equivalent) are prohibited — use `strconv.ParseInt`, `strconv.ParseFloat`, `strings.Split`, or `strings.Contains` from the standard library directly.

- Do not change: The four exported Storage functions (`NewStorage`, `NewStorageAt`, `Load`, `Save`) and their signatures. The atomic-write ALG-004 behavior. The JSON validation behavior and the mandatory error message template `"storage file contains invalid data: {detail}"`.

---

### Clarification 4: Explicitly prohibit exporting StoragePath() or any additional Storage methods

- Affects dimension: `api_surface_similarity_pct` (currently passing at 98.0% — this clarification prevents regression in iteration 7)
- Current spec location: `specs/tech-spec/api-surface.md` — StorageLayerInterface section, mandatory naming rules for Storage constructors
- Observed divergence: Coder-1 exports `StoragePath() string` on `*Storage`. Coders-2 and 3 do not. This method is not required by any spec section and is not called by any other component.
- Required clarification: In `api-surface.md`, in the StorageLayerInterface section, append the following rule immediately after the mandatory naming rule for Storage constructors:

  > **Mandatory — `*Storage` exports exactly four identifiers.** The `storage` package MUST expose EXACTLY the following four exported identifiers: `NewStorage()`, `NewStorageAt(path string)`, `Load()`, and `Save(records []models.ExpenseRecord, lastID int64) error`. No additional exported method, function, or field may be added to the storage package or to the `*Storage` type. Concretely: `StoragePath() string`, `Path() string`, `FilePath() string`, and any other getter or utility method are explicitly prohibited. If a storage path value is needed for testing, use `NewStorageAt` with a known path — do not expose the path via a public method.

- Do not change: The four existing exported Storage functions and their signatures.
