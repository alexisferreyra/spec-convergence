# Convergence Report — Iteration 2
Generated: 2026-03-24T18:51:33Z

## Summary
- Overall convergence: FAIL ❌
- Dimensions failed: loc_divergence_pct, file_count_divergence_pct, folder_depth_divergence_pct, api_surface_similarity_pct
- Dimensions passed: class_count_divergence_pct, method_count_divergence_pct, cyclomatic_complexity_divergence_pct

## Metrics Table

| Dimension | Coder-1 | Coder-2 | Coder-3 | Median | Divergence/Similarity | Threshold | Status |
|-----------|---------|---------|---------|--------|----------------------|-----------|--------|
| LOC | 1133 | 1663 | 2526 | 1663 | 51.9% | 25% | ❌ FAIL |
| File Count | 17 | 24 | 37 | 24 | 54.2% | 30% | ❌ FAIL |
| Class Count | 42 | 46 | 53 | 46 | 15.2% | 40% | ✅ PASS |
| Method Count | 115 | 166 | 205 | 166 | 30.7% | 35% | ✅ PASS |
| Folder Depth | 1 | 1 | 2 | 1 | 100.0% | 30% | ❌ FAIL |
| Mean Cyclomatic Complexity | 1.7 | 1.7 | 2.3 | 1.7 | 33.7% | 50% | ✅ PASS |
| API Surface Similarity % | 0 | 0 | 0 | 0 | 27.9% | 70% | ❌ FAIL |

<!-- Qualitative analysis added by Comparator Agent below this line -->

## Note on Coder-3 Metric Inflation

Coder-3's worktree retains Go source files from iteration 1 (`cmd/`, `internal/`, `integration/`, `go.mod`, `Makefile`) alongside the new Python implementation. The comparator script measured all files in the directory indiscriminately. The Go files inflate coder-3's reported metrics significantly:

- Reported file_count: 37 (includes Go .go files + Makefile + go.mod)
- Python-only file count: 16 (same spec-mandated layout as coder-1: 10 package modules + 6 test files)
- Reported LOC: 2526 (includes Go source lines)
- Python-only LOC: approximately 900–1100 (estimated from module count parity with coder-1/coder-3 structures)
- Reported folder_count: 13 (includes Go `internal/`, `cmd/`, `integration/`, `handlers/`, etc.)
- Python-only folder count: 2 (`expense_tracker/`, `tests/`)

The failing `loc_divergence_pct`, `file_count_divergence_pct`, and `folder_depth_divergence_pct` dimensions are entirely or predominantly artifacts of Go leftover files. The `api_surface_similarity_pct` failure is partly caused by Go test functions (`TestParseAdd_Valid`, `TestNextID_Sequential`, etc.) being counted as exported public API symbols.

Corrected estimates for coder-3 Python-only:

| Dimension            | Coder-1 | Coder-2 | Coder-3 (Python only) | Would Pass? |
|----------------------|---------|---------|----------------------|-------------|
| File Count           | 16 py   | 23 py   | 16 py                | Likely PASS |
| Folder Depth         | 1       | 1       | 1                    | PASS        |
| API Surface          | 5       | 5       | 5 (Python functions) | Likely PASS |

The `api_surface_similarity_pct` failure would likely resolve if Go test functions were excluded, as all three Python implementations export the same five module-level public functions: `generate_next_id`, `parse_amount`, `compute_monthly_summary`, `main`, and one storage/config resolver.

---

## Summary
- Overall convergence: FAIL
- Dimensions failed: loc_divergence_pct, file_count_divergence_pct, folder_depth_divergence_pct, api_surface_similarity_pct
- Dimensions passed: class_count_divergence_pct, method_count_divergence_pct, cyclomatic_complexity_divergence_pct
- Recommendation: RE-ENTER: tech_spec — add a cleanup instruction to the coder agent prompt or reset coder-3 worktree before re-running. The spec itself is now well-calibrated; the failures are measurement artifacts from Go leftovers, not genuine implementation divergence.

---

## Structural Analysis

The structural picture in iteration 2 is a near-complete convergence at the Python level, masked by Go leftover files in coder-3's worktree.

All three coders followed the mandatory Python Package Layout prescribed in `components.md` Version 2:
- `expense_tracker/` package with exactly the 8 mandated modules: `models.py`, `storage.py`, `id_generator.py`, `parser.py`, `router.py`, `handlers.py`, `formatter.py`, `algorithms.py`
- Top-level `expense_tracker.py` CLI entry point
- `tests/` flat directory

Coder-1 Python layout: 16 `.py` files (10 package + 5 test + 1 entry). Folder depth: 1.
Coder-3 Python layout: 16 `.py` files (10 package + 5 test + 1 entry). Folder depth: 1.

Coder-2 adds extra files outside the spec-mandated layout:
- `expense_tracker/argument_parser.py` — duplicate of `parser.py` (two separate parser implementations in the same package; `parser.py` appears to be a thin wrapper)
- `expense_tracker/data_structures.py` — separates data structures that `components.md` mandates in `models.py`
- `expense_tracker/cli.py` — a wiring module not in the spec-mandated layout
- `expense_tracker/__main__.py` — enables `python -m expense_tracker` invocation (not required by spec)
- `expense-tracker.py` (hyphen) — a second entry point alongside `expense_tracker.py`
- `setup.py` — packaging file not required by spec

Coder-2 has 23 Python files vs. 16 for coder-1 and coder-3. The 7 extra files are entirely voluntary additions: two entry points instead of one, a `data_structures.py` that duplicates `models.py` content, a `cli.py` wiring layer, a `__main__.py`, and a `setup.py`. None of these are specified; some (the extra entry points and the data_structures split) directly contradict the `components.md` Python Package Layout.

The spec-driven `file_count` target is 16 `.py` files. Coder-2's 23-file count is a compliance issue with the package layout specification, not ambiguity in the algorithm or data model specs.

The folder_depth divergence is entirely coder-3's Go leftover directory tree (`cmd/expense-tracker/`, `internal/algorithms/`, etc.). Python-only, all three coders produce depth 1.

---

## Behavioral Analysis

Cyclomatic complexity passed this iteration (33.7%, threshold 50%) because all three coders are now Python. Coder-1 and coder-2 cluster tightly at mean complexity 1.69–1.74; coder-3 is higher at 2.33.

Coder-3's elevated complexity is not primarily spec-driven. The most likely cause is verbose conditional guard chains in the parser (the multi-word description heuristic — "all tokens before the last are the description" — requires additional conditional branching to validate edge cases such as a single-token `add` call). Coder-3 explicitly describes this design choice: treat all argv tokens except the last as the description. This is a valid interpretation but introduces extra branches to handle single-token and zero-token edge cases.

Coder-2's slightly higher complexity (1.74 vs. coder-1's 1.69) is consistent with having more files with more small functions (extra cli.py, argument_parser.py layers each add lightweight branching).

No algorithmic divergence was detected in ALG-001 through ALG-003. All three coders resolved the `decimal.Decimal` vs. integer-cents ambiguity identically (all three use `decimal.Decimal` with `ROUND_HALF_UP`), confirming that the ALG-002/ALG-003 clarification in Version 2 was effective.

---

## API Surface Comparison

The comparator measured similarity at 27.9% (threshold 70%), a hard fail. However, coder-3's measured surface of 46 entries is dominated by exported Go test function names (`TestIDsNeverReused`, `TestComputeMonthlySummary_SortedChronologically`, `TestSaveAndLoad_RoundTrip`, etc.) left over from iteration 1. These inflate coder-3's API surface count from the true Python-only surface (5 public functions) to 46.

Python-only public API surface — all three coders:

| Function/Method Name         | Coder-1 | Coder-2 | Coder-3 | In Spec?           |
|------------------------------|---------|---------|---------|-------------------|
| `generate_next_id`           | ✓       | ✓       | ✓       | ALG-001           |
| `parse_amount`               | ✓       | ✓       | ✓       | ALG-002           |
| `compute_monthly_summary`    | ✓       | ✓       | ✓       | ALG-003           |
| `main`                       | ✓       | ✓       | ✓       | CLI Entry Point   |
| `parse_argv` / `parse_args`  | ✓       | ✗       | ✓       | Argument Parser   |
| `resolve_storage_config`     | ✓       | ✓       | ✗       | DS-004            |

The three mandatory public algorithm functions (`generate_next_id`, `parse_amount`, `compute_monthly_summary`) converged completely across all three coders — the ALG-002/ALG-003 clarification was fully effective. Minor divergence remains at the boundary of internal utility functions (`parse_argv` vs. implicit parser invocation in coder-2, `resolve_storage_config` absent from coder-3). This is cosmetic and would not affect the measured similarity score once Go files are removed.

---

## Self-Reported Ambiguities Cross-Reference

| Ambiguity                                    | Coder-1          | Coder-2          | Coder-3          | Impact                              |
|----------------------------------------------|------------------|------------------|------------------|-------------------------------------|
| Error types: `@dataclass` + `raise` conflict | Resolved same    | Resolved same    | Resolved same    | None — consistent across all three  |
| `parse_amount` decimal check order           | Reject before round | Not mentioned | Not mentioned | Minor; same observable behavior     |
| Multi-word description parsing               | Not mentioned    | Not mentioned    | Tokens all-but-last | Behavioral; adds complexity       |
| Table separator row (dashes in header)       | Not mentioned    | Added dashes     | Not mentioned    | Cosmetic; output format differs     |
| Success message punctuation inconsistency    | Followed spec    | Followed spec    | Followed spec    | None — all three aligned            |
| "Removed IDs never reused" after full delete | Follows ALG-001  | Not mentioned    | Not mentioned    | Acceptable spec-documented edge case|
| Storage error message exact wording (add vs remove) | Follows spec | Follows spec  | Not mentioned    | None — spec was precise enough      |

The most significant unresolved behavioral ambiguity is coder-3's multi-word description parsing heuristic ("all tokens except last = description"). This diverges from coder-1 and coder-2's likely behavior (where unquoted multi-word descriptions would either fail or use a different parsing rule). The spec shows `<description>` as a single positional argument and notes it is "Quoted string" in the API surface table, but does not make quoting mandatory in the CLI contract text. This remains an ambiguity that could affect end-user behavior.

---

## Root Cause Analysis

**Failed dimension: loc_divergence_pct (51.9%)**
Primary cause: Go leftover files in coder-3's worktree inflate LOC from approximately 950 (Python-only) to 2526. Secondary contribution: coder-2's extra voluntary modules (argument_parser.py, cli.py, data_structures.py) add approximately 150–200 lines above the spec-mandated minimum. Python-only coder-1 to coder-3 divergence would likely be under 25%.

**Failed dimension: file_count_divergence_pct (54.2%)**
Two separate causes: (1) coder-3's Go leftover files add 21 non-Python files to the count; (2) coder-2 adds 7 extra Python files beyond the spec-mandated package layout. Both causes are spec compliance issues — the package layout in `components.md` is unambiguous, and the Go files are iteration-1 residue.

**Failed dimension: folder_depth_divergence_pct (100%)**
Sole cause: coder-3's Go leftover directory tree (`cmd/expense-tracker/`, `internal/algorithms/`, etc.) produces folder depth 2. All three Python implementations use depth 1. Not a spec ambiguity.

**Failed dimension: api_surface_similarity_pct (27.9%)**
Primary cause: coder-3's 41 Go test functions counted as exported symbols, diluting the similarity score. Python-only public API surface across all three coders converges at 4–5 identical function names. This is a measurement artifact, not an implementation divergence.

---

## Recommended Spec Clarifications

### Clarification 1: Add worktree reset to agent instructions (highest priority, not a spec change)
- Affects dimension: loc_divergence_pct, file_count_divergence_pct, folder_depth_divergence_pct, api_surface_similarity_pct
- Root cause: Go files from iteration 1 were not removed when coder-3's worktree was reused in iteration 2.
- Required action: The coder agent prompt or `reset_coder_branches.sh` should explicitly remove all non-Python files before iteration 2 begins. Alternatively, the comparator script should filter by file extension (`.py` only) when measuring Python projects. This is a pipeline infrastructure issue, not a spec content issue.

### Clarification 2: Prohibit extra modules beyond the mandated package layout
- Affects dimension: file_count_divergence_pct, loc_divergence_pct, method_count_divergence_pct
- Spec location: `components.md` — Python Package Layout section
- Observed divergence: Coder-2 added `argument_parser.py`, `data_structures.py`, `cli.py`, `__main__.py`, `expense-tracker.py`, and `setup.py` beyond the mandated layout.
- Required clarification: Add to the Python Package Layout section: "The module list above is exhaustive. Do not add extra modules, entry points, or packaging files. In particular: do not add `__main__.py`, `cli.py`, `setup.py`, `setup.cfg`, or `pyproject.toml`. Do not duplicate models into a `data_structures.py` file. The only permitted top-level Python file is `expense_tracker.py`."
- Do not change: The interface definitions, algorithm specs, or data structure definitions — these are correctly specified and consistently implemented.

### Clarification 3: Clarify description argument parsing (quoting vs. heuristic)
- Affects dimension: behavioral correctness (not currently measured, but risks end-user experience divergence)
- Spec location: `api-surface.md` — Command: add — description parameter described as "Quoted string"
- Observed divergence: Coder-3 uses a heuristic ("last token is amount; everything else is description"), enabling unquoted multi-word descriptions. Coders 1 and 2 likely treat `<description>` as a single argv token, requiring shell-quoting for multi-word descriptions.
- Required clarification: Add to the `add` command definition: "The `<description>` argument is a single shell token. Users must quote multi-word descriptions (e.g., `expense-tracker add \"Morning coffee\" 4.50`). The parser must not use a last-token heuristic to split argv into description+amount."
- Impact: Low — this affects only coder-3 and only when descriptions contain spaces, but the output behavior difference (accept vs. reject) would cause cross-implementation test failures in integration testing.
