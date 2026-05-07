# Convergence Report — Iteration 7
Generated: 2026-05-07T02:28:17Z

## Summary
- Overall convergence: FAIL ❌
- Build/test compliance: 3/3 coders — all pass
- Dimensions failed: ui_text_similarity_pct
- Dimensions passed: loc_divergence_pct, class_count_divergence_pct, method_count_divergence_pct, cyclomatic_complexity_divergence_pct, api_surface_similarity_pct

## Build & Test Results

| Coder | Build | Unit Tests | Smoke Tests |
|-------|-------|------------|-------------|
| coder-1 | ✅ `go build -o build/expense-tracker-bin ./cmd/expense-tracker/` | ✅ (0 tests) | ✅ |
| coder-2 | ✅ `go build -o build/expense-tracker-bin ./cmd/expense-tracker/` | ✅ (0 tests) | ❌ |
| coder-3 | ✅ `go build -o build/expense-tracker-bin ./cmd/expense-tracker/` | ✅ (0 tests) | ❌ |

## UI Text Measurement Method
  - coder-1: sandbox (go, 0 cmd errors)
  - coder-2: sandbox (go, 0 cmd errors)
  - coder-3: sandbox (go, 0 cmd errors)

## Metrics Table

| Dimension | Coder-1 | Coder-2 | Coder-3 | Median | Divergence/Similarity | Threshold | Status |
|-----------|---------|---------|---------|--------|----------------------|-----------|--------|
| LOC | 571 | 731 | 663 | 663 | 13.9% | 15% | ✅ PASS |
| Class Count | 15 | 14 | 13 | 14 | 7.1% | 20% | ✅ PASS |
| Method Count | 31 | 36 | 33 | 33 | 9.1% | 20% | ✅ PASS |
| Mean Cyclomatic Complexity | 3.2 | 3.5 | 3.5 | 3.5 | 8.4% | 20% | ✅ PASS |
| API Surface Similarity % | — | — | — | — | 92.2% | 90% | ✅ PASS |
| UI Text Similarity % | — | — | — | — | 95.1% | 100% | ❌ FAIL |

<!-- Qualitative analysis added by Comparator Agent below this line -->

---

## Compliance Notes

All three coders build cleanly and pass unit tests. However, smoke tests reveal a behavioral divergence:

- **coder-1**: Passes all smoke tests, including `expense-tracker-bin --help` (exit 0, prints full help text).
- **coder-2**: Fails `expense-tracker-bin --help` (exit 1, prints `"Error: unknown command '--help'. Run 'expense-tracker help' for usage."`).
- **coder-3**: Fails `expense-tracker-bin --help` (exit 1, prints `"Error: unknown command '--help'. Run 'expense-tracker help' for usage."`).

This divergence is the sole cause of the `ui_text_similarity_pct` failure and is the most critical divergence to resolve.

---

## Qualitative Analysis

### 1. Root Cause of UI Text Failure

The `ui_text_similarity_pct` measured 95.1%, below the 100% threshold. The entire gap is caused by a single behavioral split: how the CLI handles the `--help` and `-h` flags.

**coder-1** (parser.go, line 26) explicitly aliases `"--help"` and `"-h"` to the `"help"` command in its switch statement:
```go
case "help", "--help", "-h":
    return models.ParsedCommand{CommandName: "help", ...}, nil
```

**coder-2** and **coder-3** do not handle these aliases. Their parsers fall through to the `default` case, producing the error strings:
- `"Error: unknown command '--help'. Run 'expense-tracker help' for usage."`
- `"Error: unknown command '-h'. Run 'expense-tracker help' for usage."`

These two extra error strings appear in coder-2's and coder-3's UI text sets but not in coder-1's, reducing Jaccard similarity.

The spec does not explicitly address `--help` or `-h`. Coder-1 inferred these as conventional aliases; coder-2 and coder-3 treated them as unknown commands per the strict "valid commands are: add, list, remove, summary, help" contract.

This is a spec ambiguity, not a logic error in any implementation. All three interpretations are defensible given the current spec text.

---

### 2. Structural Divergence Analysis

#### Lines of Code (13.9% — borderline PASS, threshold 15%)

| Coder | LOC |
|-------|-----|
| coder-1 | 571 |
| coder-2 | 731 |
| coder-3 | 663 |

coder-2 is the largest at 731 LOC, approximately 28% more than coder-1 (571). The excess comes from coder-2's additional internal helpers: a private `parseAdd` and `parseRemove` function in `parser.go` (approximately 55 extra LOC), an `IsUsageError` and `usageError` type for usage-hint differentiation (approximately 30 LOC), and a `NewAppError` constructor. coder-3 sits between them at 663 LOC.

This dimension is borderline: 13.9% vs a 15% threshold. A single additional helper function in any one implementation could push it over.

#### API Surface (92.2% — PASS, threshold 90%)

The API intersection is strong at 31 shared symbols. The differences are:

| Symbol | Present In |
|--------|-----------|
| `StorageError` | coder-1 only |
| `ParseError` | coder-1 only |
| `IsUsageError` | coder-2 only |
| `NewAppError` | coder-2 only |

**coder-1** uses two distinct error types (`ParseError`, `StorageError`) in addition to the shared `AppError`. **coder-2** exports `IsUsageError` and `NewAppError` as part of its error differentiation strategy for usage hints. **coder-3** uses only the core shared set. These differences reflect the spec not being fully prescriptive about error type architecture.

#### Module naming divergence

All three implementations follow the 9-package module breakdown. One minor naming difference: coder-1 and coder-2 use `internal/idgenerator/`, while coder-3 uses `internal/id_generator/` (underscore vs. no separator). The spec specifies the package name `idgenerator` — this should be enforced.

---

### 3. Behavioral Divergence Analysis

The single behavioral difference is the `--help`/`-h` flag handling described above. All other behaviors are aligned:

- Empty invocation (`expense-tracker`) → shows help (all three: exit 0).
- `expense-tracker help` → shows identical help text (all three).
- `expense-tracker list` on empty store → "No expenses recorded." (all three).
- `expense-tracker summary` on empty store → "No expense data to summarize." (all three).
- Unknown command → "Error: unknown command 'X'. Run 'expense-tracker help' for usage." (all three).

The `--help` / `-h` aliases are the only divergence point in command routing.

---

### 4. Self-Reported Ambiguities Cross-Reference

| Ambiguity | Coder-1 | Coder-2 | Coder-3 |
|-----------|---------|---------|---------|
| `--help`/`-h` alias | Silently treated as help (exit 0) | Treated as unknown command (exit 1) | Treated as unknown command (exit 1) |
| FormatExpenseList column alignment | Fixed widths, no explicit alignment note | Right-aligned ID per spec text | Fixed widths, right-aligned |
| Summary column widths | Fixed widths chosen arbitrarily | Not noted | Explicit left/right alignment documented |
| ParseAmount floating-point | Documented as known limitation | Separately handled negative fractions | Not specifically noted |
| Package naming (`idgenerator` vs `id_generator`) | `idgenerator` | `idgenerator` | `id_generator` |

No coder documented the `--help`/`-h` ambiguity as an explicit decision point — coder-1 silently implemented it; coder-2 and coder-3 silently excluded it.

---

### 5. Recommended Spec Clarifications

**Critical (resolves the failing dimension):**

1. **`--help` and `-h` flags**: The spec must explicitly state whether `--help` and `-h` are recognized aliases for the `help` command or are treated as unknown commands. Recommend: add to `api-surface.md` under the `ParseArgv` section a sentence such as: "The flags `--help` and `-h` are **not** recognized commands; they must be routed through the unknown-command error path, producing exit code 1 and the message `Error: unknown command 'FLAG'. Run 'expense-tracker help' for usage.`" — or alternatively, "The flags `--help` and `-h` **must** be treated as aliases for `help`, returning exit code 0 and the standard help text." Either is acceptable; the spec must pick one.

**Recommended (prevent regression on borderline dimensions):**

2. **Package naming**: The spec must prescribe the exact package path. Add to `components.md` or `tech-stack.md`: "The IDGenerator package directory and package name **must** be `idgenerator` (no underscore)."

3. **Error type architecture**: The spec currently prescribes `AppError` as the sole exported error type. Clarify whether implementations may export additional error types (e.g., `ParseError`, `StorageError`, `IsUsageError`) or must use only `AppError`. Recommend adding to `api-surface.md`: "Implementations **must not** export additional error types beyond `AppError`. Internal error differentiation should use unexported types or interface assertions."

4. **LOC containment guidance**: With 13.9% LOC divergence approaching the 15% threshold, the spec should add guidance to `algorithms.md` or `api-surface.md` that private helper functions inside a package (e.g., `parseAdd`, `parseRemove`) are acceptable but the overall function count per package should remain close to the prescribed function signatures.
