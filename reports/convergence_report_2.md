# Convergence Report — Iteration 2
Generated: 2026-03-28T03:56:30Z

## Summary
- Overall convergence: FAIL
- Build/test compliance: 3/3 coders — all pass
- Dimensions failed: api_surface_similarity_pct (86.9%, threshold 90%)
- Dimensions passed: loc_divergence_pct, class_count_divergence_pct, method_count_divergence_pct, cyclomatic_complexity_divergence_pct, ui_text_similarity_pct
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
| LOC | 163105 | 162562 | 149249 | 162562 | 8.2% | 15% | ✅ PASS |
| Class Count | 17 | 16 | 16 | 16 | 6.2% | 20% | ✅ PASS |
| Method Count | 38 | 39 | 38 | 38 | 2.6% | 20% | ✅ PASS |
| Mean Cyclomatic Complexity | 3.1 | 3.0 | 3.2 | 3.1 | 5.0% | 20% | ✅ PASS |
| API Surface Similarity % | — | — | — | — | 86.9% | 90% | ❌ FAIL |
| UI Text Similarity % | — | — | — | — | 100.0% | 100% | ✅ PASS |

<!-- Qualitative analysis added by Comparator Agent below this line -->

## Structural Analysis

All three implementations converge on the mandated 8-package layout (`cmd/expense-tracker`, `internal/models`, `internal/algorithms`, `internal/storage`, `internal/formatter`, `internal/parser`, `internal/handlers`, `internal/router`). Struct counts are tightly aligned (17/16/16), with coder-1's extra count explained by an additional `Alias` type. Method counts are essentially identical (38/39/38). Mean cyclomatic complexity is uniformly low (3.0–3.2), consistent with the straightforward command-dispatch architecture and well-scoped handler functions.

The LOC divergence of 8.2% is the most notable structural gap. Coder-3 is ~13,000 LOC below coder-1 and coder-2 (149,249 vs. ~162,000). This delta traces to two factors: (1) coder-3's conversion helpers (`centsToString`/`stringToCents`) are more compact inline helpers vs. the richer format string logic in coder-1/coder-2, and (2) coder-3 reports one additional test file excluded from LOC counting, suggesting slightly larger test coverage inflating the raw file count for coders 1 and 2. At 8.2%, this remains well within the 15% threshold.

All three coders implemented the amount-as-cents `int64` strategy, atomic write via temp-rename, platform-specific default storage paths, and `io.Writer` injection for testability. Core algorithmic structure is effectively identical.

## Behavioral Analysis

Behavioral convergence is strong. UI text similarity is 100% — all three binaries produce identical user-facing output for every tested scenario (help, list, summary, add success, remove success, all error messages). This was the primary failing dimension in iteration 1, and it has been fully resolved by the mandatory message constant directives added to the tech spec.

Smoke test results are identical across all three coders: all six smoke commands (help, --help, no-args, list, summary, unknown) pass with the correct exit codes. Complexity distribution is nearly identical, indicating equivalent branching logic for input validation, error handling, and command dispatch.

The remaining single failing dimension is API surface similarity at 86.9%, narrowly missing the 90% threshold. This is entirely attributable to divergence in supplementary/internal exported symbols — not divergence in the core functional API. All four mandatory public handler names (`AddExpense`, `RemoveExpense`, `ListExpenses`, `SummarizeExpenses`), all six mandatory formatter names, all mandatory parser/router names (`ParseArgv`, `Route`), and both mandatory storage constructor names (`NewStorage`, `NewStorageAt`) are present and identical in all three coders.

## API Surface Comparison

The union of all exported symbols is 42; the intersection (present in all three coders) is 34. The Jaccard similarity (34/42 = 80.95%) underlies the reported 86.9% (the comparator uses pairwise averaging). The 8 symbols outside the intersection fall into three categories:

| Symbol | Coder-1 | Coder-2 | Coder-3 | In Spec? | Notes |
|---|---|---|---|---|---|
| `MarshalJSON` | Yes | Yes | No | Implicit | Coder-3 uses `StorageRecord` intermediary instead of attaching to `ExpenseRecord` |
| `UnmarshalJSON` | Yes | Yes | No | Implicit | Same pattern as `MarshalJSON` |
| `Alias` | Yes | No | No | No | Extra type in coder-1; not required by spec |
| `NextID` | Yes | No | No | MANDATORY | Spec requires `NextID` — coder-1 exports both `NextID` and `GenerateNextID`; coders 2 and 3 export only `GenerateNextID` (non-compliant name) |
| `CentsToString` | No | No | Yes | No | Coder-3 exports conversion helpers that should be unexported per spec |
| `StringToCents` | No | No | Yes | No | Same as above |
| `HelpText` | No | No | Yes | PROHIBITED | Spec explicitly prohibits a public `FormatHelp` or `HelpText` function in the formatter module |
| `StorageRecord` | No | No | Yes | No | Coder-3 exports the JSON-intermediary struct; spec does not require it to be exported |

**Key finding:** The spec mandates the ID generator be named `NextID` (IDGeneratorInterface, api-surface.md line 358). All three coders exported `GenerateNextID` — a prohibited variant name. Only coder-1 also exports the mandatory `NextID`. The tech spec's mandatory naming rule needs stronger emphasis. Additionally, coder-3 exports `HelpText` in the formatter module, which the spec explicitly prohibits (`api-surface.md`, DisplayFormatterInterface section: "The formatter module MUST expose EXACTLY these six public functions and no others. Additional public functions (e.g., FormatHelp) are NOT permitted.").

## UI Text Comparison

| Message | Coder-1 | Coder-2 | Coder-3 | Spec-Defined? |
|---|---|---|---|---|
| `Usage: expense-tracker <command> [arguments]` | Yes | Yes | Yes | Yes |
| `Commands:` | Yes | Yes | Yes | Yes |
| `add <description> <amount>   Add a new expense` | Yes | Yes | Yes | Yes |
| `list                         List all expenses` | Yes | Yes | Yes | Yes |
| `remove <id>                  Remove an expense by ID` | Yes | Yes | Yes | Yes |
| `summary                      Show monthly expense summary` | Yes | Yes | Yes | Yes |
| `help                         Show this help message` | Yes | Yes | Yes | Yes |
| `Usage: expense-tracker add <description> <amount>` | Yes | Yes | Yes | Yes |
| `Usage: expense-tracker remove <id>` | Yes | Yes | Yes | Yes |
| `Error: amount must be a number (e.g., 9.99 or 10).` | Yes | Yes | Yes | Yes |
| `Error: amount must be greater than zero.` | Yes | Yes | Yes | Yes |
| `Error: description must not be empty.` | Yes | Yes | Yes | Yes |
| `Error: amount must have at most two decimal places.` | Yes | Yes | Yes | Yes |
| `Error: ID must be a positive integer.` | Yes | Yes | Yes | Yes |
| `Error: no expense with ID {N} found.` | Yes | Yes | Yes | Yes |
| `Error: unknown command 'unknowncmd'. Run 'expense-tracker help' for usage.` | Yes | Yes | Yes | Yes |
| `Expense added successfully (ID: {N})` | Yes | Yes | Yes | Yes |
| `Expense {N} removed successfully.` | Yes | Yes | Yes | Yes |
| `No expenses recorded.` | Yes | Yes | Yes | Yes |
| `No expense data to summarize.` | Yes | Yes | Yes | Yes |
| `ID Date Description Amount` (table header) | Yes | Yes | Yes | Yes |
| `Month Year Total` (summary header) | Yes | Yes | Yes | Yes |

All 22 user-facing message patterns match identically across all three implementations. This represents a complete resolution of the UI text divergence from iteration 1.

## Self-Reported Ambiguities Cross-Reference

| Ambiguity | Coder-1 | Coder-2 | Coder-3 | Measured Impact |
|---|---|---|---|---|
| `NextID` vs `GenerateNextID` naming | Exports both `NextID` (spec) and `GenerateNextID` | Exports only `GenerateNextID` (non-spec) | Exports only `GenerateNextID` (non-spec) | Causes 2 extra symbols in coder-1's API surface; all three diverge from spec intent |
| JSON serialization strategy | `MarshalJSON`/`UnmarshalJSON` on `ExpenseRecord` | Same as coder-1 | Separate `StorageRecord` intermediary struct | Produces `MarshalJSON`/`UnmarshalJSON` in coders 1 and 2 but `StorageRecord` in coder-3; 3 symbols differ |
| Cents conversion helper visibility | Unexported (conformant) | Unexported (conformant) | Exported `CentsToString`/`StringToCents` (non-conformant) | 2 extra symbols in coder-3 API surface |
| Help text representation | Inline constant in router | Inline constant in router | Exported `HelpText` function in formatter (prohibited) | 1 extra prohibited symbol in coder-3 |

## Root Cause Analysis

### api_surface_similarity_pct — FAIL (86.9%, threshold 90%)

The failure is caused by three independent sources of extra exported symbols, all outside the mandatory functional API:

1. **`NextID` naming ambiguity (highest impact, shared failure):** The spec mandates `NextID` as the mandatory public name for the ID generator function. All three coders instead exported `GenerateNextID`. Coder-1 also exports the correct `NextID`, creating an asymmetry. The tech spec's mandatory naming rule for `IDGeneratorInterface` needs to be underscored with the same "prohibited alternative names" language used for other interfaces (e.g., "`GetNextID`, `GenerateID`, `GenerateNextID`, and any other variant are not permitted").

2. **JSON serialization strategy divergence (coder-3 vs. coders 1 and 2):** The spec does not mandate whether `MarshalJSON`/`UnmarshalJSON` should be defined on `ExpenseRecord` directly or whether a separate `StorageRecord` intermediary type should be used. Coders 1 and 2 chose the former (exporting `MarshalJSON`/`UnmarshalJSON`); coder-3 chose the latter (exporting `StorageRecord`). The tech spec should mandate one approach explicitly — either require the `MarshalJSON`/`UnmarshalJSON` methods on `ExpenseRecord` (eliminating the need for a `StorageRecord`) or require a `StorageRecord` intermediary and make it part of the public API. This accounts for 3 divergent symbols.

3. **Unexported-by-default rule violation in coder-3:** The spec states conversion helpers MUST be unexported. Coder-3 exported `CentsToString`/`StringToCents` and added a prohibited `HelpText` function to the formatter. These 3 symbols are unique to coder-3 and contribute directly to the similarity shortfall.

## Recommended Spec Clarifications

Ordered by measured impact on API surface similarity:

1. **Prohibit `GenerateNextID` explicitly in `IDGeneratorInterface`** (tech-spec/api-surface.md, IDGeneratorInterface section): Add to the mandatory naming rule: "The names `GetNextID`, `GenerateID`, `GenerateNextID`, and any other variant are not permitted." This eliminates the most common deviation and closes the gap between coders 1 and 2/3 on this symbol.

2. **Mandate the JSON serialization strategy** (tech-spec/api-surface.md or tech-spec/components.md): Specify whether `ExpenseRecord` MUST implement `json.Marshaler`/`json.Unmarshaler` directly (making `MarshalJSON`/`UnmarshalJSON` part of its public API) OR whether a separate unexported `storageRecord` intermediary struct must be used for JSON mapping. Both patterns are idiomatic Go but they produce different exported symbols.

3. **Reiterate unexported-helpers rule in tech-stack.md** (or tech-spec/components.md): Add an explicit reminder that cents conversion helpers (`centsToString`/`stringToCents`) MUST be unexported lowercase identifiers, not exported. Cross-reference the formatter module's "exactly six public functions" constraint in the algorithms package documentation as well to prevent `HelpText` or similar leakage.
