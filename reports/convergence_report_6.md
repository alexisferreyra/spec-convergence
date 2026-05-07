# Convergence Report — Iteration 6
Generated: 2026-05-03T03:40:26Z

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
| LOC | 862 | 610 | 616 | 616 | 39.9% | 15% | ❌ FAIL |
| Class Count | 15 | 15 | 15 | 15 | 0.0% | 20% | ✅ PASS |
| Method Count | 46 | 29 | 32 | 32 | 43.8% | 20% | ❌ FAIL |
| Mean Cyclomatic Complexity | 4.0 | 3.8 | 3.9 | 3.9 | 4.3% | 20% | ✅ PASS |
| API Surface Similarity % | — | — | — | — | 98.0% | 90% | ✅ PASS |
| UI Text Similarity % | — | — | — | — | 94.9% | 100% | ❌ FAIL |

<!-- Qualitative analysis added by Comparator Agent below this line -->

## Structural Analysis

LOC divergence remains the most persistent structural failure in iteration 6. Coder-1 produces 862 non-blank, non-comment lines of code — 41% more than coder-2 (610) and coder-3 (616), which are closely aligned with each other. The excess in coder-1 is concentrated in two modules: `storage/storage.go` (299 lines vs 206/223) and `algorithms/algorithms.go` (225 lines vs 126/159). The extra functions in these modules are exclusively private helpers — `validateStorageFile`, `splitOnDot`, `isDigits`, `stringToInt64` in storage; `isDigits`, `parseDigits`, `extractYearMonth`, `parseInt4`, `parseInt2` in algorithms — none of which appear in the other coders. These are legitimate decomposition choices but inflate function count and LOC without changing the public API.

Method count divergence follows directly from this pattern. Coder-1 has 46 total functions vs 29 (coder-2) and 32 (coder-3), a 43.8% divergence against the 20% threshold. The extra 14–17 functions over coder-2 are all private helpers. Notably, coder-1 also includes an exported `StoragePath()` method on `*Storage` not present in coder-2 or coder-3.

Class count is now perfectly converged (15/15/15) for the first time in the pipeline, and cyclomatic complexity divergence is very low at 4.3%, reflecting that all coders have implemented equivalent logical branching. The structural problem is exclusively a volume/decomposition discrepancy in coder-1, not a logical or architectural one.

## Behavioral Analysis

Mean cyclomatic complexity across coders is 4.04 (coder-1), 3.83 (coder-2), and 3.88 (coder-3) — a divergence of only 4.3%, comfortably below the 20% threshold. All three coders have achieved equivalent algorithmic complexity, indicating that conditional branching in business logic (amount validation, ID generation, monthly grouping) is handled in the same way. The slightly higher complexity in coder-1 is consistent with its use of additional private helper functions that each carry their own branch structure (e.g., `parseDigits`, `extractYearMonth`, `parseInt4`), but these do not materially change the behavioral profile.

## API Surface Comparison

| Function/Method Name | Coder-1 | Coder-2 | Coder-3 | In Spec? |
|---------------------|---------|---------|---------|----------|
| AddArguments | ✅ | ✅ | ✅ | Yes |
| AddExpense | ✅ | ✅ | ✅ | Yes |
| AppError | ✅ | ✅ | ✅ | Yes |
| ComputeMonthlySummary | ✅ | ✅ | ✅ | Yes |
| Error | ✅ | ✅ | ✅ | Yes |
| ExpenseRecord | ✅ | ✅ | ✅ | Yes |
| FormatAddSuccess | ✅ | ✅ | ✅ | Yes |
| FormatEmpty | ✅ | ✅ | ✅ | Yes |
| FormatError | ✅ | ✅ | ✅ | Yes |
| FormatExpenseList | ✅ | ✅ | ✅ | Yes |
| FormatMonthlySummary | ✅ | ✅ | ✅ | Yes |
| FormatRemoveSuccess | ✅ | ✅ | ✅ | Yes |
| GenerateNextID | ✅ | ✅ | ✅ | Yes |
| HelpArguments | ✅ | ✅ | ✅ | Yes |
| ListArguments | ✅ | ✅ | ✅ | Yes |
| ListExpenses | ✅ | ✅ | ✅ | Yes |
| Load | ✅ | ✅ | ✅ | Yes |
| MonthlySummaryRecord | ✅ | ✅ | ✅ | Yes |
| NewStorage | ✅ | ✅ | ✅ | Yes |
| NewStorageAt | ✅ | ✅ | ✅ | Yes |
| NextID | ✅ | ✅ | ✅ | Yes |
| ParseAmount | ✅ | ✅ | ✅ | Yes |
| ParseArgv | ✅ | ✅ | ✅ | Yes |
| ParseError | ✅ | ✅ | ✅ | Yes |
| ParsedCommand | ✅ | ✅ | ✅ | Yes |
| RemoveArguments | ✅ | ✅ | ✅ | Yes |
| RemoveExpense | ✅ | ✅ | ✅ | Yes |
| Route | ✅ | ✅ | ✅ | Yes |
| Save | ✅ | ✅ | ✅ | Yes |
| Storage | ✅ | ✅ | ✅ | Yes |
| StorageError | ✅ | ✅ | ✅ | Yes |
| StoragePath | ✅ | ❌ | ❌ | No |
| SummarizeExpenses | ✅ | ✅ | ✅ | Yes |
| SummaryArguments | ✅ | ✅ | ✅ | Yes |

API surface similarity is 98.0%, just above the 90% threshold. The only divergence is `StoragePath()` — an exported getter method on `*Storage` that coder-1 adds but coder-2 and coder-3 do not. This method is not required by the spec's `api-surface.md` and represents a voluntary addition. Its absence from coder-2 and coder-3 is correct; its presence in coder-1 is a minor surplus. At 98.0% this dimension still passes.

## UI Text Comparison

| Message | Coder-1 | Coder-2 | Coder-3 | Spec-Defined? |
|---------|---------|---------|---------|---------------|
| `Error: no expense with ID {N} found.` | ✅ | ✅ | ❌ | Yes — `api-surface.md` remove error |
| `no expense with ID {N} found.` | ❌ | ❌ | ✅ | No — missing "Error: " prefix |
| `Commands:` | ✅ | ✅ | ✅ | Yes |
| `Error: ID must be a positive integer.` | ✅ | ✅ | ✅ | Yes |
| `Error: amount must be a number (e.g., {N} or {N}).` | ✅ | ✅ | ✅ | Yes |
| `Error: amount must be greater than zero.` | ✅ | ✅ | ✅ | Yes |
| `Error: amount must have at most two decimal places.` | ✅ | ✅ | ✅ | Yes |
| `Error: description must not be empty.` | ✅ | ✅ | ✅ | Yes |
| `Error: unknown command 'unknowncmd'. Run 'expense-tracker help' for usage.` | ✅ | ✅ | ✅ | Yes |
| `Expense added successfully (ID: {N})` | ✅ | ✅ | ✅ | Yes |
| `Expense {N} removed successfully.` | ✅ | ✅ | ✅ | Yes |
| `ID Date Description Amount` | ✅ | ✅ | ✅ | Yes |
| `Month Year Total` | ✅ | ✅ | ✅ | Yes |
| `No expense data to summarize.` | ✅ | ✅ | ✅ | Yes |
| `No expenses recorded.` | ✅ | ✅ | ✅ | Yes |
| `Usage: expense-tracker <command> [arguments]` | ✅ | ✅ | ✅ | Yes |
| All command usage lines | ✅ | ✅ | ✅ | Yes |

The sole UI text failure is in coder-3: the "not found" error for `remove` is emitted as `"no expense with ID %d found."` without the `"Error: "` prefix that the spec mandates and that coder-1 and coder-2 produce. Coder-3's implementation notes confirm this was a deliberate choice based on `fmt.Sprintf` assembly, but the spec's `api-surface.md` Error outputs section for `remove` specifies `"Error: no expense with ID <id> found."`. This single string mismatch drops UI text similarity from 100% to 94.9%, which fails the 100% threshold.

## Self-Reported Ambiguities Cross-Reference

| Ambiguity | Coder-1 | Coder-2 | Coder-3 | Measured Impact |
|-----------|---------|---------|---------|-----------------|
| FormatExpenseList empty state (formatter vs handler) | Formatter handles it (FormatExpenseList returns empty msg) | Not explicitly noted; formatter returns empty msg | Not noted; formatter returns empty msg | No divergence — all three converged on formatter handling empty state |
| FormatMonthlySummary empty state | Formatter handles it | Not noted | Not noted | No divergence — all three aligned |
| Error output routing (stdout vs stderr) | Handler output to io.Writer (stdout); parse errors to stderr | Not noted as ambiguity | Not noted as ambiguity | No measured impact — smoke tests pass, no stderr divergence detected |
| Amount validation order (absent/whitespace) | Documented; ParseAmount("") -> number format error | Documented; validates in parser AND handler | Not noted | No divergence in measured output |
| Negative amount error message | Not noted | Documented — parse succeeds then `cents <= 0` check triggers "greater than zero" | Coder-3: `-` char rejected by character validator → "must be a number" | Minor behavior divergence in negative amount path; not captured by smoke tests |
| `remove` not-found error prefix | `"Error: no expense with ID..."` (spec-compliant) | `"Error: no expense with ID..."` (spec-compliant) | `"no expense with ID..."` (missing prefix) | **UI text similarity failure** — the primary remaining blocker |

## Root Cause Analysis

**loc_divergence_pct (39.9%, threshold 15%):** Coder-1 is the sole outlier. Its excess LOC are entirely private helper functions that decompose internal logic further than the other two coders: `validateStorageFile` (40 lines), `splitOnDot`/`isDigits`/`stringToInt64` (30+ lines combined), `parseDigits`/`extractYearMonth`/`parseInt4`/`parseInt2` (~50 lines combined). These decomposition choices are not mandated nor prohibited by the spec. The spec section `algorithms.md` specifies pseudocode for `ParseAmount` but does not prescribe the number or naming of private helpers. Without an explicit constraint on helper decomposition, coders diverge on how granular to make private implementations.

**method_count_divergence_pct (43.8%, threshold 20%):** This is a direct consequence of the same root cause as LOC — coder-1's richer private helper decomposition inflates its function count by 14–17 over coder-2/3. Additionally, coder-1 exports `StoragePath()` which the spec does not require.

**ui_text_similarity_pct (94.9%, threshold 100%):** Coder-3 omits the `"Error: "` prefix in the remove not-found message. The spec's `api-surface.md` specifies the exact string `"Error: no expense with ID <id> found."` in the Error outputs section for the `remove` command handler. Coder-3 notes: "The `remove` not-found error message is assembled in one step via `fmt.Sprintf`" — the implementation apparently formats the string without the `Error: ` prefix, yielding `"no expense with ID %d found."` as the `AppError.Message` value.

## Recommended Spec Clarifications

### Clarification 1: Mandate exact remove not-found error message string including "Error: " prefix
- Affects dimension: `ui_text_similarity_pct`
- Spec location: `specs/tech-spec/api-surface.md` — RemoveExpense handler, Error outputs
- Observed divergence: Coder-1 and coder-2 emit `"Error: no expense with ID <id> found."`. Coder-3 emits `"no expense with ID <id> found."` (missing `"Error: "` prefix).
- Required clarification: In `api-surface.md`, the RemoveExpense error output must be stated verbatim: `"Error: no expense with ID <id> found."` — the `"Error: "` prefix is mandatory and must not be omitted. The `AppError.Message` field must be set to `"no expense with ID <id> found."` but the displayed output via `FormatError` must prepend `"Error: "`.
- Do not change: The phrase `"no expense with ID <id> found."` — only the prefix needs clarification.

### Clarification 2: Mandate a maximum number of private (unexported) functions per package to constrain LOC divergence
- Affects dimension: `loc_divergence_pct`, `method_count_divergence_pct`
- Spec location: `specs/tech-spec/algorithms.md` and `specs/tech-spec/components.md`
- Observed divergence: Coder-1 implements 8 private helpers in `algorithms.go` alone (`isDigits`, `parseDigits`, `extractYearMonth`, `parseInt4`, `parseInt2`, `monthNumberToLabel`) and 5 private helpers in `storage.go` (`validateStorageFile`, `atomicWrite`, `splitOnDot`, `isDigits`, `stringToInt64`), versus 0–1 private helpers in coder-2 and coder-3 for the same packages.
- Required clarification: The spec must explicitly state that `algorithms.go` should implement `ParseAmount` as a single function without private numeric-parsing helpers (standard library `strconv` functions may be used), and that `storage.go` should not add a `validateStorageFile` validation helper beyond what is needed for the atomic-write sequence. Permitted private helpers in storage: `defaultStoragePath`, `formatAmountString/centsToString`, `parseAmountString/stringToCents`, and `atomicWrite/randomSuffix`.
- Do not change: The three exported functions in `algorithms.go` (GenerateNextID, ParseAmount, ComputeMonthlySummary) and their signatures.

### Clarification 3: Explicitly prohibit exporting StoragePath() or any additional Storage methods not in the spec
- Affects dimension: `api_surface_similarity_pct` (currently passing at 98% but close to boundary)
- Spec location: `specs/tech-spec/api-surface.md` — Storage component
- Observed divergence: Coder-1 exports `StoragePath() string` on `*Storage`. Coder-2 and coder-3 do not.
- Required clarification: Add an explicit constraint to `api-surface.md` stating that `*Storage` must expose exactly `NewStorage()`, `NewStorageAt(path string)`, `Load()`, and `Save()` — no additional exported methods. If the storage path is needed for testing, use `NewStorageAt` with a known path.
- Do not change: The existing four exported Storage functions and their signatures.
