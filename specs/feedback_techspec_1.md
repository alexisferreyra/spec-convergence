# Tech Spec Feedback — Iteration 1

## Context

These clarifications are needed because the following convergence dimensions failed in Iteration 1:

| Dimension | Measured | Threshold | Status |
|-----------|----------|-----------|--------|
| class_count_divergence_pct | 47.2% | 40% max | FAIL |
| method_count_divergence_pct | 38.6% | 35% max | FAIL |
| api_surface_similarity_pct | 19.0% | 70% min | FAIL |

The high-level spec feedback (see `specs/feedback_highlevel_1.md`) mandates Python 3.10+ as the implementation language. Once that constraint is applied and all three coders use Python, the language-boundary divergences (folder depth, cyclomatic complexity) will collapse. However, even within Python, Coders 1 and 2 diverged on:

1. Which algorithm helpers are public vs. private module-level functions
2. How many methods error types carry (bare dataclasses vs. class-with-methods)

These are tech-spec-level gaps that must be closed alongside the high-level spec update.

---

## Required Clarifications

### Clarification 1: Mandate Python-specific directory layout and module structure

- **Affects dimension:** folder_depth_divergence_pct (100% — resolved by language mandate, but layout must be pinned to prevent Python-level variation), file_count_divergence_pct (secondary)
- **Current spec location:** `specs/tech-spec/index.md` — Architecture Summary; `specs/tech-spec/components.md` — Component definitions; currently no directory layout is specified
- **Observed divergence:** Coders 1 and 2 both used a flat `expense_tracker/` Python package, but the exact module decomposition differed slightly (Coder-1: 8 modules including `models.py`; Coder-2: 10 modules including `data_structures.py` and separate handler files). Neither structure is prescribed in the tech spec — only component names are listed.
- **Required clarification:** Add a new section "Python Package Layout" to `specs/tech-spec/components.md` (or `specs/tech-spec/index.md`) specifying the mandatory directory structure:

  ```
  expense_tracker/          # Python package directory
    __init__.py             # package marker, no exports
    models.py               # DS-001 ExpenseRecord, DS-002 MonthlySummaryRecord, DS-003 ParsedCommand, DS-004 StorageConfig; error types ParseError, StorageError, AppError
    storage.py              # Storage Layer component (StorageLayerInterface implementation)
    id_generator.py         # ID Generator component (IDGeneratorInterface implementation)
    parser.py               # Argument Parser component (ArgumentParserInterface implementation)
    router.py               # Command Router component (CommandRouterInterface implementation)
    handlers.py             # Add, Remove, List, Summary handlers (all four in one file)
    formatter.py            # Display Formatter component (DisplayFormatterInterface implementation)
    algorithms.py           # ALG-001, ALG-002, ALG-003 implementations as module-level functions
  expense_tracker.py        # CLI Entry Point — top-level script (invokes ArgumentParser then CommandRouter)
  tests/                    # Test directory (flat, one file per component)
  setup.py or pyproject.toml  # Optional packaging metadata
  ```

  The application is invoked as `python expense_tracker.py <command> [args]` (or via an alias/wrapper configured at packaging time). The package name is `expense_tracker` (underscore, not hyphen).

- **Do not change:** The component responsibilities, interfaces, and algorithm specifications. The CLI contract (external command syntax) in `specs/tech-spec/api-surface.md`.

---

### Clarification 2: Specify the public API surface for algorithm helper functions

- **Affects dimension:** api_surface_similarity_pct (19.0% — the primary Python-vs-Python gap), method_count_divergence_pct (38.6% — secondary: private helpers are not exported and thus reduce measured count)
- **Current spec location:** `specs/tech-spec/algorithms.md` — ALG-001, ALG-002, ALG-003 define pseudocode but do not specify encapsulation; `specs/tech-spec/api-surface.md` — defines component interfaces but does not enumerate public module-level function names in `algorithms.py`
- **Observed divergence:** Coder-1 exported `generate_next_id`, `parse_amount`, `month_to_name`, and `run_cli` as public module-level functions. Coder-2 exposed only `parse_amount` and `compute_monthly_summary` publicly, keeping the rest private (prefixed `_` or embedded in classes). This difference directly causes the low Jaccard similarity in measured API surface.
- **Required clarification:** Add a "Public Function Signatures" sub-section to `specs/tech-spec/algorithms.md` listing the exact Python function signatures that must appear as importable public module-level functions in `algorithms.py`:

  ```python
  # algorithms.py — required public interface

  def generate_next_id(existing_records: list) -> int:
      """ALG-001. Returns the next monotonically increasing integer ID."""

  def parse_amount(raw_input: str) -> decimal.Decimal:
      """ALG-002. Returns a Decimal rounded to 2 places, or raises ParseError."""

  def compute_monthly_summary(records: list) -> list:
      """ALG-003. Returns a list of MonthlySummaryRecord sorted chronologically."""
  ```

  These three functions must be importable as `from expense_tracker.algorithms import generate_next_id, parse_amount, compute_monthly_summary`. All other helper functions within `algorithms.py` (e.g., internal string-to-decimal conversion, month-label mapping) must be private (prefixed `_`). Do not add a public `run_cli` or `month_to_name` function — these are implementation details of the entry point and formatter respectively.

- **Do not change:** The pseudocode logic for ALG-001, ALG-002, ALG-003, ALG-004. The component interface pseudocode in `api-surface.md`. The behavior specifications.

---

### Clarification 3: Specify error type implementation as bare dataclasses

- **Affects dimension:** class_count_divergence_pct (47.2% — within-Python gap of 46 vs. 36 classes is partly driven by method counts on error types)
- **Current spec location:** `specs/tech-spec/cross-cutting.md` — Error Handling Strategy lists ParseError, StorageError, AppError as named types but does not specify their Python implementation form
- **Observed divergence:** Coder-1 implemented error types as classes with `__str__`, `__repr__`, and factory classmethods, resulting in ~3 extra methods per error type (roughly 9 extra methods total). Coder-2 used bare `@dataclass` definitions with only `__init__` (via dataclass auto-generation) and no additional methods. The spec is silent on which is correct.
- **Required clarification:** Add the following to `specs/tech-spec/cross-cutting.md` under the Error Handling Strategy section, after the error table:

  > **Python error type implementation:** Error types (ParseError, StorageError, AppError) must be implemented as Python `@dataclass` classes in `models.py`. Each error type has exactly one field: `message: str`. No additional methods (`__str__`, `__repr__`, factory classmethods, `from_*` constructors) may be added. No common base class (e.g., `BaseAppError`) is permitted — each error type is a standalone dataclass. Example:
  >
  > ```python
  > from dataclasses import dataclass
  >
  > @dataclass
  > class ParseError:
  >     message: str
  >
  > @dataclass
  > class StorageError:
  >     message: str
  >
  > @dataclass
  > class AppError:
  >     message: str
  > ```

- **Do not change:** The error classification table (which layer catches which error type). The error message standards (prefixing, stderr routing). The requirement that no stack traces reach the user.

---

### Clarification 4: Specify amount arithmetic representation in Python

- **Affects dimension:** behavioral correctness (not currently measured by metrics, but a latent test divergence risk)
- **Current spec location:** `specs/tech-spec/algorithms.md` — ALG-003 states "Use FixedDecimal(2) arithmetic" without mandating the Python type; ALG-002 uses `round_half_up` in pseudocode without specifying the Python mechanism
- **Observed divergence:** Coder-3 (Go, now resolved by language mandate) used integer-cent arithmetic. Within the two Python coders there was no arithmetic divergence, but ALG-002 and ALG-003 leave the mechanism implicit.
- **Required clarification:** Add the following implementation note to `specs/tech-spec/algorithms.md` immediately after the ALG-002 pseudocode block:

  > **Python implementation note (ALG-002 and ALG-003):** All amount values must be represented and computed using Python's `decimal.Decimal` type from the standard library `decimal` module. Use `decimal.ROUND_HALF_UP` rounding mode when rounding to 2 decimal places. Do not convert amounts to integer cents for arithmetic. All intermediate summation values must remain `Decimal` throughout; convert to a formatted string only at the display formatting stage. Import example: `from decimal import Decimal, ROUND_HALF_UP`.

- **Do not change:** The pseudocode logic for ALG-002 and ALG-003. The requirement that stored amounts are formatted to exactly two decimal places.
