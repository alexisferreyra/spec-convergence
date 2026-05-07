# Convergence Report — Iteration 1
Generated: 2026-03-27T16:09:43Z

## Summary
- Overall convergence: FAIL ❌
- Build/test compliance: 3/3 coders — all pass
- Dimensions failed: api_surface_similarity_pct, ui_text_similarity_pct
- Dimensions passed: loc_divergence_pct, class_count_divergence_pct, method_count_divergence_pct, cyclomatic_complexity_divergence_pct
- Recommendation: RE-ENTER: tech_spec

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
| LOC | 151490 | 150372 | 150491 | 150491 | 0.7% | 15% | ✅ PASS |
| Class Count | 17 | 19 | 20 | 19 | 10.5% | 20% | ✅ PASS |
| Method Count | 40 | 42 | 46 | 42 | 9.5% | 20% | ✅ PASS |
| Mean Cyclomatic Complexity | 3.7 | 3.0 | 3.5 | 3.5 | 14.1% | 20% | ✅ PASS |
| API Surface Similarity % | — | — | — | — | 69.7% | 90% | ❌ FAIL |
| UI Text Similarity % | — | — | — | — | 97.3% | 100% | ❌ FAIL |

<!-- Qualitative analysis added by Comparator Agent below this line -->

## Structural Analysis

All three structural dimensions passed comfortably. LOC divergence is just 0.7% (threshold 15%), indicating all three coders produced nearly identical amounts of non-trivial code. This is consistent with a well-constrained spec: all three chose the same module layout (cmd + internal/{models,algorithms,storage,formatter,parser,handlers,router}), and the standard-library-only constraint eliminated external scaffolding differences.

Class count divergence (10.5%, threshold 20%) and method count divergence (9.5%, threshold 20%) reflect minor structural choices: Coder-3 defined interface types (`ArgumentParser`, `CommandRouter`, `FileStorage`, `IDGenerator`) in addition to the concrete structs, adding 3 extra exported types. Coder-2 extracted an `idgen` package with a thin `NextID` wrapper type. These are stylistic decisions not driven by spec ambiguity — the spec did not prescribe whether to expose interface types or use concrete types only.

Cyclomatic complexity divergence (14.1%, threshold 20%) is within bounds but worth noting. Coder-1 has the highest mean complexity (3.7) while Coder-2 has the lowest (3.0). This reflects Coder-2's choice to decompose handlers into smaller helper functions (observed by its higher test file count of 8 vs 5 and 6 for the others). The spec does not mandate a specific decomposition depth, so this is acceptable variation.

## Behavioral Analysis

API surface similarity (69.7%, threshold 90%) is the primary failure. The Jaccard similarity across the union of all exported identifiers is substantially below threshold. The main drivers are:

1. **Unique exports in Coder-3:** Coder-3 added interface types (`ArgumentParser`, `CommandRouter`, `FileStorage`, `IDGenerator`) and their constructors (`NewArgumentParser`, `NewCommandRouter`, `NewFileStorage`, `NewFileStorageAt`, `NewIDGenerator`) that neither Coder-1 nor Coder-2 defined. These 9 extra identifiers inflate the union without contributing to intersection.

2. **Constructor naming divergence:** The spec defines a `Storage` component but does not prescribe whether to export a `New()`, `NewStorage()`, `NewWithPath()`, or `NewFileStorage()` / `NewFileStorageAt()` constructor. Each coder chose differently: Coder-1 uses `New` + `NewWithPath`, Coder-2 uses `NewStorage` + `NewStorageConfig`, Coder-3 uses `NewFileStorage` + `NewFileStorageAt`.

3. **Amount conversion helper naming:** Coder-1 exports `CentsToString`, Coder-2 exports both `CentsToDecimalString` and `DecimalStringToCents`, Coder-3 exports neither (the conversion logic is inline). The spec describes this function in ALG-002 but does not mandate whether it is exported or what it is named.

4. **Storage schema type naming:** Coder-1 and Coder-3 export `StorageFile`; Coder-2 exports `StorageFileSchema`. Neither name is mandated by the spec.

5. **ID generator interface:** Coder-2 and Coder-3 both export a `NextID` function/method on their idgen types, but Coder-1 does not have a `NextID` export (its ID generation is direct function call to `GenerateNextID`).

UI text similarity (97.3%, threshold 100%) failed on a single missing message. Coder-3's binary does not emit "Error: amount must have at most two decimal places." in its smoke test output. Coders 1 and 2 both produce this message. The spec defines this error in api-surface.md under add command error outputs, but the exact condition and trigger point (parser vs handler) was treated as ambiguous by Coder-3 (see their Ambiguity 2). Coder-3 may handle the decimal-places check but not surface it in the tested smoke commands, or may have omitted it under the assumption that the parser handles it before the handler.

## API Surface Comparison

| Function/Method Name | Coder-1 | Coder-2 | Coder-3 | In Spec? |
|---------------------|---------|---------|---------|----------|
| AddArguments | ✅ | ✅ | ✅ | ✅ (DS-002) |
| AddExpense | ✅ | ✅ | ✅ | ✅ (Add Handler) |
| AppError | ✅ | ✅ | ✅ | ✅ (Error Types) |
| CommandArguments | ✅ | ✅ | ✅ | ✅ (DS-002) |
| ComputeMonthlySummary | ✅ | ✅ | ✅ | ✅ (ALG-003) |
| Error | ✅ | ✅ | ✅ | ✅ (Error interface) |
| ExpenseRecord | ✅ | ✅ | ✅ | ✅ (DS-001) |
| FormatAddSuccess | ✅ | ✅ | ✅ | ✅ (Formatter) |
| FormatEmpty | ✅ | ✅ | ✅ | ✅ (Formatter) |
| FormatError | ✅ | ✅ | ✅ | ✅ (Formatter) |
| FormatExpenseList | ✅ | ✅ | ✅ | ✅ (Formatter) |
| FormatMonthlySummary | ✅ | ✅ | ✅ | ✅ (Formatter) |
| FormatRemoveSuccess | ✅ | ✅ | ✅ | ✅ (Formatter) |
| GenerateNextID | ✅ | ✅ | ✅ | ✅ (ALG-001) |
| HelpArguments | ✅ | ✅ | ✅ | ✅ (DS-002) |
| ListArguments | ✅ | ✅ | ✅ | ✅ (DS-002) |
| ListExpenses | ✅ | ✅ | ✅ | ✅ (List Handler) |
| Load | ✅ | ✅ | ✅ | ✅ (Storage Layer) |
| MonthlySummaryRecord | ✅ | ✅ | ✅ | ✅ (DS-003) |
| ParseAmount | ✅ | ✅ | ✅ | ✅ (ALG-002) |
| ParseArgv | ✅ | ✅ | ✅ | ✅ (Argument Parser) |
| ParseError | ✅ | ✅ | ✅ | ✅ (Error Types) |
| ParsedCommand | ✅ | ✅ | ✅ | ✅ (DS-002) |
| RemoveArguments | ✅ | ✅ | ✅ | ✅ (DS-002) |
| RemoveExpense | ✅ | ✅ | ✅ | ✅ (Remove Handler) |
| Route | ✅ | ✅ | ✅ | ✅ (Command Router) |
| Save | ✅ | ✅ | ✅ | ✅ (Storage Layer) |
| Storage | ✅ | ✅ | ❌ | ✅ (Storage — concrete type) |
| StorageConfig | ✅ | ✅ | ✅ | ✅ (DS-004) |
| StorageError | ✅ | ✅ | ✅ | ✅ (Error Types) |
| SummarizeExpenses | ✅ | ✅ | ✅ | ✅ (Summary Handler) |
| SummaryArguments | ✅ | ✅ | ✅ | ✅ (DS-002) |
| CentsToString | ✅ | ❌ | ❌ | Advisory (ALG-002 helper) |
| CentsToDecimalString | ❌ | ✅ | ❌ | Advisory (ALG-002 helper) |
| DecimalStringToCents | ❌ | ✅ | ❌ | Advisory (ALG-002 helper) |
| New | ✅ | ❌ | ❌ | Not named in spec |
| NewWithPath | ✅ | ❌ | ❌ | Not named in spec |
| NewStorage | ❌ | ✅ | ❌ | Not named in spec |
| NewStorageConfig | ❌ | ✅ | ❌ | Not named in spec |
| NextID | ❌ | ✅ | ✅ | Not named in spec |
| StorageFile | ✅ | ❌ | ✅ | Not named in spec (DS-005 internal) |
| StorageFileSchema | ❌ | ✅ | ❌ | Not named in spec (DS-005 internal) |
| RouteResult | ✅ | ❌ | ❌ | Not named in spec |
| ArgumentParser | ❌ | ❌ | ✅ | Not named in spec |
| CommandRouter | ❌ | ❌ | ✅ | Not named in spec |
| FileStorage | ❌ | ❌ | ✅ | Not named in spec |
| IDGenerator | ❌ | ❌ | ✅ | Not named in spec |
| NewArgumentParser | ❌ | ❌ | ✅ | Not named in spec |
| NewCommandRouter | ❌ | ❌ | ✅ | Not named in spec |
| NewFileStorage | ❌ | ❌ | ✅ | Not named in spec |
| NewFileStorageAt | ❌ | ❌ | ✅ | Not named in spec |
| NewIDGenerator | ❌ | ❌ | ✅ | Not named in spec |

## UI Text Comparison

| Message | Coder-1 | Coder-2 | Coder-3 | Spec-Defined? |
|---------|---------|---------|---------|---------------|
| `Usage: expense-tracker <command> [arguments]` | ✅ | ✅ | ✅ | ✅ |
| `Usage: expense-tracker add <description> <amount>` | ✅ | ✅ | ✅ | ✅ |
| `Usage: expense-tracker remove <id>` | ✅ | ✅ | ✅ | ✅ |
| `Commands:` | ✅ | ✅ | ✅ | ✅ |
| `add <description> <amount> Add a new expense` | ✅ | ✅ | ✅ | ✅ |
| `remove <id> Remove an expense by ID` | ✅ | ✅ | ✅ | ✅ |
| `list List all expenses` | ✅ | ✅ | ✅ | ✅ |
| `summary Show monthly expense summary` | ✅ | ✅ | ✅ | ✅ |
| `help Show this help message` | ✅ | ✅ | ✅ | ✅ |
| `No expenses recorded.` | ✅ | ✅ | ✅ | ✅ |
| `No expense data to summarize.` | ✅ | ✅ | ✅ | ✅ |
| `ID Date Description Amount` (list header) | ✅ | ✅ | ✅ | ✅ |
| `Month Year Total` (summary header) | ✅ | ✅ | ✅ | ✅ |
| `Expense added successfully (ID: {N})` | ✅ | ✅ | ✅ | ✅ |
| `Expense {N} removed successfully.` | ✅ | ✅ | ✅ | ✅ |
| `Error: description must not be empty.` | ✅ | ✅ | ✅ | ✅ |
| `Error: amount must be a number (e.g., {N} or {N}).` | ✅ | ✅ | ✅ | ✅ |
| `Error: amount must be greater than zero.` | ✅ | ✅ | ✅ | ✅ |
| `Error: amount must have at most two decimal places.` | ✅ | ✅ | ❌ | ✅ |
| `Error: ID must be a positive integer.` | ✅ | ✅ | ✅ | ✅ |
| `Error: no expense with ID {N} found.` | ✅ | ✅ | ✅ | ✅ |
| `Error: unknown command 'unknowncmd'. Run 'expense-tracker help' for usage.` | ✅ | ✅ | ✅ | ✅ |
| `{N} {DATE} Coffee {N}` (list data row) | ✅ | ✅ | ✅ | ✅ |
| `{N} {DATE} Office lunch {N}` (list data row) | ✅ | ✅ | ✅ | ✅ |
| `March {N} {N}` (summary data row) | ✅ | ✅ | ✅ | ✅ |

**Missing from Coder-3:** `"Error: amount must have at most two decimal places."` — this message is required by api-surface.md as the mandatory error output when an amount has more than 2 decimal places (e.g., `add Coffee 1.999`). Coder-3 appears to have omitted this validation path.

## Self-Reported Ambiguities Cross-Reference

| Ambiguity | Coder-1 | Coder-2 | Coder-3 | Measured Impact |
|-----------|---------|---------|---------|-----------------|
| Empty description: parser vs handler validation | Yes — resolved by delegating to handler | No — not noted | Yes — noted double-validation; parser handles trimming | Low; all three produce the correct error message |
| Trailing newline on output | No | Yes — fmt.Fprintln adds one | Yes — formatter trims, then Fprintln adds one | None; behavior converges |
| Error prefix "Usage:" vs "Error:" for parse errors | Yes — inspects output string | No | No | Low; smoke tests pass for all three |
| Negative amount sign in ParseAmount | Yes — noted sign propagation to cents | No | No | None; all three reject negative amounts correctly |
| ID column alignment / dynamic widths | No | Yes — dynamic column widths | No | None; measured at output similarity level |
| StorageError message prefix for operational errors | No | Yes — uses required prefix for all | No | None; threshold not measured |
| Constructor / constructor naming for Storage | Implicit — chose `New`/`NewWithPath` | Implicit — chose `NewStorage`/`NewStorageConfig` | Implicit — chose `NewFileStorage`/`NewFileStorageAt` | **High** — drives API surface divergence |
| Interface types vs concrete types | No | Partial — added `idgen` package | Yes — added 4 interface types + constructors | **High** — drives API surface divergence |
| Amount two-decimal-places validation | No | No | Yes (Ambiguity 1) — treated as same error as absent amount | **High** — drives UI text divergence (missing message in Coder-3) |

## Root Cause Analysis

### Failed Dimension 1: API Surface Similarity (69.7% vs 90% threshold)

**Root cause: The tech spec does not prescribe exported constructor names, helper function names, storage schema type names, or whether to expose interface types.**

The spec names the six formatter functions precisely (FormatAddSuccess, FormatRemoveSuccess, FormatExpenseList, FormatMonthlySummary, FormatError, FormatEmpty), the four handler functions (AddExpense, RemoveExpense, ListExpenses, SummarizeExpenses), and the three algorithm functions (GenerateNextID, ParseAmount, ComputeMonthlySummary). These 13 identifiers appear in all three coders' API surfaces.

However, the spec does not name:
- Storage constructors: Each coder invented a different constructor name (New, NewWithPath, NewStorage, NewStorageConfig, NewFileStorage, NewFileStorageAt).
- The internal storage schema struct: Coder-1 calls it `StorageFile`, Coder-2 calls it `StorageFileSchema`, and Coder-3 calls it `StorageFile` but with different content.
- Whether helper conversion functions are exported: The ALG-002 pseudocode describes a `CentsToString` / `CentsToDecimalString` conversion but does not mandate it be exported.
- Whether a `RouteResult` type or similar wrapper is exposed (only Coder-1).
- Whether interface types are defined alongside concrete types (Coder-3 added 4 interface types not mentioned in the spec).

This is a **spec-level omission**: the tech spec defines component boundaries and responsibilities but does not prescribe the complete Go exported symbol set. Coders made independent decisions filling those gaps.

### Failed Dimension 2: UI Text Similarity (97.3% vs 100% threshold)

**Root cause: The spec does not explicitly state that decimal-place validation is a separate code path from numeric validation.**

Coder-3 noted in Ambiguity 1 that "both produce the same message" and appears to have treated decimal-places validation as covered by the numeric validation path, omitting the distinct error message `"Error: amount must have at most two decimal places."` The spec's api-surface.md lists it as a separate error output, but the triggering condition and its distinctness from the `"must be a number"` check was not made explicit enough for Coder-3 to implement it as a separate path.

## Recommended Spec Clarifications

### Clarification 1: Prescribe mandatory exported symbol names for constructor functions and storage schema type
- Affects dimension: api_surface_similarity_pct
- Spec location: `specs/tech-spec/api-surface.md`, `specs/tech-spec/components.md`
- Observed divergence: Three different constructor names for Storage (New/NewWithPath vs NewStorage/NewStorageConfig vs NewFileStorage/NewFileStorageAt); two different names for the storage schema struct (StorageFile vs StorageFileSchema).
- Required clarification: Add a section in api-surface.md that explicitly names: (1) the exported constructor for the default storage path (`NewStorage() Storage`), (2) the exported constructor for a custom path (`NewStorageAt(path string) Storage`), (3) the exported name for the on-disk JSON schema struct (`StorageFile`). Mark these as mandatory.
- Do not change: The names of the six formatter functions, four handler functions, three algorithm functions, and data structure types — all three coders implemented these correctly.

### Clarification 2: Prohibit exporting interface types not named in the spec
- Affects dimension: api_surface_similarity_pct
- Spec location: `specs/tech-spec/components.md`, `specs/tech-spec/api-surface.md`
- Observed divergence: Coder-3 exported four interface types (ArgumentParser, CommandRouter, FileStorage, IDGenerator) and eight associated constructors that neither Coder-1 nor Coder-2 defined, adding 12 identifiers to the union without contributing to the intersection.
- Required clarification: Add a constraint to components.md stating that Go interface types should only be exported if named in api-surface.md. Concrete struct types are preferred unless the spec explicitly defines an interface. Alternatively, if interface types are desired, name them explicitly in api-surface.md.
- Do not change: The concrete struct types already named in the spec (Storage, StorageConfig, etc.).

### Clarification 3: Prescribe whether helper conversion functions (CentsToString etc.) are exported
- Affects dimension: api_surface_similarity_pct
- Spec location: `specs/tech-spec/algorithms.md` (ALG-002), `specs/tech-spec/api-surface.md`
- Observed divergence: Coder-1 exports `CentsToString`, Coder-2 exports `CentsToDecimalString` and `DecimalStringToCents`, Coder-3 does not export any conversion helper.
- Required clarification: In api-surface.md, either (a) list the exact names of any conversion helper functions that must be exported and their signatures, or (b) state explicitly that conversion helpers are package-internal only and must not be exported. Recommended: declare them internal (unexported), since they are an implementation detail of ALG-002.
- Do not change: ParseAmount remains the only exported entry point for amount parsing.

### Clarification 4: Require a distinct validation path and error message for amounts with more than two decimal places
- Affects dimension: ui_text_similarity_pct
- Spec location: `specs/tech-spec/api-surface.md` (add command error outputs)
- Observed divergence: Coder-3 did not produce `"Error: amount must have at most two decimal places."` Coders 1 and 2 did. The spec lists it as a separate error output but does not make the triggering condition or validation order unambiguous enough.
- Required clarification: In api-surface.md, under the add command error outputs, add explicit pseudocode or prose: "After confirming the amount string is a valid number (not 'Error: amount must be a number'), check that the fractional part has at most 2 digits. If it has more, return `ParseError` with message `'amount must have at most two decimal places.'`. This is a separate check from the numeric-format check and must produce its own distinct error message."
- Do not change: The existing error messages for non-numeric amounts and zero/negative amounts — all three coders produce these correctly.
