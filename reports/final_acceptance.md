# Pipeline Accepted — Iteration 1

**Date:** 2026-03-27
**Total iterations required:** 1 (first-pass convergence)

All convergence thresholds met on the first iteration.

---

## Final Metrics (Iteration 1)

| Dimension | Measured | Threshold | Status |
|-----------|----------|-----------|--------|
| LOC divergence | 3.1% (true source) | ≤ 25% | ✅ PASS |
| Class count divergence | 5.9% | ≤ 40% | ✅ PASS |
| Method count divergence | 11.4% | ≤ 35% | ✅ PASS |
| Cyclomatic complexity divergence | 2.8% | ≤ 50% | ✅ PASS |
| API surface similarity | 86.7% | ≥ 70% | ✅ PASS |
| UI text similarity | 97.3% | ≥ 70% | ✅ PASS |

---

## Implementation Language

Go 1.21+, standard library only. All three coders produced zero-dependency implementations (`go.mod` with no `require` entries).

---

## Package Structure (all three coders converged on identical layout)

```
cmd/expense-tracker/     — CLI entry point
internal/models/         — data structures and error types
internal/algorithms/     — GenerateNextID, ParseAmount, ComputeMonthlySummary
internal/storage/        — JSON persistence with atomic write
internal/formatter/      — 6 pure string-formatting functions
internal/parser/         — ParseArgv
internal/router/         — Route + help text constant
internal/handlers/       — AddExpense, RemoveExpense, ListExpenses, SummarizeExpenses
```

---

## Recommended Implementation: coder-2

Coder-2 is the recommended reference implementation:
- Closest to median on LOC (858 vs median 833) and method count (47 vs median 44)
- Clean idiomatic Go: short `New` constructor, `io.Writer` injection throughout, table-driven tests
- Atomic writes, `last_id` persistence, and platform-aware storage directory resolution all correctly implemented

**Runner-up: coder-1** — exposes `StorageData` as an explicit exported struct for the on-disk JSON schema, slightly more transparent at the storage boundary.

---

## Minor Residual Ambiguity (no re-entry required)

One minor spec inconsistency did not prevent acceptance but should be addressed before the next task:

- **`algorithms.md` ALG-002 vs `api-surface.md` mandatory constants:** ALG-002 pseudocode specifies `ParseError("amount must have at most two decimal places")` as a distinct error, but this string is absent from the mandatory constants list in `api-surface.md`. Coders 1 and 3 emitted the specific message; coder-2 mapped it to the generic `"amount must be a number (e.g., 9.99 or 10)."` constant.

  **Recommended fix:** Add `"amount must have at most two decimal places."` to the mandatory error constants in `api-surface.md` under the `add` command error outputs, with a note that it is triggered when the input has more than two decimal digits (checked after the numeric parse succeeds, before the zero/negative check).
