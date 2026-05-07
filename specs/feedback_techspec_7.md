# Tech Spec Feedback — Iteration 7

Generated: 2026-05-06T13:00:00Z
Re-entry reason: ui_text_similarity_pct FAIL (95.1% vs required 100%)

---

## Summary of Iteration 7 Results

All structural and most behavioral dimensions passed in iteration 7. The sole failure is UI text similarity at 95.1%, caused by a single unresolved behavioral split in `--help` and `-h` flag handling. This feedback document provides four targeted clarifications to eliminate all remaining divergence.

---

## Clarification 1: `--help` and `-h` Flag Handling (CRITICAL — primary failure cause)

**Observed divergence:** coder-1 aliased `--help` and `-h` to the `help` command (exit 0, help text). coder-2 and coder-3 treated them as unknown commands (exit 1, error message). This produced different output text and exit codes, directly causing the ui_text_similarity_pct failure.

**Decision: Treat `--help` and `-h` as unknown commands.**

The tech spec MUST explicitly state:

> The only valid top-level tokens that produce help output are: `help` (the literal string). The flag forms `--help` and `-h` are NOT recognized command aliases. If the user invokes `expense-tracker --help` or `expense-tracker -h`, the application MUST treat these as unknown commands and respond identically to any other unknown command: print `Error: unknown command '--help'. Run 'expense-tracker help' for usage.` (substituting the actual token) to stderr and exit with code 1.

The API surface spec and command dispatch algorithm must reflect this: the command router checks the first positional argument against the set `{add, list, remove, summary, help}` only. Any token not in this set — including `--help`, `-h`, `--version`, or any other flag-style input — falls through to the unknown-command handler.

---

## Clarification 2: Package Naming Convention (prevents API surface divergence)

**Observed divergence:** Implementations used inconsistent package names for the ID generator component (`id_generator` with underscore vs `idgenerator` without).

**Decision: Prescribe `idgenerator` (no underscore) as the required package name.**

The tech spec components section MUST specify:

> The ID generation component MUST be implemented in a package named `idgenerator` (no underscore, no hyphen). Go package names are lowercase single words with no separators.

Apply the same single-word, no-separator rule to all other internal packages named in the spec. If a package name requires more than one word, concatenate without separators (e.g., `filestore`, not `file_store` or `fileStore`).

---

## Clarification 3: Error Type Architecture (prevents API surface divergence)

**Observed divergence:** coder-1 exported additional error types (`StorageError`, `ParseError`) beyond the single `AppError` type. coder-2 exported additional constructors/helpers (`NewAppError`, `IsUsageError`). Neither was in the spec; both added symbols that caused API surface divergence.

**Decision: One exported error type, no exported constructors or helpers.**

The tech spec MUST state explicitly:

> The error handling subsystem exports EXACTLY ONE type: `AppError` (a struct implementing the `error` interface). No additional exported error types are permitted (no `StorageError`, `ParseError`, or similar). No exported constructor functions for error types are permitted (no `NewAppError`, `NewStorageError`, etc.). No exported predicate helpers are permitted (no `IsUsageError`, `IsStorageError`, etc.). Internal (unexported) helpers are allowed. The `AppError` struct holds: `Code int` (process exit code), `Message string` (human-readable error text), and `Err error` (optional wrapped cause, may be nil).

---

## Clarification 4: LOC Containment for Parser Helpers (prevents borderline LOC divergence)

**Observed divergence:** LOC divergence was 13.9% in iteration 7 — passing, but close to the 15% threshold. The spread (571–731 lines) suggests implementations differ significantly in how many private parser helper functions they introduce.

**Decision: Constrain the argument parser to a minimal private surface.**

The tech spec algorithms section MUST add:

> The argument parser for each command MUST NOT define more than two unexported helper functions per command. All argument validation logic (missing args, type errors, out-of-range values) is handled inline within the command's parse function or within a single shared `parseArgs` helper, not spread across multiple private utilities. Total LOC for the argument parsing layer (all command parsers combined) MUST NOT exceed 120 lines.

---

## No Other Changes Required

All other dimensions passed comfortably:
- LOC divergence: 13.9% (threshold 15%) — borderline; addressed by Clarification 4
- Class count divergence: 7.1% (threshold 20%) — healthy margin
- Method count divergence: 9.1% (threshold 20%) — healthy margin
- Cyclomatic complexity divergence: 8.4% (threshold 20%) — healthy margin
- API surface similarity: 92.2% (threshold 90%) — passing; Clarifications 2 and 3 will improve this further

The tech spec agent must integrate all four clarifications above into the updated spec without introducing new ambiguities or structural changes. The overall architecture, data structures, and command behavior (other than the `--help`/`-h` decision above) remain unchanged.
