# High-Level Spec Feedback — Iteration 1

## Context

These clarifications are needed because the following convergence dimensions failed in Iteration 1:

| Dimension | Measured | Threshold | Status |
|-----------|----------|-----------|--------|
| class_count_divergence_pct | 47.2% | 40% max | FAIL |
| method_count_divergence_pct | 38.6% | 35% max | FAIL |
| folder_depth_divergence_pct | 100.0% | 30% max | FAIL |
| cyclomatic_complexity_divergence_pct | 88.9% | 50% max | FAIL |
| api_surface_similarity_pct | 19.0% | 70% min | FAIL |

Root cause analysis from the Comparator Report: all five failing dimensions are primarily explained by a single decision — Coder-3 chose Go while Coders 1 and 2 chose Python. The language boundary accounts for the folder-depth divergence (100%), the cyclomatic-complexity divergence (Go's mandatory `if err != nil` error-checking pattern), the class-count gap (Python classes vs. Go structs), the method-count gap, and the near-zero API surface similarity (Go test functions inflate measured surface; naming conventions differ fundamentally between languages).

The high-level spec must add a concrete implementation language constraint so that all three coders independently arrive at the same language choice. Without this, re-running the coding stage will produce language-level divergence again regardless of tech spec quality.

---

## Required Clarifications

### Clarification 1: Mandate the implementation language

- **Affects dimensions:** folder_depth_divergence_pct (100%), cyclomatic_complexity_divergence_pct (88.9%), class_count_divergence_pct (47.2%), method_count_divergence_pct (38.6%), api_surface_similarity_pct (19.0%)
- **Current spec location:** `specs/high-level-spec/constraints.md` — Constraint 2 ("No external runtime dependencies") and NFR-002 in `specs/high-level-spec/non-functional-requirements.md`
- **Observed divergence:** Constraint 2 states that the application must not require the user to install any external runtime "not already guaranteed to be present on a stock installation." Both Python and Go satisfy this from the language author's perspective — Go produces a self-contained compiled binary requiring no runtime; Python 3 is widely available by default on macOS and Linux. Coder-3 interpreted NFR-002 as favouring Go (zero runtime dependency from the user's perspective). Coders 1 and 2 interpreted the same requirement as favouring Python (interpreter assumed present). This ambiguity must be resolved by explicitly mandating one language.
- **Required clarification:** Add a new Constraint 6 to `specs/high-level-spec/constraints.md`:

  > **Implementation language: Python 3.10+, standard library only.** The application must be implemented in Python 3.10 or later, using only modules that are part of the Python standard library (i.e., no pip packages, no third-party wheels). The application is distributed as Python source files and is invoked via the `python` or `python3` interpreter that the user already has installed. The use of any compiled language (Go, Rust, C, C++, etc.) is explicitly out of scope.

  Also update NFR-002 in `specs/high-level-spec/non-functional-requirements.md`: add a clarifying sentence to the Measurable Target:
  > The application is a Python 3 script; the user is expected to have Python 3.10+ installed. No additional packages beyond the Python standard library are required.

- **Do not change:** FR-001 through FR-006 (the functional requirements and their acceptance criteria are well-specified and consistently implemented). NFR-001 (portability), NFR-003 through NFR-006 (unrelated to language choice). Constraint 1 (no network access), Constraint 3 (local data only), Constraints 4–5 (single-user, single-currency).

---

### Clarification 2: Resolve the open question on amount precision and formatting

- **Affects dimensions:** api_surface_similarity_pct (secondary: amount-handling functions diverge in naming and visibility), behavioral correctness (not yet measured but a risk for test divergence)
- **Current spec location:** `specs/high-level-spec/constraints.md` — Open Question 2 ("Amount precision and formatting")
- **Observed divergence:** Open Question 2 was left unresolved in Iteration 1. Coder-3 implemented integer-cent arithmetic; Coders 1 and 2 used `decimal.Decimal`. While both produce correct results for typical inputs, rounding edge cases (e.g., `$0.005`) differ. The open question also leaves the display format ambiguous, though all three coders independently converged on two decimal places with no currency symbol — which should now be codified.
- **Required clarification:** Close Open Question 2 in `specs/high-level-spec/constraints.md` by replacing it with this decision:

  > **RESOLVED — Amount precision and formatting:** Monetary amounts use two decimal places. Input amounts with more than two decimal places are rejected. All stored and displayed amounts are formatted to exactly two decimal places with no currency symbol (e.g., `1.50`, `12.00`, `120.00`). The underlying arithmetic representation for summation is an implementation detail — the displayed result must be rounded to two decimal places using ROUND_HALF_UP semantics.

- **Do not change:** The out-of-scope items. FR-001 through FR-006. The decision not to support currency symbols.

---

### Clarification 3: Resolve the open question on date handling for add

- **Affects dimensions:** behavioral correctness (not measured but a latent divergence risk)
- **Current spec location:** `specs/high-level-spec/constraints.md` — Open Question 1 ("Date override on add")
- **Observed divergence:** All three coders chose to use today's system date automatically, with no option for the user to override. This was a consistent assumption, but the open question remains formally unresolved. It should be closed so that future iterations don't reintroduce ambiguity.
- **Required clarification:** Close Open Question 1 in `specs/high-level-spec/constraints.md` by replacing it with this decision:

  > **RESOLVED — Date on add:** The date is always set automatically to the current local date (year, month, day) at the time the add command executes. No date parameter is accepted on the add command. This is a permanent design decision — date override is explicitly out of scope (see Out of Scope section).

  Also add to the Out of Scope section: "**Date override.** Users cannot specify a custom date when adding an expense. The date is always the current local system date."

- **Do not change:** Anything else. This is a clarification of an already-converged behavior.

---

### Clarification 4: Resolve the open question on list filtering

- **Affects dimensions:** api_surface_similarity_pct (secondary: ensuring no coder adds an unspecified filter parameter)
- **Current spec location:** `specs/high-level-spec/constraints.md` — Open Question 3 ("Filtering the list by month")
- **Observed divergence:** All three coders implemented the list command as showing all records with no filter. This is correct, but the open question remains formally unresolved.
- **Required clarification:** Close Open Question 3 in `specs/high-level-spec/constraints.md` by replacing it with this decision:

  > **RESOLVED — List filtering:** The list command always displays all expense records, unfiltered. An optional month-filter parameter is explicitly out of scope. The summary command is the correct tool for month-specific totals.

  Also add to the Out of Scope section: "**List filtering.** The list command does not accept any filter arguments. It always displays all recorded expenses."

- **Do not change:** Anything else. This is a closure of an already-converged behavior.
