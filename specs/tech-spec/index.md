# Technical Specification: Personal Expense Tracker CLI
Version: 8
Last Updated: 2026-03-25
Based on: High-Level Spec Version 1

## 1. Architecture Summary

The Personal Expense Tracker CLI is a single-process, single-user command-line application with no network dependencies. The system is structured as a layered pipeline: a CLI entry point parses raw user input and dispatches to a command router, which delegates to the appropriate command handler. Command handlers contain the core business logic (validation, ID assignment, aggregation) and interact with a storage layer to read and write expense records. The storage layer is the only component that touches the file system; all other components operate exclusively on in-memory data structures.

Data flows in one direction per operation: for write operations (add, remove), the command handler validates input, mutates an in-memory representation of the expense list, and instructs the storage layer to persist the updated state atomically before returning. For read operations (list, summary), the command handler loads the current expense list from the storage layer, transforms it as needed, and formats the result for display. The display/formatter component is responsible solely for converting in-memory data structures into human-readable text strings; it has no knowledge of storage or business rules.

All state is stored in a single file on the local file system under a user-writable directory resolved at startup. No in-memory caching is retained between invocations; each command starts with a fresh load from disk. This design keeps the runtime footprint minimal and ensures the stored file is always the single source of truth.

## 2. Component Diagram

```
[CLI Entry Point]
     |
     | (raw argv tokens)
     v
[Argument Parser]
     |
     | (parsed command + arguments)
     v
[Command Router]
     |
     +-------> [Add Handler] ---------> [ID Generator]
     |                |
     +-------> [Remove Handler]         |
     |                |                 v
     +-------> [List Handler]    [Storage Layer] <--> [Local File System]
     |                |                 ^
     +-------> [Summary Handler]        |
                      |                 |
                      +---------> ------+
                      |
                      v
              [Display Formatter]
                      |
                      v
               [Standard Output]
```

Arrow meanings:
- [CLI Entry Point] --> (argv tokens) --> [Argument Parser]: raw command-line tokens
- [Argument Parser] --> (parsed command + typed args) --> [Command Router]: structured command representation
- [Command Router] --> (dispatched call) --> [Handler]: selects and invokes the correct handler
- [Handler] --> (read/write request) --> [Storage Layer]: load or persist expense list
- [Add Handler] --> (ID request) --> [ID Generator]: obtains next unique integer ID
- [Storage Layer] --> (file read/write) --> [Local File System]: serialized expense data
- [Handler] --> (data structure) --> [Display Formatter]: in-memory data to format for display
- [Display Formatter] --> (text lines) --> [Standard Output]: final user-visible output

## 3. File Index

Detail is organized across these files — read them as needed during implementation:
- `components.md` — Component responsibilities, inputs/outputs, invariants, error conditions
- `data-structures.md` — All data structure definitions (DS-001 through DS-004)
- `algorithms.md` — Pseudocode for all non-trivial algorithms (ALG-001 through ALG-004)
- `api-surface.md` — All interface definitions: CLI contract, internal interfaces, storage interface
- `cross-cutting.md` — State management, error handling, observability, security, scalability

---

## Changelog

### Version 8 (2026-03-25)
Language migration from Python to Go. All language-specific content removed from the tech spec files and moved to `specs/tech-stack.md` (MANDATORY Go guide). Changes per file:
1. **components.md** — Replaced "Python Package Layout" with language-agnostic "Implementation Layout" section (exact Go layout in `tech-stack.md`).
2. **algorithms.md** — Replaced Python `decimal.Decimal` note with language-agnostic amount representation note; replaced Python function signatures with abstract pseudocode signatures.
3. **api-surface.md** — Replaced Python naming rules with language-agnostic mandatory names (`ParseArgv`, `Route`, `NextID`, `FormatExpenseList`, etc.); removed Python syntax from interface definitions; updated Assembly constraint to be language-agnostic.
4. **cross-cutting.md** — Replaced Python `unittest` testing section with language-agnostic test framework guidance; replaced Python-specific error type implementation with abstract definition; updated Documentation Standards to remove Python docstring vocabulary rules (Go-specific rules in `tech-stack.md`).
5. **tech-stack.md** — Created MANDATORY Go implementation guide with: exact package layout, standard library packages, `int64` cents amount representation, mandatory struct/type names, function name mapping table, CLI entry point pattern, test file names and mandatory test function names, Go comment conventions.

### Version 7 (2026-03-24)
Applied four clarifications from `specs/feedback_techspec_6.md` to resolve `ui_text_similarity_pct` divergence:
1. **api-surface.md** — Added "Mandatory StorageError Message Strings" block to `StorageLayerInterface` mandating that ALL JSON validation failures use the single template `"storage file contains invalid data: {detail}"` (with mandatory prefix including trailing space after colon). Added explicit prohibition block listing five distinct per-field message string forms that are forbidden.
2. **api-surface.md** — Added new "Command: unknown (error)" section after the `help` command section. Specifies that unrecognized command names MUST produce `Error: unknown command '{command}'. Run 'expense-tracker help' for usage.` to stderr with exit code 1. Added a "Mandatory Message Constant" block with the verbatim constant (excluding the `Error: ` prefix).
3. **cross-cutting.md** — Added "Prohibition on non-spec defensive messages" paragraph to the "Error Handling Strategy" section. Implementations MUST NOT emit error strings not defined in this spec; defensive checks for structurally impossible conditions MUST use `assert`/`raise AssertionError` rather than custom user-facing messages; strings of the form `"internal error: ..."` are explicitly prohibited.
4. **cross-cutting.md** — Extended the forbidden keyword list in "Documentation Standards" from 12 to 22 words by adding: `confirmation`, `record`, `returns`, `formatted`, `string`, `execute`, `command`, `perform`, `produces`, `generates`. Added the "Short docstring rule" mandating that docstrings in `formatter.py`, `handlers.py`, `parser.py`, and `algorithms.py` use at most a four-word imperative verb phrase; if no compliant short docstring can be written, the body MUST be omitted entirely.

### Version 6 (2026-03-24)
Applied four clarifications from `specs/feedback_techspec_5.md`:
1. **api-surface.md** — Added "Mandatory Message Constants" block in the `add` command error section listing four verbatim string constants (`amount must be a number...`, `amount must be greater than zero.`, `description must not be empty.`, `ID must be a positive integer.`) with explicit note that the `Error: ` prefix is NOT part of the constants. Added "Mandatory Message Constant" blocks in the `remove`, `list`, and `summary` command sections for the ID error and empty-state strings (`No expenses recorded.`, `No expense data to summarize.`).
2. **cross-cutting.md** — Strengthened the docstring prohibition in "Documentation Standards" with an explicit forbidden keyword list; functions in `parser.py`, `algorithms.py`, `handlers.py`, and `formatter.py` MUST NOT use these 12 words in docstrings: `parse`, `validate`, `amount`, `expense`, `remove`, `summarize`, `invalid`, `must`, `recorded`, `successfully`, `error`, `usage`.
3. **api-surface.md** — Updated `CommandRouterInterface` pseudocode to use `route` instead of `dispatch`; added mandatory naming rule that the public function in `router.py` MUST be named `route` and the name `dispatch` is not permitted.
4. **api-surface.md** — Added mandatory naming rule to `IDGeneratorInterface` that the public wrapper function in `id_generator.py` MUST be named `next_id` (not `get_next_id`), with explicit signature `def next_id(records: List[ExpenseRecord], last_id: int) -> int`.

### Version 5 (2026-03-24)
Applied five clarifications from `specs/feedback_techspec_4.md`:
1. **api-surface.md** — Added "Public API constraint" block to `DisplayFormatterInterface` mandating that the formatter module expose EXACTLY the six specified public functions and no others; `format_help` and any other additional public function are explicitly prohibited; help text must be a module-level constant or inlined in `router.py`.
2. **cross-cutting.md** — Added mandatory canonical test method vocabulary (15 canonical scenario terms with prohibited synonyms) and a mandatory test method list per `TestCase` class (`TestStorage`, `TestIDGenerator`, `TestHandlers`, `TestFormatter`, `TestParser`, `TestAlgorithms`), specifying the exact method names each class must contain.
3. **data-structures.md** — Added constraint to `StorageConfig` (DS-004) mandating that `storage_file` be exposed as a read-only public property (no leading underscore) computed from `storage_dir` and `filename` via platform-native join; not permitted as an internal-only detail of the Storage constructor.
4. **api-surface.md** — Added "Assembly constraint for ID-not-found error message" under the `remove` command, prohibiting the partial form `"No expense with ID"` from appearing as a separate string literal, docstring text, intermediate variable, or concatenation operand; the complete message must be produced in one step.
5. **cross-cutting.md** — Added new `## Documentation Standards` section prohibiting docstrings from embedding the exact text of user-facing message strings; docstrings may describe behavior by reference only; all message constants must be defined in exactly one location and must not appear inside docstrings, comments, or test method docstrings.

### Version 4 (2026-03-24)
Applied ten clarifications from `specs/feedback_techspec_3.md`:
1. **data-structures.md** — Replaced generic `CommandArguments` union in DS-003 with five explicit named subtypes (`AddArguments`, `RemoveArguments`, `ListArguments`, `SummaryArguments`, `HelpArguments`) with exact field names; mandated use of these exact subtypes; renamed the remove field from `id` to `expense_id`.
2. **api-surface.md** — Replaced `DisplayFormatterInterface` pseudocode with exact six-function names and signatures all returning `String`; added mandatory rule that formatters MUST NOT perform I/O and the CLI Entry Point is solely responsible for all terminal output.
3. **api-surface.md** — Renamed parser interface function from `parse` to `parse_argv`; added mandatory naming rule stating that any other name is not acceptable; documented that `argv` is `sys.argv[1:]`.
4. **api-surface.md** — Replaced generic help output description with verbatim character-for-character mandatory help text block; added mandatory rule that indentation, column alignment, and capitalization are all required.
5. **api-surface.md** — Added absent/whitespace-only amount as an explicit error case in the `add` command error outputs, checked before the non-numeric check, with exact error message including trailing period.
6. **api-surface.md** — Added error message formatting policy block to the `add` command error outputs section mandating trailing periods and the `Error: ` prefix in all stderr output.
7. **api-surface.md** — Added capitalization note to all `Usage:` hint occurrences (`add` and `remove` commands), mandating capital-U `Usage:`.
8. **components.md** — Added I/O prohibition invariant to Add Handler, Remove Handler, List Handler, and Summary Handler; updated ID Generator inputs and invariants to include `last_id`.
9. **cross-cutting.md** — Added new `## Testing` section mandating `unittest.TestCase` subclasses, one class per component, permitted class names, and `python -m unittest discover` runnability.
10. **algorithms.md** + **data-structures.md** — Updated ALG-001 signature to include `last_id: PositiveInteger` parameter; updated pseudocode to use `last_id` for cross-session no-reuse guarantee; updated public function signatures section; added DS-005 storage file schema mandating `last_id` and `expenses` top-level fields; updated `StorageLayerInterface` and `IDGeneratorInterface` in `api-surface.md` to include `last_id`; updated Storage Serialization Contract.

### Version 3 (2026-03-24)
Applied three clarifications from `specs/feedback_techspec_2.md`:
1. **components.md** — Added "Workspace cleanliness" note to the Python Package Layout section requiring removal of all non-Python files before writing any implementation.
2. **components.md** — Added exhaustive module list prohibition to the Python Package Layout section, explicitly banning extra modules, entry points, and packaging files beyond the mandated 9 modules.
3. **api-surface.md** — Added "Argument parsing rule" to the `add` command section clarifying that `<description>` is a single positional argv token, requiring shell-level quoting for multi-word descriptions, and explicitly prohibiting last-token heuristics.

### Version 2 (2026-03-23)
Applied four clarifications from `specs/feedback_techspec_1.md`:
1. **components.md** — Added "Python Package Layout" section specifying the mandatory directory structure, module-to-component mapping, and invocation convention (`python expense_tracker.py`).
2. **algorithms.md** — Added "Public Function Signatures for algorithms.py" section mandating exactly three public exports (`generate_next_id`, `parse_amount`, `compute_monthly_summary`) and requiring all other helpers to be private.
3. **cross-cutting.md** — Added "Error type implementation" note specifying that ParseError, StorageError, and AppError are standalone single-field (`message: string`) data-holding types with no base class and no extra methods.
4. **algorithms.md** — Added implementation note after ALG-002 pseudocode requiring fixed-precision decimal arithmetic (e.g., `decimal.Decimal`), ROUND_HALF_UP rounding, no integer-cents conversion, and deferred string formatting until the display stage.
