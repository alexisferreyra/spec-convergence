# Convergence Report — Iteration 3
Generated: 2026-03-28T04:35:47Z

## Summary
- Overall convergence: FAIL ❌
- Build/test compliance: 3/3 coders — all pass
- Dimensions failed: loc_divergence_pct, method_count_divergence_pct, ui_text_similarity_pct
- Dimensions passed: class_count_divergence_pct, cyclomatic_complexity_divergence_pct, api_surface_similarity_pct

## Build & Test Results

| Coder | Build | Unit Tests | Smoke Tests |
|-------|-------|------------|-------------|
| coder-1 | ✅ `go build -o build/expense-tracker-bin ./cmd/expense-tracker/` | ✅ (0 tests) | ✅ |
| coder-2 | ✅ `go build -o build/expense-tracker-bin ./cmd/expense-tracker/` | ✅ (0 tests) | ✅ |
| coder-3 | ✅ `go build -o build/expense-tracker-bin ./cmd/expense-tracker/` | ✅ (0 tests) | ✅ |

## UI Text Measurement Method
  - coder-1: sandbox (go, 0 cmd errors)
  - coder-2: sandbox (go, 0 cmd errors)
  - coder-3: sandbox (go, 0 cmd errors)

## Metrics Table

| Dimension | Coder-1 | Coder-2 | Coder-3 | Median | Divergence/Similarity | Threshold | Status |
|-----------|---------|---------|---------|--------|----------------------|-----------|--------|
| LOC | 147650 | 83508 | 74974 | 83508 | 76.8% | 15% | ❌ FAIL |
| Class Count | 17 | 16 | 16 | 16 | 6.2% | 20% | ✅ PASS |
| Method Count | 43 | 35 | 30 | 35 | 22.9% | 20% | ❌ FAIL |
| Mean Cyclomatic Complexity | 4.7 | 3.7 | 4.3 | 4.3 | 14.9% | 20% | ✅ PASS |
| API Surface Similarity % | — | — | — | — | 92.6% | 90% | ✅ PASS |
| UI Text Similarity % | — | — | — | — | 78.5% | 100% | ❌ FAIL |

<!-- Qualitative analysis added by Comparator Agent below this line -->

---

## Structural Analysis

**Class Count (PASS — 6.2% divergence vs 20% threshold)**

All three coders produced 16–17 structs/types, confirming the spec's component decomposition is well-understood. The one-unit difference (coder-1: 17, coder-2: 16, coder-3: 16) is coder-1 exporting `StorageConfig` as a standalone struct with a method, while coders 2 and 3 fold the storage-path resolution into the Storage constructor without a named config type. This is minor and not a functional divergence.

**Method Count (FAIL — 22.9% divergence vs 20% threshold)**

The function counts are: coder-1 = 43, coder-2 = 35, coder-3 = 30 (median 35, max deviation = 22.9% from coder-1). The gap originates from three independent choices by coder-1:

1. **Handler duplication**: coder-1's `handlers.go` contains three private functions (`sortByID`, `computeMonthlySummary`, `parseYearMonth`) that re-implement logic already in the `algorithms` package. The handler was written as self-contained rather than delegating to `algorithms.ComputeMonthlySummary`. Coder-1 explicitly notes this duplication in its IMPLEMENTATION_NOTES. Coders 2 and 3 do not have this duplication.

2. **Algorithms helper decomposition**: coder-1's `algorithms.go` exposes four unexported helper functions (`parseDecimalToCents`, `monthLabel`, `parseInt4`, `parseInt2`, `sortKeys`) compared to one in coder-2 (`toCents`) and zero in coder-3 (which uses inline logic). More fine-grained decomposition, not a spec violation, but contributes +4 to the count.

3. **Parser helper**: coder-1 has a private `formatUnknownCommand` helper and `parsePositiveInt` helper; coder-3 inlines both. Minor stylistic difference.

**LOC (FAIL — 76.8% divergence vs 15% threshold) — MEASUREMENT ARTIFACT**

The reported 76.8% LOC divergence is a measurement artifact. Investigation reveals that coder-1's `build/` directory contains two binary files: `expense-tracker-bin` (the expected artifact) and `expense-tracker` (an extra no-extension binary). The comparator script's binary-file exclusion logic uses file extension detection; extension-less executables are read as text and counted as source lines. The two binaries contribute approximately 146,714 lines to coder-1's LOC count, inflating it from the true 879 to 147,650.

Corrected Go-source-only LOC counts are: coder-1 = 879, coder-2 = 689, coder-3 = 709 (median 709, max deviation = 23.98% from coder-1). Even with this correction, the dimension would fail at 23.98% vs 15% threshold. The residual real divergence is coder-1's ~190 extra lines versus the median, which is consistent with the handler duplication identified in the method count analysis above.

**Root cause summary for structural divergence**: coder-1's handler duplication (private reimplementation of `computeMonthlySummary` and `parseYearMonth` instead of calling `algorithms.ComputeMonthlySummary`) is responsible for both the method count and LOC divergence. The spec does not explicitly prohibit handlers from calling the algorithms package; the component dependency spec only lists direct dependencies without excluding cross-component calls to algorithms.

---

## Behavioral Analysis

**Cyclomatic Complexity (PASS — 14.9% divergence vs 20% threshold)**

Mean complexity scores are: coder-1 = 4.65, coder-2 = 3.69, coder-3 = 4.33 (median 4.33, max deviation = 14.9%). All three coders implement the same algorithmic logic (ALG-001, ALG-002, ALG-003) with comparable branch complexity. The variation reflects implementation style (coder-1's more decomposed helper functions have lower individual complexity, raising the per-function average modestly). No coder exhibits unusually complex functions that would suggest spec misinterpretation.

---

## API Surface Comparison

**API Surface Similarity (PASS — 92.6% vs 90% threshold)**

33 exported identifiers are shared across all three coders. The 4 divergent identifiers are:

| Symbol | Present in | Absent in | Root Cause |
|--------|-----------|-----------|------------|
| `AppError` | coder-1, coder-3 | coder-2 | coder-2 uses `fmt.Errorf` for application-level errors rather than a named error type. The spec (DS-003) defines `AppError` as a struct; coder-2 chose not to export it. |
| `StorageFile` | coder-1 only | coder-2, coder-3 | coder-1 exports `StorageConfig` with a `StorageFile()` method, making the type and method both visible. The spec defines `StorageConfig` as a data structure (DS-004) but does not require its export. |
| `StorageInterface` | coder-2 only | coder-1, coder-3 | coder-2's handlers package exports a `StorageInterface` interface for dependency injection. The spec does not prescribe this interface; coders 1 and 3 pass `*storage.Storage` directly. |
| `NewStorageValidationError` | coder-3 only | coder-1, coder-2 | coder-3 provides a constructor function for `StorageError`. Not prescribed by spec. |

The dominant issues: the spec prescribes `AppError` as a named exported type (DS-003) but does not enforce it strongly enough to prevent coder-2 from omitting it, and `StorageInterface` is an unspecified addition by coder-2. Progress since iteration 2: the previous failures (`GenerateNextID` as id_generator export, `MarshalJSON`/`UnmarshalJSON`, `StorageRecord`, `HelpText`, `CentsToString`, `StringToCents`) are fully resolved.

---

## UI Text Comparison

**UI Text Similarity (FAIL — 78.5% vs 100% threshold)**

The sandbox execution method was used for all three coders (0 command errors each). 23 strings are shared by all three coders (the core functional messages). The 8 divergent strings fall into two root causes:

**Root Cause A — Table separator lines emitted by formatter (coder-2 and coder-3)**

Coders 2 and 3 emit horizontal separator lines as part of their `FormatExpenseList` and `FormatMonthlySummary` table output. Coder-1 emits no separators. The separator character sequences differ between coders 2 and 3 because column widths are dynamic:

- Coder-2: fixed-width ASCII dashes (`------------------`, `-----------------------------------`, `------------------------------------`)
- Coder-3: dash-space pattern matching column header widths (`-- ---------- ----------- ------`, `-- ---------- ------------ ------`, `----- ---- -----`)

These separator rows are output-specific strings not prescribed by the spec. The spec's `FormatExpenseList` and `FormatMonthlySummary` specify the column headers (`ID Date Description Amount`, `Month Year Total`) and data rows but do not specify separator lines or their format. This is unresolved underspecification.

**Root Cause B — Usage hint prefix: bare vs "Error:" prefixed (coder-2 only)**

Coder-2 emits usage hints with an `Error:` prefix:
- `Error: Usage: expense-tracker add <description> <amount>`
- `Error: Usage: expense-tracker remove <id>`

Coders 1 and 3 emit these without the prefix:
- `Usage: expense-tracker add <description> <amount>`
- `Usage: expense-tracker remove <id>`

Coder-3's IMPLEMENTATION_NOTES explicitly distinguishes usage hints (no prefix, printed as-is) from validation errors (prefixed with "Error: "). Coder-2 treats all stderr output as errors. The spec does not explicitly state whether usage hints printed on wrong-argument conditions should carry the "Error: " prefix.

**Pairwise scores**: J(coder-1, coder-2) = 76.7%, J(coder-1, coder-3) = 89.3%, J(coder-2, coder-3) = 69.7%.

---

## Self-Reported Ambiguities Cross-Reference

| Coder | Ambiguity | Convergence Impact |
|-------|-----------|-------------------|
| Coder-1 | `computeMonthlySummary` duplicated in handlers instead of calling algorithms package | Method count divergence (primary cause), LOC divergence (secondary) |
| Coder-1 | Handler I/O: `stdout` + `stderr` as two separate `io.Writer` parameters vs single writer | Handler signature divergence (not measured by current metrics) |
| Coder-2 | Error types: using `fmt.Errorf` for application-level errors instead of `AppError` | API surface: missing `AppError` |
| Coder-2 | `StorageInterface` added for testability via dependency injection | API surface: extra `StorageInterface` |
| Coder-3 | `NewStorageValidationError` constructor exposed | API surface: extra `NewStorageValidationError` |
| All | No separator line specification in formatter output | UI text similarity (primary cause) |
| Coder-2 vs 1,3 | Whether usage hints carry "Error: " prefix | UI text similarity (secondary cause) |

---

## Root Cause Analysis

Three independent failure root causes remain unresolved after three iterations:

**1. Handler-to-Algorithms cross-dependency not specified (method count, LOC)**
The component dependency graph in `components.md` lists handler dependencies (Storage, Formatter) but does not explicitly permit or require handlers to call the Algorithms module. Coder-1 interpreted this as a signal to keep handlers self-contained, duplicating algorithm logic privately. Coders 2 and 3 did not add this duplication. Without an explicit rule, this ambiguity recurs.

**2. Formatter table separator lines not specified (ui_text_similarity — primary)**
The spec defines column headers for list and summary tables but does not specify whether a separator line (a row of dashes or spaces) should appear below the header. Two coders independently chose to include separators; one did not. The separator format further diverges between the two coders who use it.

**3. Usage hint error prefix not specified (ui_text_similarity — secondary)**
The spec defines specific error message strings (validation errors prefixed with "Error: ") but does not address the output format for usage hints printed when arguments are wrong. One coder applies the "Error: " prefix to usage hints; two do not.

The API surface divergence (AppError, StorageInterface, StorageFile, NewStorageValidationError) is close to threshold (92.6% vs 90% minimum) and represents low-risk drift: 3 of 4 divergent symbols are implementation-convenience additions by individual coders rather than misinterpretations of the spec.

---

## Recommended Spec Clarifications

### Clarification 1: Mandate that Summary and List handlers call `algorithms.ComputeMonthlySummary` directly

- Affects dimensions: `method_count_divergence_pct`, `loc_divergence_pct`
- Root cause: handlers package re-implementing algorithm logic instead of delegating
- Required change: Add to `components.md`, Summary Handler section:
  > **Mandatory:** The Summary Handler MUST call `algorithms.ComputeMonthlySummary` directly. It MUST NOT implement its own monthly-summary computation function. The handlers package is explicitly permitted to import the algorithms package.
- Also add to the Algorithms Module section:
  > The algorithms package may be imported by the handlers package. Handlers MUST NOT re-implement algorithm logic that is already defined in the algorithms package.

### Clarification 2: Specify whether formatter table output includes separator lines

- Affects dimension: `ui_text_similarity_pct` (primary cause, ~8-point impact)
- Root cause: no specification of separator row presence/absence in table output
- Required change: Add to `api-surface.md`, DisplayFormatterInterface section, under `FormatExpenseList` and `FormatMonthlySummary`:
  > **Mandatory:** The output MUST NOT contain separator lines (rows of dashes, equal signs, or spaces intended as visual dividers between the header and data rows). The table consists of exactly one header row followed immediately by zero or more data rows. No horizontal rule, underline, or separator of any kind may appear between or around rows.

### Clarification 3: Specify that usage hints are NOT prefixed with "Error:"

- Affects dimension: `ui_text_similarity_pct` (secondary cause, ~5-point impact)
- Root cause: ambiguity about whether `Usage: expense-tracker add <description> <amount>` carries an "Error: " prefix when printed to stderr on wrong-argument errors
- Required change: Add to `cross-cutting.md`, Error Handling section:
  > **Mandatory — Error prefix rule:** The string "Error: " prefix (as produced by `FormatError`) MUST be applied only to validation error messages and not-found errors. Usage hint strings (lines beginning with "Usage: expense-tracker") MUST be printed to stderr without the "Error: " prefix. A wrong-argument condition prints a usage hint directly to stderr, then exits with code 1 — it does not wrap the usage hint in `FormatError`.

### Clarification 4: Prohibit unspecified exported types from storage and handlers packages

- Affects dimension: `api_surface_similarity_pct` (currently passing at 92.6%, but only 2.6 points above threshold)
- Root cause: coder-2 added `StorageInterface`; coder-3 added `NewStorageValidationError`
- Required change: Add to `api-surface.md`, StorageLayerInterface section:
  > **Mandatory — no extra exported types:** The storage package MUST NOT export any type other than `Storage`, `StorageConfig`, `StorageError`. Specifically, no exported interface type (e.g., `StorageInterface`) may be added. If dependency injection is desired for testing, use the concrete `*Storage` type directly or an unexported interface.
- Add to `api-surface.md`, handlers section:
  > The handlers package MUST NOT export additional constructor functions beyond those specified. Specifically, `NewStorageValidationError` and similar named constructors for error types are not permitted in the handlers or storage packages unless explicitly listed above.

### Note on AppError (coder-2 omission)

- `AppError` is defined in DS-003 as a named exported error type. Coder-2 uses `fmt.Errorf` instead, making `AppError` absent from its API surface. The spec already defines this type; what is needed is enforcement language.
- Required change: In `api-surface.md`, add under the Models/Error types section:
  > **Mandatory:** `AppError` MUST be exported from the models package. It MUST be the error type returned when a requested expense ID does not exist (FR-003 not-found case). Using `fmt.Errorf` or any anonymous error in place of `AppError` is not permitted for this case.
