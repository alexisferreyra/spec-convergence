# Tech Spec Feedback — Iteration 2

## Context

These clarifications are needed because the following convergence dimensions failed in Iteration 2:

- `loc_divergence_pct`: 51.9% (threshold 25%) — primarily Go leftover files in coder-3 + extra modules in coder-2
- `file_count_divergence_pct`: 54.2% (threshold 30%) — same causes
- `folder_depth_divergence_pct`: 100.0% (threshold 30%) — entirely Go leftover directory tree in coder-3
- `api_surface_similarity_pct`: 27.9% (threshold 70%) — Go test function names inflating coder-3's API surface

Root cause analysis: The Python-level implementations are structurally convergent. The failures are caused by (a) non-Python files left in coder-3's workspace from iteration 1, and (b) coder-2 adding extra modules and entry points beyond the spec-mandated package layout. The tech spec package layout section must be made strictly prohibitive.

---

## Required Clarifications

### Clarification 1: Make the package layout exhaustive and strictly prohibit additions

- **Affects dimension:** `file_count_divergence_pct`, `loc_divergence_pct`
- **Current spec location:** `specs/tech-spec/components.md` — Python Package Layout section
- **Observed divergence:** Coder-2 added 7 extra files: `argument_parser.py`, `data_structures.py`, `cli.py`, `__main__.py`, `expense-tracker.py` (hyphen), `setup.py`. These are not in the mandated layout.
- **Required clarification:** Add to the Python Package Layout section immediately after the directory tree:

  > "This module list is exhaustive. You MUST NOT add extra modules, entry points, or packaging files beyond what is listed above. Prohibited additions include: `__main__.py`, `cli.py`, `setup.py`, `setup.cfg`, `pyproject.toml`, `data_structures.py`, `argument_parser.py`, and any second entry-point file. The only permitted top-level Python file is `expense_tracker.py`. Any code beyond the mandated 9 modules (`__init__.py` + 8 component modules) must be incorporated into the appropriate existing module."

- **Do not change:** Component responsibilities, data structure definitions, algorithm specs, CLI contract.

---

### Clarification 2: Require workspace cleanup before implementation

- **Affects dimension:** `loc_divergence_pct`, `file_count_divergence_pct`, `folder_depth_divergence_pct`, `api_surface_similarity_pct`
- **Current spec location:** This is a coder agent instruction, not a spec content issue.
- **Observed divergence:** Coder-3's worktree contained Go files from iteration 1 alongside the Python implementation. These non-Python files were counted by the comparator, producing false failures.
- **Required instruction (add to coder agent invocation context, not to the spec files):** Before writing any new files, delete all files in your workspace that are NOT Python source files. Specifically: remove any `.go` files, `Makefile`, `go.mod`, `go.sum`, or directories named `cmd/`, `internal/`, `integration/`. Do not preserve any files from a previous iteration.

---

### Clarification 3: Clarify description argument quoting

- **Affects dimension:** behavioral correctness
- **Current spec location:** `specs/tech-spec/api-surface.md` — Command: `add`
- **Observed divergence:** Coder-3 used a last-token heuristic (all argv tokens except last = description; last = amount), enabling unquoted multi-word descriptions. Coders 1 and 2 treated `<description>` as a single shell token requiring quotes for multi-word descriptions.
- **Required clarification:** Add to the `add` command definition in `api-surface.md`:

  > "The `<description>` argument is a single positional argv token. Users must quote multi-word descriptions at the shell level. The parser receives the description as one string token and the amount as a separate string token. Do not implement a last-token heuristic to reconstruct multi-word descriptions from multiple argv tokens."

- **Do not change:** The argument names, required/optional status, or the error message text.
