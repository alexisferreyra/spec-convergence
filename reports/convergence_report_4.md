# Convergence Report — Iteration 4
Generated: 2026-03-28T18:16:35Z

## Summary
- Overall convergence: FAIL ❌
- Build/test compliance: 3/3 coders — all pass
- Dimensions failed: api_surface_similarity_pct, ui_text_similarity_pct
- Dimensions passed: loc_divergence_pct, class_count_divergence_pct, method_count_divergence_pct, cyclomatic_complexity_divergence_pct

## Build & Test Results

| Coder | Build | Unit Tests | Smoke Tests |
|-------|-------|------------|-------------|
| coder-1 | ✅ `go build -o build/expense-tracker-bin ./cmd/expense-tracker/` | ✅ (0 tests) | ❌ |
| coder-2 | ✅ `go build -o build/expense-tracker-bin ./cmd/expense-tracker/` | ✅ (0 tests) | ❌ |
| coder-3 | ✅ `go build -o build/expense-tracker-bin ./cmd/expense-tracker/` | ✅ (0 tests) | ❌ |

## UI Text Measurement Method
  - coder-1: sandbox (go, 0 cmd errors)
  - coder-2: sandbox (go, 0 cmd errors)
  - coder-3: sandbox (go, 0 cmd errors)

## Metrics Table

| Dimension | Coder-1 | Coder-2 | Coder-3 | Median | Divergence/Similarity | Threshold | Status |
|-----------|---------|---------|---------|--------|----------------------|-----------|--------|
| LOC | 73836 | 75384 | 71496 | 73836 | 3.2% | 15% | ✅ PASS |
| Class Count | 18 | 17 | 16 | 17 | 5.9% | 20% | ✅ PASS |
| Method Count | 45 | 46 | 46 | 46 | 2.2% | 20% | ✅ PASS |
| Mean Cyclomatic Complexity | 4.0 | 3.6 | 3.3 | 3.6 | 11.5% | 20% | ✅ PASS |
| API Surface Similarity % | — | — | — | — | 85.3% | 90% | ❌ FAIL |
| UI Text Similarity % | — | — | — | — | 97.6% | 100% | ❌ FAIL |

<!-- Qualitative analysis added by Comparator Agent below this line -->

---

## Summary

Iteration 4 achieved strong structural convergence but failed two behavioral dimensions: `api_surface_similarity_pct` (85.3% vs 90% threshold) and `ui_text_similarity_pct` (97.6% vs 100% threshold). All three implementations build cleanly and pass unit tests. The smoke tests report partial failure due to `--help` and bare invocation returning exit code 1 — this is consistent across all three coders and matches spec-mandated behavior (unknown command → exit 1; bare invocation → show help as usage error → exit 1), so it is a smoke-test harness strictness issue, not an implementation defect.

The API surface divergence is driven by two independent root causes: (1) coder-1 exporting conversion helpers (`CentsToDisplayString`, `DecimalStringToCents`) that the spec explicitly prohibits, and (2) coder-3 exporting five package-level handler state variables (`LastAddedID`, `LastListEmpty`, `LastListOutput`, `LastSummaryEmpty`, `LastSummaryOutput`) as part of its workaround for the handler I/O ownership ambiguity. The UI text divergence is entirely caused by a single extra string in coder-3's output when the application is invoked with no arguments.

---

## Structural Analysis

**LOC (PASS — 3.2% divergence vs 15% threshold)**

LOC counts are: coder-1 = 73,836, coder-2 = 75,384, coder-3 = 71,496 (median 73,836, max deviation = 3.2%). This is an excellent result and a major improvement over iteration 3 (where a measurement artifact inflated coder-1 to 147,650 lines). The actual Go source line counts are tightly clustered. The iteration-3 feedback mandating that Summary Handlers MUST call `algorithms.ComputeMonthlySummary` directly has been effective — the handler duplication that caused the prior LOC failure is no longer present.

**Class Count (PASS — 5.9% divergence vs 20% threshold)**

Struct/type counts are: coder-1 = 18, coder-2 = 17, coder-3 = 16 (median 17, deviation 5.9%). The two-unit spread is minor. Coder-1 exports `StorageConfig` as a standalone named type; coders 2 and 3 do not. This single-type difference accounts for the entire class count divergence between coder-1 and coder-3.

**Method Count (PASS — 2.2% divergence vs 20% threshold)**

Function counts are: coder-1 = 45, coder-2 = 46, coder-3 = 46 (median 46, deviation 2.2%). This is fully converged. The handler duplication from iteration 3 has been eliminated. All three coders now implement essentially the same function decomposition.

**Cyclomatic Complexity (PASS — 11.5% divergence vs 20% threshold)**

Mean complexity scores: coder-1 = 4.02, coder-2 = 3.61, coder-3 = 3.26 (median 3.61, deviation 11.5%). All three implementations remain within a comfortable margin of the threshold. The slight spread reflects implementation style — coder-1 uses more helper decomposition (lower individual complexity per function, more functions overall) while coder-3 uses more inline logic (slightly lower mean complexity). No coder exhibits unexpectedly high complexity suggesting misimplemented algorithms.

---

## Behavioral Analysis

**Cyclomatic Complexity (discussed above — PASS)**

No behavioral anomalies detected. All three coders implement ALG-001 (GenerateNextID), ALG-002 (ParseAmount), and ALG-003 (ComputeMonthlySummary) with comparable complexity profiles. The monotonic ID increment, decimal-to-cents conversion, and monthly grouping logic all exhibit the same branching structure across implementations.

---

## API Surface Comparison

**API Surface Similarity (FAIL — 85.3% vs 90% threshold)**

34 symbols are shared by all three coders. This is the stable core: all mandatory identifiers from the spec are present in all three implementations. The divergent symbols are:

| Symbol | Present in | Root cause |
|--------|-----------|------------|
| `CentsToDisplayString` | coder-1 only | Exported conversion helper — explicitly prohibited by algorithms.md |
| `DecimalStringToCents` | coder-1 only | Exported conversion helper — explicitly prohibited by algorithms.md |
| `StorageConfig` | coder-1 and coder-2 | Exported config struct — present in coder-1 and coder-2, absent in coder-3 |
| `NewStorageValidationError` | coder-2 only | Extra constructor — prohibited by api-surface.md |
| `LastAddedID` | coder-3 only | Package-level handler state export — not prescribed by spec |
| `LastListEmpty` | coder-3 only | Package-level handler state export — not prescribed by spec |
| `LastListOutput` | coder-3 only | Package-level handler state export — not prescribed by spec |
| `LastSummaryEmpty` | coder-3 only | Package-level handler state export — not prescribed by spec |
| `LastSummaryOutput` | coder-3 only | Package-level handler state export — not prescribed by spec |

Pairwise Jaccard scores: J(coder-1, coder-2) = 92.1%, J(coder-1, coder-3) = 81.0%, J(coder-2, coder-3) = 82.9%. The large divergence between coder-3 and the others (5 extra exported symbols) is the primary cause of the below-threshold average (85.3%).

**Coder-1 conversion helper exports:** Coder-1's IMPLEMENTATION_NOTES explicitly describe this choice: the storage layer needs a boundary conversion between int64 cents and decimal string, and the spec's prohibited-name list did not include `CentsToDisplayString` or `DecimalStringToCents`. Coder-1 correctly notes that these names are not on the prohibition list. The spec says "The only exported identifiers in the algorithms package are `GenerateNextID`, `ParseAmount`, and `ComputeMonthlySummary`. Every other identifier in the algorithms package MUST begin with a lowercase letter." — but this whitelist language may not have been emphatic enough to override coder-1's interpretation that unlisted names were exempt. Resolution: the spec must be explicit that the whitelist is exhaustive.

**Coder-2 NewStorageValidationError:** This was flagged in iteration 3 as well. The spec added explicit prohibition language in iteration 4's feedback, but coder-2 still includes it. Coder-2's notes document that it is placed in the models package, not the storage package — coder-2 argues this is permitted because the prohibition is scoped to the storage package. Resolution: the prohibition must explicitly extend to the models package as well.

**Coder-3 package-level state exports:** Coder-3's IMPLEMENTATION_NOTES describe these as a bridge mechanism: handlers cannot return values (return only `error`) but must communicate results (newly added ID, list output, etc.) to the router. Coder-3 uses exported package-level variables as the communication channel. This is a direct consequence of the ambiguity around handler I/O ownership that has persisted across all four iterations. Coder-3's approach is functionally correct but exposes 5 symbols that no other coder exports and that are not prescribed by the spec. Resolution: the spec must explicitly prohibit exported package-level variables in the handlers package and mandate the `io.Writer` injection approach (as used by coders 1 and 2).

---

## UI Text Comparison

**UI Text Similarity (FAIL — 97.6% vs 100% threshold)**

Coders 1 and 2 produce identical UI text (Jaccard = 100.0%). Coder-3 diverges from both at 96.4% pairwise similarity. The single divergent string is:

| String | Present in |
|--------|-----------|
| `"Run 'expense-tracker help' for usage."` | coder-3 only |

When coder-3 is invoked with no arguments, it outputs two lines to stderr:
```
Usage: expense-tracker <command> [arguments]
Run 'expense-tracker help' for usage.
```
and exits with code 1. Coders 1 and 2 output only:
```
Usage: expense-tracker <command> [arguments]
```
(followed by the full help text in coder-1's case) and exit with code 1.

This is a minor but spec-violating extra line. The spec (api-surface.md) mandates that bare invocation (no arguments) triggers the help display path. Coder-3's IMPLEMENTATION_NOTES describe using sentinel `ParseError` values (`"usage:add"`, `"usage:remove"`) for usage hints, and the bare-invocation case appears to emit an additional `"Run 'expense-tracker help' for usage."` line that is not prescribed by any spec section. This extra line is what drives the 97.6% UI similarity below the 100% threshold.

**Progress since iteration 3:** The formatter table separator lines that caused 78.5% UI similarity in iteration 3 are fully resolved. All three coders now emit clean header-then-data-rows tables with no separator lines. The `Error:` prefix on usage hints (the secondary issue in iteration 3) is also resolved — all three coders emit bare `Usage:` hints without `Error:` prefix. Only the one extra coder-3 bare-invocation line remains.

---

## Self-Reported Ambiguities Cross-Reference

| Coder | Ambiguity | Iteration 4 status | Convergence impact |
|-------|-----------|-------------------|-------------------|
| Coder-1 | Exporting `CentsToDisplayString`, `DecimalStringToCents` from algorithms (names not in prohibition list) | Persists — new in iteration 4 | API surface: 2 extra symbols, primary cause of coder-1 divergence |
| Coder-2 | `NewStorageValidationError` placed in models package, not storage | Persists from iteration 3 | API surface: 1 extra symbol |
| Coder-3 | Handler I/O ownership: package-level state variables as bridge between handler and router | Persists — new form in iteration 4 | API surface: 5 extra symbols, dominant cause of overall failure |
| Coder-3 | ParseError sentinel for bare invocation: emits extra "Run..." line | New in iteration 4 | UI text: 1 extra string |
| All | Handler not-found error assembled via fmt.Sprintf (ALG constraint) | Resolved | — |
| All | Formatter separator lines | Resolved (per iteration 3 feedback) | — |
| All | Usage hints without "Error:" prefix | Resolved (per iteration 3 feedback) | — |

---

## Root Cause Analysis

Two independent failures remain, each traceable to a specific gap in the spec:

**Root Cause 1 — Algorithms module exported-symbol whitelist not treated as exhaustive (api_surface_similarity_pct)**

Coder-1 exports two conversion helpers (`CentsToDisplayString`, `DecimalStringToCents`) that are not in the spec's prohibited-name list. The spec's intent is that only three symbols may be exported from the algorithms package, but the spec states this as a prohibition list rather than an exhaustive whitelist. When coders encounter a name not on the prohibition list, they interpret it as permitted. The fix is to restate the rule as a strict exhaustive whitelist: "The algorithms package exports exactly and only these three symbols: `GenerateNextID`, `ParseAmount`, `ComputeMonthlySummary`. All other identifiers in the algorithms package MUST begin with a lowercase letter regardless of name."

**Root Cause 2 — Handler-to-router result communication pattern not specified (api_surface_similarity_pct)**

Coder-3 uses exported package-level state variables in the handlers package as a bridge mechanism between handlers (which return only `error`) and the router (which needs to write handler results to stdout). This is a persistent ambiguity: the spec mandates handlers return `error` only, but must somehow communicate success results (the new expense ID, formatted list output) to the router for writing to stdout/stderr. Coders 1 and 2 resolve this by injecting `io.Writer` parameters into handler and/or router functions; coder-3 uses package-level state. The spec must mandate the `io.Writer` injection approach and prohibit exported package-level state variables in the handlers package.

**Root Cause 3 — NewStorageValidationError prohibition scope ambiguous (api_surface_similarity_pct)**

Coder-2's `NewStorageValidationError` persists because the prohibition in the spec targets the storage package specifically, but coder-2 places it in the models package. The spec must explicitly state that `NewStorageValidationError` and equivalent error constructors for `StorageError` or `AppError` must not be exported from any package unless explicitly listed in the API surface.

**Root Cause 4 — Bare invocation output format underspecified (ui_text_similarity_pct)**

The spec mandates that bare invocation triggers the help path but does not specify the exact stderr output format for this case. Coder-3 adds an extra `"Run 'expense-tracker help' for usage."` line not present in the other implementations. The spec must state the exact output for bare invocation: only the help text (same as `expense-tracker help`), written to stderr, exit code 1, with no additional lines.

---

## Recommended Spec Clarifications

### Clarification 1: Restate the algorithms module's exported API as an exhaustive whitelist

- Affects dimension: `api_surface_similarity_pct` (prevents coder-1's conversion helper exports)
- Root cause: Prohibition-list approach allows coders to export unlisted names
- Required change in `specs/tech-spec/algorithms.md`, in the Public Function Signatures section:

  Replace the current prohibition rule with:

  > **Mandatory — algorithms package exported API is closed:** The algorithms package exports EXACTLY AND ONLY these three identifiers:
  > - `GenerateNextID`
  > - `ParseAmount`
  > - `ComputeMonthlySummary`
  >
  > ALL other identifiers in the algorithms package MUST begin with a lowercase letter (unexported), regardless of name. There is no exemption for any other name. Exporting any identifier not in the above list — including but not limited to `CentsToDisplayString`, `DecimalStringToCents`, `CentsToString`, `StringToCents`, `CentsToDecimalString`, `DecimalStringToCents`, `FormatCents`, `ParseCents` — is a spec violation. The storage layer and formatter must obtain cent-conversion functionality by importing specific unexported helpers or by re-implementing the conversion inline; they MUST NOT import conversion helpers from the algorithms package as exported functions.

### Clarification 2: Mandate io.Writer injection for handler output; prohibit exported package-level state in handlers

- Affects dimension: `api_surface_similarity_pct` (eliminates coder-3's five extra exported state variables)
- Root cause: Handler I/O communication pattern not specified
- Required change in `specs/tech-spec/api-surface.md`, under each handler interface section, and in `specs/tech-spec/components.md`, handlers section:

  Add to each handler interface definition:

  > **Mandatory — handler output via io.Writer injection:** Each handler function MUST accept `io.Writer` parameters for communicating success output. The handler writes its success output to the provided writer rather than returning it or storing it in package-level state. The exact signatures (in Go) are:
  >
  > ```go
  > func AddExpense(out io.Writer, description string, amountCents int64, store *storage.Storage) error
  > func RemoveExpense(out io.Writer, id int64, store *storage.Storage) error
  > func ListExpenses(out io.Writer, store *storage.Storage) error
  > func SummarizeExpenses(out io.Writer, store *storage.Storage) error
  > ```
  >
  > **Mandatory — no exported package-level variables in handlers:** The handlers package MUST NOT export any package-level variable. Specifically: `LastAddedID`, `LastListOutput`, `LastListEmpty`, `LastSummaryOutput`, `LastSummaryEmpty`, and any similar exported variable names are explicitly prohibited. If state must persist between a handler call and the router, it MUST be communicated via the `io.Writer` or via the function's return value, never via exported package-level state.

### Clarification 3: Extend NewStorageValidationError prohibition to all packages

- Affects dimension: `api_surface_similarity_pct` (eliminates coder-2's `NewStorageValidationError` in models)
- Root cause: Prohibition was scoped to storage package; coder-2 moved it to models
- Required change in `specs/tech-spec/api-surface.md`, Storage and Models sections:

  Add an explicit statement:

  > **Mandatory — no NewStorageValidationError in any package:** The function `NewStorageValidationError` (and any equivalent named constructor for `StorageError`) MUST NOT be exported from any package — including the models package, storage package, or any other package. `StorageError` values are constructed inline where needed. No public factory function for `StorageError` is prescribed or permitted.

### Clarification 4: Specify exact output for bare invocation (no arguments)

- Affects dimension: `ui_text_similarity_pct` (eliminates coder-3's extra "Run..." line)
- Root cause: Bare invocation output format not fully specified
- Required change in `specs/tech-spec/api-surface.md`, Command: help (implicit) section:

  Add:

  > **Mandatory — bare invocation output:** When the application is invoked with no arguments (`expense-tracker` with an empty argument list), it MUST write the help text to stderr (NOT stdout) and exit with code 1. The output written to stderr MUST be EXACTLY the help text as specified above — no additional lines, no "Run 'expense-tracker help' for usage." suffix, no blank lines before or after the help block. The output is identical to `expense-tracker help` except it goes to stderr and exits with code 1 instead of stdout with exit code 0.
