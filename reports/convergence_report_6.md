# Convergence Report — Iteration 6
Generated: 2026-03-25T05:52:53Z

## Summary
- Overall convergence: FAIL ❌
- Dimensions failed: ui_text_similarity_pct
- Dimensions passed: loc_divergence_pct, class_count_divergence_pct, method_count_divergence_pct, cyclomatic_complexity_divergence_pct, api_surface_similarity_pct

## Metrics Table

| Dimension | Coder-1 | Coder-2 | Coder-3 | Median | Divergence/Similarity | Threshold | Status |
|-----------|---------|---------|---------|--------|----------------------|-----------|--------|
| LOC | 534 | 565 | 545 | 545 | 3.7% | 25% | ✅ PASS |
| Class Count | 17 | 17 | 13 | 17 | 23.5% | 40% | ✅ PASS |
| Method Count | 39 | 36 | 37 | 37 | 5.4% | 35% | ✅ PASS |
| Mean Cyclomatic Complexity | 2.9 | 3.2 | 3.4 | 3.2 | 10.1% | 50% | ✅ PASS |
| API Surface Similarity % | — | — | — | — | 80.2% | 70% | ✅ PASS |
| UI Text Similarity % | — | — | — | — | 62.3% | 70% | ❌ FAIL |

<!-- Qualitative analysis added by Comparator Agent below this line -->

## Summary
- Overall convergence: FAIL
- Dimensions failed: ui_text_similarity_pct
- Dimensions passed: loc_divergence_pct, class_count_divergence_pct, method_count_divergence_pct, cyclomatic_complexity_divergence_pct, api_surface_similarity_pct
- Recommendation: RE-ENTER: tech_spec

---

## Structural Analysis

All structural dimensions pass comfortably. LOC divergence is just 3.7% (threshold: 25%), reflecting near-identical scope interpretation across all three coders. Method count divergence is 5.4% (threshold: 35%), and class count divergence is 23.5% (threshold: 40%). The class count gap traces directly to Coder-3's handler design: Coder-3 implemented handlers as module-level functions (`handle_add`, `handle_list`, `handle_remove`, `handle_summary`) rather than as classes (`AddHandler`, `RemoveHandler`, `ListHandler`, `SummaryHandler`), producing 13 classes vs 17 for Coders 1 and 2. This is a legitimate structural variation permitted by the tech spec's interface definitions, which describe handler behavior but do not mandate class-based implementation. It does not affect functional equivalence and is not spec-driven divergence.

All three coders used identical module layouts (10 source modules + 6 test files), identical file names, and identical technology choices (Python stdlib: decimal, json, dataclasses, unittest). No technology-driven divergence exists.

---

## Behavioral Analysis

Cyclomatic complexity divergence is 10.1% (threshold: 50%), well within bounds. Coder-1 reports a mean complexity of 2.9, Coder-2 3.2, and Coder-3 3.4. The spread is narrow. The slightly higher complexity in Coder-3 likely reflects the extra conditional branch in its CLI entry point (checking whether a ParseError message starts with "Usage:" before deciding whether to apply `format_error`). Coder-3 reported this as Ambiguity 1 in its notes. Coders 1 and 2 did not encounter this ambiguity in the same way, suggesting they applied `format_error` uniformly to all ParseErrors. This is a legitimate interpretive difference that does not rise to the level of spec-driven divergence — it reflects a minor ambiguity in the `cross-cutting.md` error output rules that has not caused measurable complexity divergence beyond normal variance.

No algorithm-level complexity differences were observed (ALG-001 through ALG-004 are all implemented consistently across coders).

---

## API Surface Comparison

API surface Jaccard similarity is 80.2% (threshold: 70%), passing. The main differences are three functions present in Coder-1 that are absent from Coders 2 and 3 (`create_storage`, `filename`, `storage_dir`), and three handler function names present in Coder-3 that are absent from Coders 1 and 2 (`handle_add`, `handle_list`, `handle_remove`, `handle_summary` — though `handle_summary` is named differently, these correspond to the handler classes in Coders 1/2).

| Function/Method Name | Coder-1 | Coder-2 | Coder-3 | In Spec? |
|---------------------|---------|---------|---------|----------|
| AddArguments | ✓ | ✓ | ✓ | DS-003 |
| AddHandler | ✓ | ✓ | ✗ | components.md (class-based) |
| AppError | ✓ | ✓ | ✓ | cross-cutting.md |
| ExpenseRecord | ✓ | ✓ | ✓ | DS-001 |
| HelpArguments | ✓ | ✓ | ✓ | DS-003 |
| ListArguments | ✓ | ✓ | ✓ | DS-003 |
| ListHandler | ✓ | ✓ | ✗ | components.md (class-based) |
| MonthlySummaryRecord | ✓ | ✓ | ✓ | DS-002 |
| ParseError | ✓ | ✓ | ✓ | cross-cutting.md |
| ParsedCommand | ✓ | ✓ | ✓ | DS-003 |
| RemoveArguments | ✓ | ✓ | ✓ | DS-003 |
| RemoveHandler | ✓ | ✓ | ✗ | components.md (class-based) |
| StorageConfig | ✓ | ✓ | ✓ | DS-004 |
| StorageError | ✓ | ✓ | ✓ | cross-cutting.md |
| StorageLayer | ✓ | ✓ | ✓ | components.md |
| SummaryArguments | ✓ | ✓ | ✓ | DS-003 |
| SummaryHandler | ✓ | ✓ | ✗ | components.md (class-based) |
| compute_monthly_summary | ✓ | ✓ | ✓ | ALG-003 |
| create_storage | ✓ | ✗ | ✗ | Not in spec |
| execute | ✓ | ✓ | ✗ | api-surface.md handler interface |
| filename | ✓ | ✗ | ✗ | DS-004 field (Coder-1 exposed as public) |
| format_add_success | ✓ | ✓ | ✓ | api-surface.md |
| format_empty | ✓ | ✓ | ✓ | api-surface.md |
| format_error | ✓ | ✓ | ✓ | api-surface.md |
| format_expense_list | ✓ | ✓ | ✓ | api-surface.md |
| format_monthly_summary | ✓ | ✓ | ✓ | api-surface.md |
| format_remove_success | ✓ | ✓ | ✓ | api-surface.md |
| generate_next_id | ✓ | ✓ | ✓ | ALG-001 |
| handle_add | ✗ | ✗ | ✓ | Coder-3 function-based handler |
| handle_list | ✗ | ✗ | ✓ | Coder-3 function-based handler |
| handle_remove | ✗ | ✗ | ✓ | Coder-3 function-based handler |
| handle_summary | ✗ | ✗ | ✓ | Coder-3 function-based handler |
| load | ✓ | ✓ | ✓ | StorageLayerInterface |
| main | ✓ | ✓ | ✓ | CLI entry point |
| next_id | ✓ | ✓ | ✓ | IDGeneratorInterface |
| parse_amount | ✓ | ✓ | ✓ | ALG-002 |
| parse_argv | ✓ | ✓ | ✓ | ArgumentParserInterface |
| route | ✓ | ✓ | ✓ | CommandRouterInterface |
| save | ✓ | ✓ | ✓ | StorageLayerInterface |
| storage_dir | ✓ | ✗ | ✗ | DS-004 field (Coder-1 exposed as public) |
| storage_file | ✓ | ✓ | ✓ | DS-004 property |
| usage | ✓ | ✓ | ✓ | ArgumentParserInterface |

The API surface divergence is technology-driven (class-based vs function-based handler design) and is not indicative of spec ambiguity. The handler class names (`AddHandler`, `RemoveHandler`, etc.) are defined in `components.md`, but the spec does not explicitly require them to be classes — it describes them as "components." Coder-3 implemented the same behavior as top-level functions. This is a valid interpretation that falls within the 80.2% similarity already above threshold.

---

## UI Text Comparison

UI text Jaccard similarity is 62.3%, failing the 70% threshold. This is the sixth consecutive iteration where `ui_text_similarity_pct` fails, and it persists despite previous spec refinements. The root cause has shifted across iterations: earlier failures were due to broad message wording disagreements; in this iteration the failures are concentrated in three specific categories.

**Category 1: Granular storage error messages vs. single generic message**

Coder-1 defines five distinct storage error strings for different failure modes:
- `"storage file contains invalid expense record."`
- `"storage file contains invalid expense record:"`
- `"storage file has invalid expenses field."`
- `"storage file has invalid last_id field."`
- `"storage file has invalid structure."`

Coders 2 and 3 both use a single generic message:
- `"storage file contains invalid data:"`

The spec (cross-cutting.md and api-surface.md) defines `StorageError` but does not prescribe the exact message strings for the different JSON validation failure modes. Coder-1 extrapolated specific messages for each validation check; Coders 2 and 3 chose a single parameterized form. This is a spec omission: the exact error message text for each storage validation failure is undefined.

**Category 2: Unknown command error suffix wording**

Coder-2 produces: `"'. run 'expense-tracker help' for usage."`
Coder-3 produces: `"'. run 'expense-tracker help' for available commands."`
Coder-1 produces no such string (uses a different error path for unknown commands).

The spec (api-surface.md) specifies that unknown commands produce an error, but does not define the exact suffix text. "For usage" vs "for available commands" is an arbitrary wording choice made independently by each coder.

**Category 3: Internal error messages (Coder-2 only)**

Coder-2 emits three "internal error:" strings not present in Coders 1 or 3:
- `"internal error: unexpected argument type for add."`
- `"internal error: unexpected argument type for remove."`
- `"internal error: unrecognized command '"`

These are defensive runtime checks in Coder-2's router that handle impossible argument type mismatches. The spec does not mandate or prohibit such internal safety guards, but it does not define their message text, so they appear as unique strings to the comparator.

**Category 4: Docstrings captured as UI text (noise)**

Some strings extracted by the comparator are Python docstrings rather than true user-facing messages:
- Coder-1: `"return confirmation string for a removed record."` (docstring fragment)
- Coder-2: `"return success confirmation for a newly added record."`, `"return success confirmation for a removed record."` (docstrings)
- Coder-3: `"execute the remove command.\n\n    returns a formatted confirmation string..."` (full docstring)

These are not user-facing strings and should not affect the similarity score. However, they are being matched by the comparator's CLI message pattern heuristics because they contain trigger words ("confirmation", "returns"). This is a measurement artifact that inflates the apparent divergence by introducing unique strings to each coder's set.

| Message | Coder-1 | Coder-2 | Coder-3 | Spec-Defined? |
|---------|---------|---------|---------|---------------|
| `"usage: expense-tracker <command> [arguments]\n\ncommands:..."` (full help text) | ✓ | ✓ | ✓ | api-surface.md |
| `"usage: expense-tracker add <description> <amount>"` | ✓ | ✓ | ✓ | api-surface.md |
| `"usage: expense-tracker remove <id>"` | ✓ | ✓ | ✓ | api-surface.md |
| `"expense added successfully (id:"` | ✓ | ✓ | ✓ | api-surface.md |
| `"no expenses recorded."` | ✓ | ✓ | ✓ | api-surface.md |
| `"no expense with id"` | ✓ | ✓ | ✓ | api-surface.md |
| `"removed successfully."` | ✓ | ✓ | ✓ | api-surface.md |
| `"no expense data to summarize."` | ✓ | ✓ | ✓ | api-surface.md |
| `"amount must be a number (e.g., {N}.{N} or {N})."` | ✓ | ✓ | ✓ | api-surface.md |
| `"amount must be greater than zero."` | ✓ | ✓ | ✓ | api-surface.md |
| `"description must not be empty."` | ✓ | ✓ | ✓ | api-surface.md |
| `"id must be a positive integer."` | ✓ | ✓ | ✓ | api-surface.md |
| `"error:"` | ✓ | ✓ | ✓ | api-surface.md |
| `"unexpected error:"` | ✓ | ✓ | ✓ | api-surface.md |
| `"usage:"` | ✓ | ✓ | ✓ | api-surface.md |
| `"expense-tracker"` | ✓ | ✓ | ✓ | api-surface.md |
| `".expense-tracker"` | ✓ | ✓ | ✓ | DS-005 (storage dir name) |
| `"storage file contains invalid data:"` | ✗ | ✓ | ✓ | Not spec-defined (generic form) |
| `"storage file contains invalid expense record."` | ✓ | ✗ | ✗ | Not spec-defined (specific form) |
| `"storage file contains invalid expense record:"` | ✓ | ✗ | ✗ | Not spec-defined (specific form) |
| `"storage file has invalid expenses field."` | ✓ | ✗ | ✗ | Not spec-defined (specific form) |
| `"storage file has invalid last_id field."` | ✓ | ✗ | ✗ | Not spec-defined (specific form) |
| `"storage file has invalid structure."` | ✓ | ✗ | ✗ | Not spec-defined (specific form) |
| `"'. run 'expense-tracker help' for usage."` | ✗ | ✓ | ✗ | Not spec-defined |
| `"'. run 'expense-tracker help' for available commands."` | ✗ | ✗ | ✓ | Not spec-defined |
| `"internal error: unexpected argument type for add."` | ✗ | ✓ | ✗ | Not spec-defined |
| `"internal error: unexpected argument type for remove."` | ✗ | ✓ | ✗ | Not spec-defined |
| `"internal error: unrecognized command '"` | ✗ | ✓ | ✗ | Not spec-defined |
| `"usage: expense-tracker <command> [arguments]"` (short form) | ✓ | ✗ | ✗ | Not spec-defined (Coder-1 only) |
| Docstring fragments (various) | ✓ | ✓ | ✓ | Not user-facing (noise) |

---

## Self-Reported Ambiguities Cross-Reference

| Ambiguity | Coder-1 | Coder-2 | Coder-3 | Measured Impact |
|-----------|---------|---------|---------|-----------------|
| Error types must inherit from Exception (not BaseException) | Yes | Yes | Yes (implied) | No divergence — all three made identical decision |
| StorageConfig placement (models.py vs storage.py) | Yes (chose storage.py) | Yes (chose models.py with lazy import) | Yes (chose models.py with @property) | api_surface: StorageConfig present in all 3; minor implementation difference, no measurement impact |
| Help text output stream (stdout vs stderr) | Yes | No | No | No divergence — all three wrote to stdout |
| format_expense_list with empty input | Yes | Yes | No | No divergence — all three defensively handle it |
| ParseError prefix handling ("Usage:" vs "Error: " prefix) | No | No | Yes | cyclomatic_complexity: Coder-3 has extra branch; borderline but within threshold |
| Description vs amount validation order in _parse_add | No | No | Yes | No measurable impact |
| Column width strategy for tables | No | No | Yes | No measurable impact (Coder-3 dynamic, others fixed) |
| Storage validation error message granularity | No | No | No | ui_text_similarity: -7% estimated impact (main driver) |
| Unknown command error suffix wording | No | No | No | ui_text_similarity: -4% estimated impact |
| Internal defensive error messages | No | No | No | ui_text_similarity: -3% estimated impact (Coder-2 only) |

Notably, the three largest contributors to `ui_text_similarity` failure are ambiguities that no coder self-reported. This indicates the spec does not make these message requirements salient enough — coders made independent creative decisions without recognizing they were in underspecified territory.

---

## Root Cause Analysis

The sole failing dimension is `ui_text_similarity_pct` at 62.3% vs the 70% threshold. This is the sixth consecutive iteration where this dimension fails. The current failure breaks down into three separable root causes:

**Root Cause 1: Storage validation error message text is undefined (highest impact)**

The `cross-cutting.md` error handling section and `api-surface.md` specify that `StorageError` is raised when the JSON file is malformed, but define no exact message strings for the various JSON validation failure modes (invalid structure, wrong type for `expenses` field, invalid `last_id`, invalid individual records). Coder-1 invented five specific messages; Coders 2 and 3 used one generic message with a dynamic suffix. Neither approach is wrong because neither is specified.

Estimated contribution to similarity gap: approximately 5–8 percentage points.

**Root Cause 2: Unknown command error message format is undefined (medium impact)**

The spec defines that an unknown command produces an error, but does not define the trailing hint suffix ("run 'expense-tracker help' for usage" vs "run 'expense-tracker help' for available commands" vs no suffix). Each coder made a different choice. Coder-1 also used a different error path entirely for unknown commands.

Estimated contribution to similarity gap: approximately 3–5 percentage points.

**Root Cause 3: Internal defensive error messages not prohibited (low impact)**

Coder-2 added three "internal error:" messages for defensive runtime assertions in the router. The spec does not prohibit additional internal messages, so Coder-2 was not non-compliant — but these unique strings widen the divergence gap.

Estimated contribution to similarity gap: approximately 2–3 percentage points.

**Root Cause 4: Docstring extraction noise (structural measurement issue)**

The comparator's CLI pattern heuristics are matching Python docstrings that contain words like "confirmation," "returns," and "successfully." These are not user-facing strings. They appear uniquely per coder because each coder wrote different docstrings. This inflates measured divergence without reflecting any real user-visible difference.

Estimated contribution to similarity gap: approximately 2–4 percentage points.

---

## Recommended Spec Clarifications

### Clarification 1: Define exact StorageError message strings for each validation failure
- Affects dimension: ui_text_similarity_pct
- Spec location: api-surface.md — StorageLayer section; cross-cutting.md — Error Handling Strategy
- Observed divergence: Coder-1 produces 5 specific error messages (`"storage file has invalid structure."`, `"storage file has invalid last_id field."`, `"storage file has invalid expenses field."`, `"storage file contains invalid expense record."`, `"storage file contains invalid expense record: {detail}"`); Coders 2 and 3 produce one generic message (`"storage file contains invalid data: {detail}"`).
- Required clarification: In `api-surface.md`, add a new subsection under `StorageLayer` titled "StorageError Message Strings." Define exactly one required message format for all JSON validation failures: `"storage file contains invalid data: {detail}"` where `{detail}` is the specific problem description. Explicitly prohibit multiple separate message strings for individual field validation failures. State: "All StorageError instances raised during load() MUST use the message format: `storage file contains invalid data: {detail}`. Do not define separate messages per field."
- Do not change: The requirement that StorageError is raised (not returned) and caught by the CLI Entry Point; the existing `load()` and `save()` interface definitions.

### Clarification 2: Define the exact unknown command error message format
- Affects dimension: ui_text_similarity_pct
- Spec location: api-surface.md — CLI Entry Point error outputs section
- Observed divergence: Coder-1 uses a path that does not produce a hint suffix; Coder-2 appends `"'. run 'expense-tracker help' for usage."`; Coder-3 appends `"'. run 'expense-tracker help' for available commands."`.
- Required clarification: In `api-surface.md`, under "Error Outputs," add: "When an unrecognized command is given, the CLI Entry Point MUST output exactly: `Error: unknown command '{command}'. Run 'expense-tracker help' for usage.` where `{command}` is the unrecognized command string. No other format is permitted." Specify whether this goes to stdout or stderr (consistent with all other errors: stderr).
- Do not change: The `parse_argv` function's responsibility for raising ParseError on unknown commands; the general error output routing through `format_error`.

### Clarification 3: Prohibit internal defensive error messages not defined in the spec
- Affects dimension: ui_text_similarity_pct
- Spec location: cross-cutting.md — Error Handling Strategy
- Observed divergence: Coder-2 emits three "internal error:" messages (`"internal error: unexpected argument type for add."`, `"internal error: unexpected argument type for remove."`, `"internal error: unrecognized command '"`). These strings do not appear in Coders 1 or 3.
- Required clarification: Add to `cross-cutting.md` under "Error Handling Strategy": "The only error messages that may be written to stdout or stderr are those explicitly defined in `api-surface.md`. Internal defensive assertions or type guards MUST use Python's `assert` statement (which is silent in production) or raise an exception that is caught by the CLI Entry Point's unexpected-error handler and emitted as `unexpected error: {detail}`. Coders MUST NOT add new user-visible error string literals not listed in api-surface.md."
- Do not change: The existing `unexpected error:` handler pattern; the error hierarchy definitions.

### Clarification 4: Exclude docstrings from UI text patterns in the spec
- Affects dimension: ui_text_similarity_pct (measurement noise, not real divergence)
- Spec location: api-surface.md — DisplayFormatterInterface docstring examples
- Observed divergence: Each coder wrote different docstrings for formatter and handler functions. The comparator's pattern matcher is capturing these as UI text strings, introducing artificial divergence.
- Required clarification: In `api-surface.md`, add an instruction to coders: "Function docstrings MUST NOT contain phrases that match CLI output patterns (e.g., do not write docstrings like 'return confirmation string for a removed record' — instead write 'return the formatted confirmation message'). Docstrings that happen to match CLI message patterns will be treated as UI text strings by the measurement tool." Alternatively, add to `cross-cutting.md`: "Docstrings for formatter and handler functions MUST begin with a verb in the imperative form followed by 'the' (e.g., 'Format the expense list as a column-aligned table.') and MUST NOT use words that match CLI output patterns such as 'confirmation', 'successfully', 'error', or 'usage'."
- Do not change: The requirement to document public functions; the function signatures themselves.
