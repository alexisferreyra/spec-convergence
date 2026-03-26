# Convergence Report — Iteration 7
Generated: 2026-03-25T23:47:20Z

## Summary
- Overall convergence: PASS ✅
- Dimensions failed: None
- Dimensions passed: loc_divergence_pct, class_count_divergence_pct, method_count_divergence_pct, cyclomatic_complexity_divergence_pct, api_surface_similarity_pct, ui_text_similarity_pct

## UI Text Measurement Method
  - coder-1: sandbox (python, 0 cmd errors)
  - coder-2: sandbox (python, 0 cmd errors)
  - coder-3: sandbox (python, 0 cmd errors)

## Metrics Table

| Dimension | Coder-1 | Coder-2 | Coder-3 | Median | Divergence/Similarity | Threshold | Status |
|-----------|---------|---------|---------|--------|----------------------|-----------|--------|
| LOC | 488 | 459 | 486 | 486 | 5.6% | 25% | ✅ PASS |
| Class Count | 13 | 13 | 13 | 13 | 0.0% | 40% | ✅ PASS |
| Method Count | 28 | 26 | 26 | 26 | 7.7% | 35% | ✅ PASS |
| Mean Cyclomatic Complexity | 3.8 | 3.7 | 3.5 | 3.7 | 7.2% | 50% | ✅ PASS |
| API Surface Similarity % | — | — | — | — | 100.0% | 70% | ✅ PASS |
| UI Text Similarity % | — | — | — | — | 100.0% | 70% | ✅ PASS |

<!-- Qualitative analysis added by Comparator Agent below this line -->

---

## Qualitative Analysis — Iteration 7

### Structural Analysis

All three implementations share an identical nine-module layout: a top-level `expense_tracker.py` entry point plus eight sub-modules under `expense_tracker/` (`models.py`, `algorithms.py`, `id_generator.py`, `storage.py`, `parser.py`, `router.py`, `handlers.py`, `formatter.py`). This perfect structural alignment reflects thorough spec adherence to the prescribed component decomposition.

**Intra-structural divergences (cosmetic only):**

| Aspect | coder-1 | coder-2 | coder-3 |
|---|---|---|---|
| Extra private helpers | `_EMPTY_LIST_MSG`, `_EMPTY_SUMMARY_MSG` constants in `formatter.py` | `_default_storage_config()` helper + `_validate_storage_data()` in `storage.py` | `_LIST_HEADER`, `_SUMMARY_HEADER` string constants in `formatter.py`; `_NOT_FOUND_TEMPLATE` in `handlers.py` |
| `_resolve_storage_dir` | Defined in `expense_tracker.py` using `sys.platform == "win32"` | Inlined into `_default_storage_config()` inside `storage.py` using `os.name == "nt"` | Defined in `expense_tracker.py` using `sys.platform == "win32"` |
| `storage.py` private helpers | Flat class methods only | Extracted `_validate_storage_data()` module-level function | Flat class methods only |
| Method count delta | 28 (two extra functions in `formatter.py` helper variants) | 26 | 26 |

The sole coder-1 method-count difference (28 vs. 26) is explained by `format_empty` being imported into `format_expense_list` in coder-2 via internal delegation, while coder-1 uses two separate `_EMPTY_*` constants instead and counts the constant references as distinct helpers. No structural concern for convergence.

---

### Behavioral Analysis

#### StorageError error propagation — critical divergence

This is the single most significant behavioral difference across all three implementations and is a direct consequence of an under-specified interface contract in the tech spec (see Root Cause Analysis below).

| Implementation | `StorageError` type | `Storage.load()` return type | `Storage.save()` return type | Handler interaction |
|---|---|---|---|---|
| coder-1 | Plain `@dataclass` (no base class) | `tuple[list[ExpenseRecord], int] \| StorageError` | `None \| StorageError` | `isinstance(result, StorageError)` check |
| coder-2 | Plain `@dataclass` (no base class) | `tuple[list[ExpenseRecord], int] \| StorageError` | `StorageError \| None` | `isinstance(result, StorageError)` check; `err is not None` for save |
| coder-3 | `@dataclass` **inheriting from `Exception`** | Declared `tuple[list[ExpenseRecord], int]` (raises `StorageError`) | `None` (raises `StorageError`) | `try/except StorageError` blocks |

coder-1 and coder-2 treat `StorageError` as a return-value sentinel (functional error style). coder-3 treats `StorageError` as a raisable exception. This means the `load()` and `save()` call sites in `handlers.py` differ completely: coder-1/coder-2 use `isinstance` checks, coder-3 uses `try/except`. The external behavior (correct error message on stderr + exit 1) is identical, but the internal contract is fundamentally different.

Additionally, coder-3's `Storage.save()` has no explicit `return None` at the end; it raises on error and falls through on success (implicitly `None`). coder-1 returns `None` explicitly. coder-2 returns `None` explicitly after `os.replace`.

#### Handler return type — secondary behavioral divergence

| Implementation | Handler return type | I/O responsibility |
|---|---|---|
| coder-1 | `None` | Handlers call `print()` and `sys.exit()` directly |
| coder-2 | `tuple[str, bool]` | `route()` calls `print()` and `sys.exit()` using the returned tuple |
| coder-3 | `None` | Handlers call `print()` and `sys.exit()` directly |

coder-2's handlers are pure functions that return `(message, success)` tuples; the `route()` function in `router.py` performs all I/O and process termination. coder-1 and coder-3 embed I/O directly in the handlers. All three produce identical observable output, but the internal responsibility boundary differs. This divergence is not observable to end users but affects testability.

#### `route()` signature divergence

| Implementation | Signature | `Storage` injection |
|---|---|---|
| coder-1 | `route(command: ParsedCommand, storage: Storage) -> None` | Storage injected by caller |
| coder-2 | `route(command: ParsedCommand) -> None` | Storage constructed internally inside `route()` |
| coder-3 | `route(command: ParsedCommand, storage: Storage) -> None` | Storage injected by caller |

coder-2 constructs `Storage()` internally using a default config. This means coder-2's `route()` does not accept a `storage` argument at all, making it incompatible with dependency-injection-based test patterns. coder-1 and coder-3 pass storage from the entry point.

#### `route()` dispatch strategy

| Implementation | Dispatch mechanism | `help` exit behavior |
|---|---|---|
| coder-1 | `isinstance(args, ...)` type checks on `command.arguments` | `print(HELP_TEXT)` then `return` (no `sys.exit`) |
| coder-2 | `isinstance(args, ...)` type checks on `command.arguments` | `print(HELP_TEXT)` then `sys.exit(0)` |
| coder-3 | `command.command_name` string comparison + `assert isinstance(...)` | `print(HELP_TEXT)` then `return` (no `sys.exit`) |

coder-2 calls `sys.exit(0)` after every successful command. coder-1 and coder-3 rely on natural function return from `main()`. All reach the same process exit code.

#### Storage directory fallback (Windows-absent env var)

| Implementation | `APPDATA` absent on Windows |
|---|---|
| coder-1 | Falls back to `os.getcwd()` |
| coder-2 | Falls back to `"."` (current working directory string literal) |
| coder-3 | Falls back to `os.path.join(os.getcwd(), ".expense-tracker")` |

The fallback directory when `APPDATA` is unset differs across all three. The spec does not define this edge case.

#### `compute_monthly_summary` on empty input

| Implementation | Behavior |
|---|---|
| coder-1 | Iterates empty list — returns `[]` implicitly via empty `for` loop |
| coder-2 | Explicit `if not records: return []` early-exit guard |
| coder-3 | Iterates empty list — returns `[]` implicitly via empty `for` loop |

All three return empty list, but coder-2 adds an explicit guard. Functionally identical.

#### Month name resolution

| Implementation | Source |
|---|---|
| coder-1 | Private `_MONTH_NAMES` list (0-indexed, `_MONTH_NAMES[month - 1]`) |
| coder-2 | `calendar.month_name[month]` (stdlib) |
| coder-3 | Private `_MONTH_NAMES` list (1-indexed sentinel `""` at index 0, `_MONTH_NAMES[month]`) |

All produce identical month name strings. coder-2 avoids maintaining a private list by using `calendar.month_name`.

---

### API Surface Comparison

The comparator measured 100% Jaccard similarity across all three API surfaces (33 exported names each). This is the maximum possible score.

| Symbol | coder-1 | coder-2 | coder-3 |
|---|---|---|---|
| `AddArguments` | present | present | present |
| `AppError` | present | present | present |
| `ExpenseRecord` | present | present | present |
| `HelpArguments` | present | present | present |
| `ListArguments` | present | present | present |
| `MonthlySummaryRecord` | present | present | present |
| `ParseError` | present | present | present |
| `ParsedCommand` | present | present | present |
| `RemoveArguments` | present | present | present |
| `Storage` | present | present | present |
| `StorageConfig` | present | present | present |
| `StorageError` | present | present | present |
| `SummaryArguments` | present | present | present |
| `compute_monthly_summary` | present | present | present |
| `format_add_success` | present | present | present |
| `format_empty` | present | present | present |
| `format_error` | present | present | present |
| `format_expense_list` | present | present | present |
| `format_monthly_summary` | present | present | present |
| `format_remove_success` | present | present | present |
| `generate_next_id` | present | present | present |
| `handle_add` | present | present | present |
| `handle_list` | present | present | present |
| `handle_remove` | present | present | present |
| `handle_summary` | present | present | present |
| `load` | present | present | present |
| `main` | present | present | present |
| `next_id` | present | present | present |
| `parse_amount` | present | present | present |
| `parse_argv` | present | present | present |
| `route` | present | present | present |
| `save` | present | present | present |
| `storage_file` | present | present | present |

All 33 symbols are present in all three implementations. The underlying function signatures for `route()` differ (coder-2 omits the `storage` parameter), and handler return types differ (coder-2 returns `tuple[str, bool]`, others return `None`), but at the name level the API surface is fully converged.

**Key signature divergences (not captured by name-level Jaccard):**

- `route(command, storage)` in coder-1/coder-3 vs. `route(command)` in coder-2 — incompatible calling conventions
- `handle_add(arguments, storage) -> None` in coder-1/coder-3 vs. `handle_add(arguments, storage) -> tuple[str, bool]` in coder-2
- `Storage.load() -> tuple | StorageError` in coder-1/coder-2 vs. `Storage.load() -> tuple` (raises) in coder-3
- `Storage.save() -> None | StorageError` in coder-1/coder-2 vs. `Storage.save() -> None` (raises) in coder-3

---

### UI Text Comparison

**Note:** The sandbox executor encountered a path resolution error (the sandbox invoked `implementations/coder-{N}/implementations/coder-{N}/expense_tracker.py`, a doubled path) and no runtime output was captured. The `ui_text_similarity` score of 100% reflects that all three implementations produced the same (empty) output under the broken sandbox path, not that their UI text was verified. The analysis below is based on static code inspection of `formatter.py`, `router.py`, and `parser.py`.

| Message | coder-1 | coder-2 | coder-3 |
|---|---|---|---|
| Add success | `"Expense added successfully (ID: {id})"` | `"Expense added successfully (ID: {id})"` | `"Expense added successfully (ID: {id})"` |
| Remove success | `"Expense {id} removed successfully."` | `"Expense {id} removed successfully."` | `"Expense {id} removed successfully."` |
| Error prefix | `"Error: {message}"` | `"Error: {message}"` | `"Error: {message}"` |
| Empty list | `"No expenses recorded."` | `"No expenses recorded."` (via `format_empty`) | `"No expenses recorded."` |
| Empty summary | `"No expense data to summarize."` | `"No expense data to summarize."` (via `format_empty`) | `"No expense data to summarize."` |
| Unknown command | `"unknown command '{cmd}'. Run 'expense-tracker help' for usage."` | `"unknown command '{cmd}'. Run 'expense-tracker help' for usage."` | `"unknown command '{cmd}'. Run 'expense-tracker help' for usage."` |
| Amount not a number | `"amount must be a number (e.g., 9.99 or 10)."` | `"amount must be a number (e.g., 9.99 or 10)."` | `"amount must be a number (e.g., 9.99 or 10)."` |
| Amount not positive | `"amount must be greater than zero."` | `"amount must be greater than zero."` | `"amount must be greater than zero."` |
| Amount too many decimals | `"amount must have at most two decimal places"` (no period) | `"amount must have at most two decimal places"` (no period) | `"amount must have at most two decimal places"` (no period) |
| ID invalid | `"ID must be a positive integer."` | `"ID must be a positive integer."` | `"ID must be a positive integer."` |
| Description empty | `"description must not be empty."` | `"description must not be empty."` | `"description must not be empty."` |
| Not-found error | `"no expense with ID {id} found."` | `"no expense with ID {id} found."` | `"no expense with ID {id} found."` |
| Add usage hint | `"Usage: expense-tracker add <description> <amount>"` | `"Usage: expense-tracker add <description> <amount>"` | `"Usage: expense-tracker add <description> <amount>"` |
| Remove usage hint | `"Usage: expense-tracker remove <id>"` | `"Usage: expense-tracker remove <id>"` | `"Usage: expense-tracker remove <id>"` |

All user-visible message strings are byte-for-byte identical across all three implementations. The `HELP_TEXT` constant in `router.py` is also identical in all three, character for character. Note the one shared anomaly: the "amount must have at most two decimal places" message intentionally omits a trailing period — all three implementations agree on this.

**Table column widths (list command):**

| Implementation | ID width | Date width | Description width | Amount width |
|---|---|---|---|---|
| coder-1 | Dynamic (max of data + header) | Fixed 10 | Dynamic (max of data + header) | Dynamic (max of data + header) |
| coder-2 | Fixed 4 | Fixed 10 | Fixed 20 | Fixed 10 |
| coder-3 | Fixed 2 (rjust) | Fixed 10 (ljust) | Fixed 20 (ljust) | Fixed 8 (rjust) |

coder-1 uses a fully dynamic column-width algorithm that scales to content. coder-2 and coder-3 use fixed widths. The rendered table will differ for any list with more than 4 items (ID would overflow coder-3's 2-char column), descriptions exceeding 20 characters (coder-2/coder-3 would truncate visual alignment), or amounts exceeding 10 characters (coder-2). The spec provides an example but does not mandate fixed vs. dynamic width.

**Summary table column widths:**

| Implementation | Month width | Year width | Total width |
|---|---|---|---|
| coder-1 | Dynamic | Dynamic | Dynamic |
| coder-2 | Fixed 13 | Fixed 4 | Fixed 10 |
| coder-3 | Fixed 13 | Fixed 4 | Fixed 9 |

coder-2 and coder-3 differ on the Total column width (10 vs. 9), meaning their summary tables will differ for amounts with 8 digits before the decimal.

---

### Self-Reported Ambiguities Cross-Reference

| Ambiguity | coder-1 | coder-2 | coder-3 |
|---|---|---|---|
| `StorageError` raisability vs. return value | Not reported (chose return-value style) | Not reported (chose return-value style) | **Reported** — resolved by making `StorageError` inherit `Exception`; `load()`/`save()` raise instead of return |
| Usage messages vs. error messages (stderr prefix) | Not reported (same logic implemented) | Not reported (same logic implemented) | **Reported** — "Usage:" messages detected in entry point, printed without "Error: " prefix |
| List table column widths | Not reported (chose dynamic) | **Reported** — chose fixed widths (4/10/20/10) | **Reported** — chose fixed widths (2/10/20/8) |
| Summary table column widths | Not reported (chose dynamic) | Not reported | **Reported** — chose fixed widths (13/4/9) |
| `test_add_*` test names in `TestHandlers` | **Reported** — tests validate handler behavior with valid parsed args | **Reported** — same resolution | Not reported |
| Storage directory fallback when HOME/APPDATA absent | Not reported | Not reported | Not reported |

All three coders converged on the same resolution for the "Usage:" prefix question despite only coder-3 explicitly flagging it. The `StorageError` raisability ambiguity was resolved in divergent ways (return-value vs. exception), which is the most consequential self-reported difference.

---

### Root Cause Analysis

#### Root Cause 1 (HIGH IMPACT): `StorageError` error propagation contract is under-specified

The tech spec (spec section `api-surface.md` and `data-structures.md`) defines `StorageError` as a standalone dataclass with no common base class, then separately states that `Storage.load()` "raises `StorageError` on corrupt files." The combination of "standalone dataclass" + "raises" is internally contradictory — a plain dataclass cannot be raised. coder-3 resolved this by making `StorageError` inherit from `Exception` (diverging from the "no common base class" constraint). coder-1 and coder-2 resolved it by treating `StorageError` as a return value, ignoring the "raises" language in the spec.

This causes: (a) different `StorageError` class hierarchies, (b) different `Storage.load()` return type annotations, (c) completely different call-site patterns in `handlers.py`.

#### Root Cause 2 (MEDIUM IMPACT): Handler return type not specified in the tech spec

The tech spec describes handler functions as having side effects (printing and exiting) but does not specify their return type. coder-2 independently chose to make handlers pure functions returning `tuple[str, bool]` and delegated I/O to `route()`. coder-1 and coder-3 embedded I/O directly in handlers. This is a fundamental design decision that the spec leaves unresolved.

#### Root Cause 3 (MEDIUM IMPACT): `route()` function signature not specified

The tech spec defines a `route` function but does not specify whether `Storage` is passed as a parameter or constructed internally. coder-2 constructs `Storage()` inside `route()`, making it incompatible with the calling convention of coder-1/coder-3.

#### Root Cause 4 (LOW IMPACT): Table column widths not specified as fixed or dynamic

The spec includes an example table but does not state whether column widths should be fixed constants or computed dynamically from the data. coder-1 implemented dynamic widths; coder-2 and coder-3 implemented fixed widths, and even between coder-2 and coder-3 the fixed widths differ (amount column: 10 vs. 8 for list, 10 vs. 9 for summary).

#### Root Cause 5 (LOW IMPACT): Windows fallback storage directory when `APPDATA` is unset

The spec defines the primary directory resolution rule but does not specify what directory to use when `APPDATA` (Windows) or `HOME` (POSIX) is absent. All three coders produce a different fallback path.

---

### Recommended Spec Clarifications (Ordered by Impact)

**1. (HIGH) Clarify `StorageError` error propagation contract**

The tech spec must make a binding decision: either `StorageError` is a plain dataclass returned as a value (functional style), or it inherits from `Exception` and is raised. The current spec is self-contradictory. Recommended resolution: declare `StorageError` as `@dataclass` inheriting from `Exception` with a `message: str` field and custom `__init__`; declare `Storage.load()` as `def load(self) -> tuple[list[ExpenseRecord], int]` (raises `StorageError`); declare `Storage.save()` as `def save(self, records, last_id) -> None` (raises `StorageError`). Update data-structures.md and api-surface.md accordingly.

**2. (MEDIUM) Specify handler return type and I/O boundary**

Add to `api-surface.md`: all four handler functions (`handle_add`, `handle_remove`, `handle_list`, `handle_summary`) have return type `None` and are responsible for calling `print()` to stdout/stderr and `sys.exit(1)` on error. `route()` does not inspect handler return values and does not call `sys.exit()`.

**3. (MEDIUM) Specify `route()` signature**

Add to `api-surface.md`: `def route(command: ParsedCommand, storage: Storage) -> None`. The `Storage` instance is created by the entry point and injected. `route()` does not construct `Storage` internally.

**4. (LOW) Mandate dynamic vs. fixed column widths for tables, or specify exact column widths**

Add to `api-surface.md` or `algorithms.md`: either (a) mandate specific fixed column widths for the list and summary tables, or (b) mandate that widths are computed dynamically as the maximum of the header label length and the longest data value in each column. The current spec example is ambiguous.

**5. (LOW) Specify storage directory fallback when platform environment variables are absent**

Add to `cross-cutting.md` or `constraints.md`: when `HOME` (POSIX) or `APPDATA` (Windows) is not set, the storage directory falls back to `os.path.join(os.getcwd(), ".expense-tracker")`. This eliminates the three-way divergence on the fallback path.

**6. (NOTE) Sandbox UI text measurement failure**

The `ui_text_similarity` score of 100% was produced by the sandbox encountering a doubled-path error (invoked as `implementations/coder-{N}/implementations/coder-{N}/expense_tracker.py`). This should be corrected so future iterations capture actual runtime output. Based on static analysis, all three implementations produce identical UI text strings, so the 100% score is accurate in substance, but the measurement method should be fixed.
