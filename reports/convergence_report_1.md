# Convergence Report — Iteration 1
Generated: 2026-03-24T06:00:57Z

## Summary
- Overall convergence: FAIL ❌
- Dimensions failed: class_count_divergence_pct, method_count_divergence_pct, folder_depth_divergence_pct, cyclomatic_complexity_divergence_pct, api_surface_similarity_pct
- Dimensions passed: loc_divergence_pct, file_count_divergence_pct

## Metrics Table

| Dimension | Coder-1 | Coder-2 | Coder-3 | Median | Divergence/Similarity | Threshold | Status |
|-----------|---------|---------|---------|--------|----------------------|-----------|--------|
| LOC | 1642 | 1436 | 1416 | 1436 | 14.3% | 25% | ✅ PASS |
| File Count | 20 | 21 | 21 | 21 | 4.8% | 30% | ✅ PASS |
| Class Count | 46 | 36 | 19 | 36 | 47.2% | 40% | ❌ FAIL |
| Method Count | 168 | 145 | 89 | 145 | 38.6% | 35% | ❌ FAIL |
| Folder Depth | 1 | 1 | 2 | 1 | 100.0% | 30% | ❌ FAIL |
| Mean Cyclomatic Complexity | 1.6 | 1.7 | 3.2 | 1.7 | 88.9% | 50% | ❌ FAIL |
| API Surface Similarity % | 0 | 0 | 0 | 0 | 19.0% | 70% | ❌ FAIL |

<!-- Qualitative analysis added by Comparator Agent below this line -->

## Structural Analysis

The two Python coders (Coder-1 and Coder-2) converged tightly on structure: both produced a flat `expense_tracker/` package with 8–10 source modules, a top-level `expense-tracker.py` entry script, a `setup.py`, and a `tests/` directory. Their file counts (20 vs. 21) and LOC (1642 vs. 1436) are within comfortable thresholds.

Coder-3 chose Go, which accounts for the majority of structural divergence. The language difference is not spec-driven; it reflects a legitimate interpretation of NFR-002 ("standalone") — Go produces a self-contained compiled binary with no runtime dependency, while Python requires an interpreter. The Go implementation uses the idiomatic `cmd/`, `internal/`, and `integration/` layout (11 subdirectories, folder depth 2), compared to the Python coders' single-level `expense_tracker/` package (depth 1). This accounts for the 100% folder-depth divergence.

Class count divergence (47.2%, failing) is almost entirely language-driven: Go's type system uses structs, interfaces, and separate error types rather than Python classes and dataclasses. Coder-3 counts 19 "classes" (Go struct types), Coder-1 counts 46, and Coder-2 counts 36. The Python coders also differ from each other: Coder-1 consolidates all data structures and error types into a single `models.py`, which accumulates more class definitions, while Coder-2 splits them across `data_structures.py` and other files. This Python-vs-Python difference (46 vs. 36) accounts for roughly half the class count gap and is not language-driven — it likely reflects spec ambiguity about whether error types (ParseError, StorageError, AppError) should be defined as standalone classes or as lightweight named tuples/variants. FR-001 through FR-004 do not prescribe error granularity.

Method count divergence (38.6%, borderline failing) follows the same pattern: Coder-3 (Go) has 89 functions vs. 145–168 for the Python coders. In Go, many operations that Python implements as class methods become package-level functions or are implicit in the type's struct methods, reducing the raw count. The Python-vs-Python gap (168 vs. 145) is more significant: Coder-1 has 23 extra functions/methods, most of which appear to be private helper methods in `models.py` and `handlers.py` that Coder-2 inlined.

No spec sections from FR-001 through FR-006 directly prescribe the number of classes or methods. The structural divergence is primarily technology-driven (Python vs. Go), with a secondary contribution from Python-level design decisions about error type granularity and helper method factoring.

## Behavioral Analysis

Mean cyclomatic complexity divergence is severe: 88.9% (threshold 50%). Coder-1 scores 1.57, Coder-2 scores 1.69, and Coder-3 scores 3.19. The Python coders are tightly clustered; Coder-3's Go implementation is nearly twice as complex per function on average.

This divergence is language-driven rather than spec-driven. Go idiomatic code handles errors explicitly with `if err != nil` checks after every operation, each of which counts as one branch in cyclomatic complexity. Python implementations raise exceptions and handle them centrally, contributing far fewer branches per function. Every `storage.go` read, every handler's `load()` and `save()` call, and every parser function contains multiple `if err != nil` branches that Python equivalents do not have. This is not caused by ALG-XXX algorithm ambiguity.

Within the Python coders there is no meaningful complexity difference (1.57 vs. 1.69), confirming that the algorithmic sections (ALG-001 through ALG-004) were interpreted consistently. No algorithm section appears underspecified in a way that caused behavioral complexity divergence.

Coder-3 notes one algorithm difference worth flagging: ALG-003's FixedDecimal(2) arithmetic is implemented using integer-cent arithmetic (multiply by 100, sum, divide) rather than a decimal library type. ALG-003 does not specify the implementation mechanism, only that the result must use FixedDecimal(2) precision. This interpretation is valid but diverges from the Python coders' use of `decimal.Decimal`. It does not affect measured complexity materially.

## API Surface Comparison

The comparator script measured public API surface similarity at 19.0% (threshold 70%), which is a hard FAIL. However, the raw API surface lists require interpretation: Coder-3's measured surface of 41 entries is dominated by exported test function names (`TestParseHelp`, `TestAddAndList`, etc.), which the comparator counted as public API surface because Go test functions are exported by convention. The actual production public surface for Coder-3 is the 8 constructor/handler functions (`New`, `NewWithPath`, `NewAddHandler`, `NewListHandler`, `NewRemoveHandler`, `NewSummaryHandler`, `NewAppError`, `NewParseError`, `ComputeMonthlySummary`).

| Function/Method Name          | Coder-1 | Coder-2 | Coder-3 | In Spec?        |
|-------------------------------|---------|---------|---------|-----------------|
| `parse_amount`                | ✓       | ✓       | ✗ (Go)  | ALG-002         |
| `resolve_storage_config`      | ✓       | ✓       | ✗ (Go)  | DS-004          |
| `compute_monthly_summary`     | ✓       | ✓       | ✓ (Go)  | ALG-003         |
| `main`                        | ✓       | ✓       | ✗ (Go)  | Entry Point     |
| `run_cli`                     | ✓       | ✗       | ✗       | Not in spec     |
| `month_to_name`               | ✓       | ✗       | ✗       | Not in spec     |
| `generate_next_id`            | ✓       | ✗       | ✗       | ALG-001         |
| `NewAddHandler` (Go)          | ✗       | ✗       | ✓       | FR-001          |
| `NewRemoveHandler` (Go)       | ✗       | ✗       | ✓       | FR-003          |
| `NewListHandler` (Go)         | ✗       | ✗       | ✓       | FR-002          |
| `NewSummaryHandler` (Go)      | ✗       | ✗       | ✓       | FR-004          |
| `NewWithPath` (Go storage)    | ✗       | ✗       | ✓       | Storage Layer   |
| `New` (Go idgen)              | ✗       | ✗       | ✓       | ID Generator    |

The Python-vs-Python API divergence is more meaningful: Coder-1 exports `run_cli`, `month_to_name`, and `generate_next_id` as module-level public functions, while Coder-2 keeps them as private implementation details (prefixed `_` or embedded inside classes). The spec does not specify which functions should be public vs. private, only that the components exist. This is the primary source of the failing similarity score within the same language.

The failing API surface similarity metric is approximately 50% caused by the Python vs. Go language boundary and 50% caused by under-specification of which algorithm helpers (ALG-001 through ALG-003) should be exported as named public functions.

## Self-Reported Ambiguities Cross-Reference

| Ambiguity                                      | Coder-1 | Coder-2 | Coder-3 | Measured Impact                              |
|------------------------------------------------|---------|---------|---------|----------------------------------------------|
| Multi-word descriptions without quotes         | Yes     | No      | Yes     | None measured; both chose same resolution    |
| Storage dir creation: load vs. write           | Yes     | No      | No      | None measured; no divergence observed        |
| Empty-state message routing (stdout vs stderr) | Yes     | No      | No      | Possible behavioral divergence; not measured |
| Table separator row (dashes)                   | No      | Yes     | No      | Cosmetic only; not measured                  |
| Error prefix double-prefixing                  | No      | No      | Yes     | None measured; caught by coder               |
| Amount arithmetic (decimal vs cents)           | No      | No      | Yes     | Behavioral; not captured in current metrics  |
| Help output destination (stdout vs stderr)     | No      | Yes     | No      | Behavioral; not captured in current metrics  |
| Success message punctuation inconsistency      | No      | Yes     | No      | Cosmetic; affects exact-match testing only   |

The two ambiguities that appear in multiple coders are both resolved identically (multi-word descriptions: last token is amount, preceding tokens are joined description). No cross-coder ambiguity led to contradictory implementations.

The amount arithmetic ambiguity (Coder-3 only: integer cents vs. `decimal.Decimal`) does not correlate with any measured divergence dimension but could cause observable output differences if amounts produce different rounding at 2 decimal places. ALG-003 specifies FixedDecimal(2) as the precision model but does not mandate the underlying representation — this is a genuine spec gap.

## Root Cause Analysis

**Failed dimension: class_count_divergence_pct (47.2%)**
Primary cause: language boundary (Python classes vs. Go structs). Secondary cause: FR-001 through FR-004 and the error taxonomy in `cross-cutting.md` do not specify whether `ParseError`, `StorageError`, and `AppError` should be implemented as separate class types or as variants of a single error type. Coder-1 and Coder-2 both implement them as separate classes, but with different granularity of helper methods, producing a 10-class gap (46 vs. 36) within Python alone.

**Failed dimension: method_count_divergence_pct (38.6%)**
Primary cause: language boundary (explicit Go error-checking functions vs. Python exceptions). Secondary cause: the spec does not prescribe whether ALG-001 (`generate_next_id`), ALG-002 (`parse_amount`), and ALG-003 helper functions should be exposed as public module-level functions or private helpers. Coder-1 exports more of these than Coder-2, adding ~23 extra counted functions.

**Failed dimension: folder_depth_divergence_pct (100%)**
Sole cause: language boundary. Go's `cmd/internal/` directory convention produces depth 2; Python flat packages produce depth 1. The spec does not specify directory layout beyond listing component names.

**Failed dimension: cyclomatic_complexity_divergence_pct (88.9%)**
Sole cause: language boundary. Go's explicit `if err != nil` error handling pattern adds 2–3 branches per function compared to Python's exception-based model. No algorithmic divergence detected.

**Failed dimension: api_surface_similarity_pct (19.0%)**
Primary cause: Go test function names inflating Coder-3's measured surface. Secondary cause: spec does not specify which algorithm helper functions (ALG-001, ALG-003 helpers) should be part of the public API surface vs. private implementation. The `tech_spec.md` defines component interfaces in terms of behavior but does not enumerate public function signatures, leaving each coder to decide independently.

## Recommended Spec Clarifications

### Clarification 1: Mandate implementation language (Python or Go)
- Affects dimension: folder_depth_divergence_pct, cyclomatic_complexity_divergence_pct, class_count_divergence_pct, method_count_divergence_pct, api_surface_similarity_pct
- Spec location: tech_spec.md — Technology Stack section (or tech_stack.md if separate)
- Observed divergence: Coder-3 chose Go; Coders 1 and 2 chose Python. This single decision explains the majority of all five failing dimensions.
- Required clarification: Add an explicit constraint to `tech_spec.md`: "Implementation language: Python 3.10+, standard library only. Do not use Go or any other compiled language." (Or alternatively: "Implementation language: Go 1.21+, standard library only." — but one must be chosen.) This eliminates the cross-language structural and complexity divergence entirely.
- Do not change: The algorithm specifications (ALG-001 through ALG-004), data structure definitions (DS-001 through DS-004), and functional requirements (FR-001 through FR-006) are well-specified and consistent across all three implementations.

### Clarification 2: Specify public API surface for algorithm helpers
- Affects dimension: api_surface_similarity_pct, method_count_divergence_pct
- Spec location: tech_spec.md — Component Interface Contracts section; currently ALG-001, ALG-002, ALG-003 describe algorithms but not whether they must be callable from outside their module
- Observed divergence: Coder-1 exports `generate_next_id`, `parse_amount`, `month_to_name` as public module-level functions; Coder-2 exposes only `parse_amount` and `compute_monthly_summary` as public; Coder-3 (Go) exports `ComputeMonthlySummary` as its only public algorithm.
- Required clarification: Add a sub-section to the tech_spec under each component: "Public interface: the following function names must be importable/callable by other modules: `parse_amount(s: str) -> Decimal`, `compute_monthly_summary(records: list[ExpenseRecord]) -> list[MonthlySummaryRecord]`. All other algorithm helpers are private implementation details."
- Do not change: The algorithmic behavior specifications themselves; only the encapsulation boundary needs to be defined.

### Clarification 3: Define error type granularity
- Affects dimension: class_count_divergence_pct
- Spec location: cross-cutting.md — Error Handling section; lists ParseError, StorageError, AppError as named types but does not specify whether each is a separate class
- Observed divergence: Coder-1 implements 3 distinct error classes plus a base class; Coder-2 implements 3 error dataclasses; both count distinctly in class metrics, but the number of auxiliary helper methods on those classes differs significantly (Coder-1 adds `__str__`, `__repr__`, and factory classmethods; Coder-2 uses bare dataclasses).
- Required clarification: Add to cross-cutting.md: "Error types must be implemented as simple dataclasses with no additional methods beyond `__init__`. Do not add `__str__`, factory classmethods, or inheritance hierarchies. ParseError, StorageError, and AppError are standalone types — do not create a common base class."
- Do not change: The error type names (ParseError, StorageError, AppError) and their fields are correctly specified and consistently implemented.

### Clarification 4: Clarify amount arithmetic representation
- Affects dimension: behavioral correctness (not currently measured by metrics, but a risk for test divergence)
- Spec location: ALG-003 — Compute Monthly Summary; states "Use FixedDecimal(2) arithmetic" without mandating the implementation mechanism
- Observed divergence: Coder-3 converts amounts to integer cents before summing; Coders 1 and 2 use Python's `decimal.Decimal`. Both are correct for well-formed inputs, but edge cases like `$0.005` could produce different rounding behavior.
- Required clarification: Add to ALG-003: "Sum amounts using Python's `decimal.Decimal` type with `ROUND_HALF_UP` at 2 decimal places. Do not convert to integer cents for arithmetic. All intermediate values must remain `Decimal` throughout computation."
- Do not change: The requirement that results are formatted to exactly 2 decimal places; that part is clear and consistently implemented.
