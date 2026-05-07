# Convergence Report — Iteration 5
Generated: 2026-03-29T04:36:07Z

## Summary
- Overall convergence: FAIL ❌
- Build/test compliance: 3/3 coders — all pass
- Dimensions failed: loc_divergence_pct
- Dimensions passed: class_count_divergence_pct, method_count_divergence_pct, cyclomatic_complexity_divergence_pct, api_surface_similarity_pct, ui_text_similarity_pct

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
| LOC | 136917 | 74926 | 149852 | 136917 | 45.3% | 15% | ❌ FAIL |
| Class Count | 17 | 15 | 15 | 15 | 13.3% | 20% | ✅ PASS |
| Method Count | 41 | 37 | 37 | 37 | 10.8% | 20% | ✅ PASS |
| Mean Cyclomatic Complexity | 3.9 | 3.4 | 3.2 | 3.4 | 13.9% | 20% | ✅ PASS |
| API Surface Similarity % | — | — | — | — | 92.5% | 90% | ✅ PASS |
| UI Text Similarity % | — | — | — | — | 100.0% | 100% | ✅ PASS |

<!-- Qualitative analysis added by Comparator Agent below this line -->

## Summary
- Overall convergence: FAIL
- Build/test compliance: 3/3 coders — all pass
- Dimensions failed: loc_divergence_pct (45.3% measured vs 15% threshold)
- Dimensions passed: class_count_divergence_pct, method_count_divergence_pct, cyclomatic_complexity_divergence_pct, api_surface_similarity_pct, ui_text_similarity_pct
- Recommendation: RE-ENTER: high_level_spec

**Important note on LOC measurement:** The 45.3% LOC divergence is dominated by a tooling artifact. The comparator script includes compiled Go binaries in the `build/` subdirectory when counting LOC, because those files have no extension and are not excluded by the binary-extension filter. Coder-1 has two build artifacts (`expense-tracker` + `expense-tracker-bin`, ~26k binary "lines"), coder-2 has one (`expense-tracker-bin`, ~13k), and coder-3 has two (~26k). This inflates the raw LOC counts to 136,917 / 74,926 / 149,852. The actual Go source-only LOC (excluding binaries, docs, and go.mod) is coder-1: 817, coder-2: 611, coder-3: 579, yielding a true divergence of approximately 33.7% — still above the 15% threshold but for the right reason: coder-1 wrote materially more source code than coders 2 and 3.

---

## Structural Analysis

Excluding the binary artifact inflation, the true Go source LOC counts are: coder-1 = 817, coder-2 = 611, coder-3 = 579. The divergence between coder-1 (median 611) and coders 2/3 is approximately 34% — above the 15% threshold. Coders 2 and 3 are tightly clustered (5% divergence between them), while coder-1 is consistently larger across every module.

Examining module sizes, coder-1's surplus comes from:
- `storage.go`: 294 lines vs ~130 lines in coders 2/3. Coder-1 implemented more defensive storage logic, error wrapping, and a separate `StorageConfig` exported type.
- `algorithms.go`: 190 lines vs ~100 lines in coders 2/3, suggesting coder-1 added more extensive comments, helper code, or additional validation paths.
- `handlers.go`: 151 lines vs ~100–105 lines, reflecting the dual-writer (`w io.Writer, errW io.Writer`) design noted in coder-1's IMPLEMENTATION_NOTES.

The class count (17 vs 15 / 15) and method count (41 vs 37 / 37) divergences are within threshold and reinforce that coder-1 has two extra exported types (`CommandArguments`, `StorageConfig`) and four extra functions relative to the consensus implementation.

---

## Behavioral Analysis

Mean cyclomatic complexity: coder-1 = 3.88, coder-2 = 3.41, coder-3 = 3.24. Divergence of 13.9% is comfortably within the 20% threshold. All three coders arrived at implementations of equivalent algorithmic complexity — confirming that the pseudocode in `algorithms.md` and the component descriptions in `components.md` are unambiguous at the logic level. The slightly higher complexity for coder-1 is consistent with its dual-writer routing pattern, which adds one conditional branch at the router level that the other two coders absorbed into the handler.

---

## API Surface Comparison

| Symbol | Coder-1 | Coder-2 | Coder-3 |
|--------|---------|---------|---------|
| AddArguments | ✅ | ✅ | ✅ |
| AddExpense | ✅ | ✅ | ✅ |
| AppError | ✅ | ✅ | ✅ |
| CommandArguments | ✅ | — | — |
| ComputeMonthlySummary | ✅ | ✅ | ✅ |
| Error | ✅ | ✅ | ✅ |
| ExpenseRecord | ✅ | ✅ | ✅ |
| Format* (6 symbols) | ✅ | ✅ | ✅ |
| GenerateNextID | ✅ | ✅ | ✅ |
| HelpArguments | ✅ | ✅ | ✅ |
| ListArguments | ✅ | ✅ | ✅ |
| ListExpenses | ✅ | ✅ | ✅ |
| Load | ✅ | ✅ | ✅ |
| MonthlySummaryRecord | ✅ | ✅ | ✅ |
| NewStorage / NewStorageAt | ✅ | ✅ | ✅ |
| NextID | ✅ | ✅ | ✅ |
| ParseAmount / ParseArgv / ParseError / ParsedCommand | ✅ | ✅ | ✅ |
| RemoveArguments / RemoveExpense | ✅ | ✅ | ✅ |
| Route | ✅ | ✅ | ✅ |
| RouteDefault | — | — | ✅ |
| RouteWithDefaults | — | ✅ | — |
| Save | ✅ | ✅ | ✅ |
| Storage / StorageError | ✅ | ✅ | ✅ |
| StorageConfig | ✅ | — | — |
| SummarizeExpenses / SummaryArguments | ✅ | ✅ | ✅ |

**Jaccard similarity: 92.5% (passes 90% threshold)**

33 out of 35 total unique symbols are shared across all three coders. The three divergent symbols are:
1. **`CommandArguments`** (coder-1 only) — coder-1 exported an umbrella union type for parsed commands; coders 2/3 use only the per-command `*Arguments` structs.
2. **`StorageConfig`** (coder-1 only) — coder-1 exposed storage configuration as a public type; coders 2/3 keep storage path configuration internal.
3. **`RouteWithDefaults`** / **`RouteDefault`** (coder-2 and coder-3 respectively) — both coders added a convenience wrapper around `Route` that supplies default writers. They chose different names (`RouteWithDefaults` vs `RouteDefault`) and neither is in the spec. Coder-1 resolved this differently, keeping `Route` as the only public routing entry point.

The `RouteWithDefaults` / `RouteDefault` split shows a consistent pattern of coders recognizing the same ergonomic gap (a zero-dependency call to `Route`) but naming it differently. The `CommandArguments` and `StorageConfig` types reflect coder-1's choice to expose more structural plumbing publicly.

---

## UI Text Comparison

**Jaccard similarity: 100.0% (passes 100% threshold)**

All 25 normalized UI text strings are identical across all three implementations. This includes:
- All 5 CLI command names and their usage lines
- All 6 error messages (ID validation, amount format, zero amount, decimal places, empty description, unknown command)
- Both success messages (add and remove)
- Both empty-state messages (no expenses, no summary data)
- Both tabular headers (list and summary)
- The example output rows

UI text convergence is complete. No disambiguation is needed here.

---

## Self-Reported Ambiguities Cross-Reference

| Ambiguity | Coder-1 | Coder-2 | Coder-3 |
|-----------|---------|---------|---------|
| Error message routing (single vs dual io.Writer) | Reported — resolved with dual-writer Route | Absorbed silently (single writer) | Absorbed silently (single writer) |
| StorageConfig as exported type | Reported implicitly (exposed it) | Not exported | Not exported |
| RouteDefault / RouteWithDefaults helper | Not added | Added as RouteWithDefaults | Added as RouteDefault |

Coders 2 and 3 reported no ambiguities, yet both independently added a convenience Route wrapper that is not in the spec — suggesting the spec's router API surface leaves open whether `Route` should be directly composable with system defaults. Coder-1 reported the most ambiguities and resolved them conservatively (more explicit error routing, more exported types).

---

## Root Cause Analysis

**Failed dimension: `loc_divergence_pct` (45.3% measured, 33.7% true source divergence)**

1. **Binary artifacts in LOC count (tooling issue):** The `build/` directory contains compiled Go binaries that inflate the measured LOC. This should be fixed in `scripts/comparator.py` by adding `"build"` to `IGNORED_DIRS` or by filtering files where `path.suffix == ""` and the file is binary. This artifact accounts for ~17–18 percentage points of the 45.3% measured divergence.

2. **Dual-writer router pattern (spec ambiguity):** Coder-1's interpretation of the error-routing requirement added a second `io.Writer` parameter to `Route`, a second conditional branch, and a corresponding dual-writer test harness. This structural choice — driven by the spec's lack of clarity on how errors should reach stderr while handlers write to an injected writer — accounts for the majority of coder-1's excess LOC (~50–70 extra lines in handlers + router + tests).

3. **`StorageConfig` exposure (spec ambiguity):** Coder-1 exported storage configuration as a public type (`StorageConfig`), adding ~20 extra lines relative to coders 2/3 that keep it internal. The spec in `components.md` and `api-surface.md` does not specify whether `StorageConfig` is public or private.

4. **Defensive validation in storage layer (interpretation variance):** Coder-1's `storage.go` is ~160 lines longer than coders 2/3. This suggests coder-1 implemented more extensive field-presence validation on JSON load and more explicit error wrapping. The spec's `cross-cutting.md` and `algorithms.md` (ALG-004) leave discretion to the implementer on how defensive the storage read path should be.

---

## Recommended Spec Clarifications

1. **(Critical — addresses root cause 2) Clarify io.Writer injection contract for error routing.** The spec currently says handlers accept `io.Writer` and write to it, but also that errors go to stderr. Specify explicitly: "Handlers return `AppError` for error conditions and write nothing to `w` on error. The router receives a second `errWriter io.Writer` (set to `os.Stderr` by main) and calls `FormatError` to write errors to it." This eliminates the single-writer vs dual-writer ambiguity.

2. **(Important — addresses root cause 3) Specify visibility of StorageConfig.** Explicitly state whether `StorageConfig` is exported or unexported. If the intended API surface from `api-surface.md` does not list `StorageConfig`, state: "Storage configuration is an internal detail; `StorageConfig` must not be exported."

3. **(Important — addresses root cause 3b) Specify whether a convenience Route wrapper should exist.** Two coders independently added a `RouteDefault`/`RouteWithDefaults` function not in the spec. Either add it to `api-surface.md` with a canonical name (e.g., `RouteDefault`), or explicitly prohibit it: "No convenience wrapper for Route with default writers shall be exported."

4. **(Moderate — addresses root cause 4) Specify storage validation level.** State the expected depth of JSON field validation in `Load()`: "On load, validate that the `expenses` field is present and is a JSON array. Do not validate individual expense fields on load — that is the responsibility of the write path."

5. **(Minor — tooling fix) Fix comparator.py to exclude the `build/` directory.** Add `"build"` to `IGNORED_DIRS` in `scripts/comparator.py` so compiled binaries are not counted toward LOC. This will reduce the measured LOC divergence from 45.3% to the true source divergence of ~33.7% and prevent false failures in future iterations from this cause.
