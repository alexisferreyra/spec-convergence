# Tech Spec Feedback — Iteration 4

## Context

These clarifications are needed because the following convergence dimensions failed in iteration 4:

- `api_surface_similarity_pct`: 85.33% (threshold: ≥90%) — FAIL
- `ui_text_similarity_pct`: 97.62% (threshold: ≥100%) — FAIL

All structural dimensions passed (LOC 3.17%, Class 5.88%, Method 2.17%, Cyclomatic 11.46%). Re-entering at tech spec only. The high-level spec is correct and must not change.

The implementation language is **Go (standard library only)**. All clarifications below are Go-specific.

---

## Required Clarifications

### Clarification 1: Exhaustive export whitelist for the algorithms package

- **Affects dimension:** api_surface_similarity_pct
- **Current spec location:** `specs/tech-spec/algorithms.md`, section on the `algorithms` package
- **Observed divergence:** Coder-1 exported `CentsToDisplayString` and `DecimalStringToCents` from the `algorithms` package. These are currency-conversion helpers. The current spec lists prohibited names but coder-1 interpreted that list as non-exhaustive, concluding that unlisted names were permitted.
- **Required clarification:** Replace the prohibition list in `algorithms.md` with a strict exhaustive whitelist. Add the following rule:

  > The `algorithms` package MUST export EXACTLY these three functions and no others: `GenerateNextID`, `ParseAmount`, `ComputeMonthlySummary`. Any function not on this list MUST be unexported (lowercase first letter). In particular, currency conversion helpers such as `CentsToDisplayString`, `DecimalStringToCents`, `FormatCents`, `CentsToString`, `StringToCents`, or any helper function MUST be unexported. This list is exhaustive — it is not a sample of prohibited names. Adding any exported symbol beyond these three (regardless of name) is a spec violation.

- **Do not change:** The names, signatures, parameter types, or return types of `GenerateNextID`, `ParseAmount`, and `ComputeMonthlySummary`. Do not add new functions to the whitelist.

---

### Clarification 2: Prohibit exported package-level variables in the handlers package; mandate io.Writer injection

- **Affects dimension:** api_surface_similarity_pct (dominant contributor — accounts for the majority of divergence)
- **Current spec location:** `specs/tech-spec/api-surface.md`, section on the `handlers` package
- **Observed divergence:** Coder-3 exported five package-level variables from the `handlers` package — `LastAddedID`, `LastListEmpty`, `LastListOutput`, `LastSummaryEmpty`, `LastSummaryOutput` — as a bridge mechanism. Each handler function returns only `error`, so coder-3 used exported package-level state to pass results back to the router, which then reads those variables and writes to stdout. Coders 1 and 2 instead received an `io.Writer` parameter and wrote directly.
- **Required clarification:** Add the following rule to `api-surface.md` under the `handlers` package:

  > Every handler function MUST accept an `io.Writer` as its first parameter and write all user-visible output to that writer. Handler functions MUST NOT communicate results to the router via exported package-level variables, global state, or any mechanism other than the `io.Writer` parameter and the `error` return value. The `handlers` package MUST NOT export any package-level variable. Exported package-level variables with names such as `LastAddedID`, `LastListEmpty`, `LastListOutput`, `LastSummaryEmpty`, `LastSummaryOutput`, or any name beginning with `Last` are prohibited. The router MUST pass `os.Stdout` (or the configured writer) to each handler at the call site.

- **Do not change:** The `error` return type of handler functions, the existing handler function names, or the responsibility split between handlers and the router.

---

### Clarification 3: Extend the StorageValidationError prohibition to all packages

- **Affects dimension:** api_surface_similarity_pct
- **Current spec location:** `specs/tech-spec/api-surface.md`, section on error types
- **Observed divergence:** The current prohibition on exporting `NewStorageValidationError` was scoped to the `storage` package. Coder-2 moved the constructor to the `models` package and exported it there as `NewStorageValidationError`, reasoning that the prohibition did not apply outside `storage`.
- **Required clarification:** Update the rule in `api-surface.md` to read:

  > `NewStorageValidationError` MUST NOT be exported from any package in the codebase. This prohibition applies to all packages including but not limited to `storage`, `models`, `expense`, and any other package a coder might introduce. If a validation error type is defined, its constructor function MUST be unexported (e.g., `newStorageValidationError`) regardless of which package it resides in. The prohibition is codebase-wide, not scoped to any single package.

- **Do not change:** The name or fields of the validation error type itself, or whether the type is exported. Only the constructor function must be unexported.

---

### Clarification 4: Specify the exact output for bare invocation (no arguments)

- **Affects dimension:** ui_text_similarity_pct
- **Current spec location:** `specs/tech-spec/api-surface.md`, section on the `main` command / router, bare invocation behaviour
- **Observed divergence:** When invoked with no arguments, coder-3 emits an extra line `Run 'expense-tracker help' for usage.` after the help text. Coders 1 and 2 do not emit this line. The spec does not currently define the exact output for bare invocation, leaving room for this interpretation.
- **Required clarification:** Add the following rule to `api-surface.md` under the router's bare-invocation behaviour:

  > When the program is invoked with no arguments, it MUST print the help text (identical to the output of `expense-tracker help`) and exit with code 0. It MUST NOT print any additional line such as `"Run 'expense-tracker help' for usage."`, `"Use --help for more information."`, or any other supplementary hint line. The output MUST consist of exactly the lines defined in the help text specification and nothing else. The total line count of the bare-invocation output MUST equal the total line count of the `help` subcommand output.

- **Do not change:** The content of the help text itself, the exit code for bare invocation, or the behaviour of the `help` subcommand.
