# Tech Spec Feedback — Iteration 2

## Context

These clarifications are needed because the following convergence dimension failed:

| Dimension | Measured | Threshold | Status |
|-----------|----------|-----------|--------|
| api_surface_similarity_pct | 86.9% | 90% (minimum) | FAIL |

All structural thresholds passed (LOC 8.2%, class count 6.2%, method count 2.6%, cyclomatic complexity 5.0%). UI text similarity reached 100%. Re-entry is at `tech_spec` only — the high-level spec does not require changes.

Structural convergence achieved. Re-entering at tech spec to resolve interface divergence only.

The Jaccard similarity was 34/42 = 80.95% (pairwise-averaged to 86.9%). The 8 divergent symbols fall into three independent root causes, addressed below.

---

## Required Clarifications

### Clarification 1: Explicitly prohibit `GenerateNextID` as a name for the IDGeneratorInterface wrapper

- Affects dimension: api_surface_similarity_pct (86.9% vs 90%)
- Current spec location: `specs/tech-spec/api-surface.md` — `IDGeneratorInterface` section, Mandatory naming rule
- Observed divergence: The spec mandates the ID generator wrapper function be named `NextID`. The current prohibition list says: "The names `GetNextID`, `GenerateID`, and any other variant are not permitted." All three coders exported `GenerateNextID` — a name NOT in the prohibited list — instead of `NextID`. Coder-1 exports BOTH `NextID` (correct) and `GenerateNextID` (unspecified extra symbol). Coders 2 and 3 export ONLY `GenerateNextID` (fully non-compliant). The causal chain: the algorithms module (per `algorithms.md`) has a function called `GenerateNextID` (ALG-001 label), and coders reused that name for the `id_generator` wrapper, not understanding these are two separate functions in two separate packages.
- Required clarification: Update the **Mandatory naming rule** block in the `IDGeneratorInterface` section in `api-surface.md` to read:

  > **Mandatory naming rule:** The public function implementing this interface MUST be named `NextID`. The names `GetNextID`, `GenerateID`, `GenerateNextID`, and any other variant are not permitted.
  >
  > **Important distinction:** `GenerateNextID` is the name of the function exported by the `algorithms` package (ALG-001). The `id_generator` package wraps or delegates to it but MUST export its own function under the name `NextID`. These are two different functions in two different packages. Do NOT use `GenerateNextID` as the exported name of the `id_generator` package's public function.

- Do not change: The `GenerateNextID` function name in `algorithms.md` (ALG-001), the `algorithms` module's public API, or any other mandatory function names.

---

### Clarification 2: Mandate that the JSON serialization intermediary struct is unexported

- Affects dimension: api_surface_similarity_pct (86.9% vs 90%)
- Current spec location: `specs/tech-spec/api-surface.md` — `StorageLayerInterface` section, Mandatory naming rule for Storage schema struct; Storage Serialization Contract section
- Observed divergence: The spec mandated the JSON struct be named `StorageFile` to prevent `StorageFileSchema`. However, it did not specify whether this struct should be exported or unexported. Two approaches diverged:
  - Coders 1 and 2: defined `MarshalJSON`/`UnmarshalJSON` methods on `ExpenseRecord` directly, producing two additional exported method symbols in the models package.
  - Coder 3: used a separate `StorageRecord` intermediary struct (exported), contributing one extra symbol.
  Three symbols differ: `MarshalJSON`, `UnmarshalJSON`, `StorageRecord`.
- Required clarification: Make two changes in `api-surface.md`:

  1. Update the **Mandatory naming rule — Storage schema struct** block to read:

     > **Mandatory naming rule — Storage schema struct:** The struct used to serialize and deserialize the top-level storage file (the struct whose fields map to `last_id` and `expenses` as defined in DS-005) MUST be named `storageFile` (lowercase first letter — unexported). It MUST reside in the storage package and MUST NOT be exported. The names `StorageFile`, `storageRecord`, `StorageRecord`, `StorageFileSchema`, `StorageData`, `StorageJSON`, and any other variant (capitalized or not) are explicitly prohibited.

  2. Add the following rule to the **Storage Serialization Contract** section:

     > **Mandatory JSON encoding rule:** The `ExpenseRecord` type (defined in the models package) MUST NOT implement `json.Marshaler` or `json.Unmarshaler`. That is, methods named `MarshalJSON` or `UnmarshalJSON` MUST NOT appear on `ExpenseRecord`. The Storage Layer MUST use an unexported intermediary struct (`storageFile` for the top-level object; an unexported record struct for individual expense entries) when encoding and decoding JSON. No JSON-intermediary type may be exported from the storage package.

- Do not change: The field names within the storage struct (`last_id`, `expenses`) as defined in DS-005. The `Load()` and `Save()` method signatures and their behavior are unchanged.

---

### Clarification 3: Reinforce conversion-helpers prohibition with explicit forbidden names

- Affects dimension: api_surface_similarity_pct (86.9% vs 90%)
- Current spec location: `specs/tech-spec/algorithms.md` — Public Function Signatures for the Algorithms Module section
- Observed divergence: Despite the existing rule mandating unexported helpers, coder-3 exported `CentsToString` and `StringToCents`. The causal chain: the existing rule says "functions that convert between `int64` cents and decimal string form...MUST NOT be exported" but does not name the prohibited capitalized forms, allowing coders to believe their specific naming was exempt.
- Required clarification: Append the following to the **Mandatory rule — conversion helpers are unexported** block in `algorithms.md`:

  > Explicitly prohibited exported names include (but are not limited to): `CentsToString`, `StringToCents`, `CentsToDecimalString`, `DecimalStringToCents`, `FormatCents`, `ParseCents`, `AmountToString`, `StringToAmount`. If your implementation uses any of these names, it MUST begin with a lowercase letter (e.g., `centsToString`, `stringToCents`). The only exported identifiers in the algorithms package are `GenerateNextID`, `ParseAmount`, and `ComputeMonthlySummary`. Every other identifier in the algorithms package MUST begin with a lowercase letter.

- Do not change: The three public algorithm function names or their signatures.

---

### Clarification 4: Explicitly prohibit `HelpText` (and variants) from the formatter module

- Affects dimension: api_surface_similarity_pct (86.9% vs 90%)
- Current spec location: `specs/tech-spec/api-surface.md` — `DisplayFormatterInterface` section, Public API constraint
- Observed divergence: Coder-3 added an exported `HelpText` function to the formatter module. The spec already says "Additional public functions (e.g., `FormatHelp`) are NOT permitted" — but coder-3 used the name `HelpText` (not `FormatHelp`), treating the listed example as the only prohibited name.
- Required clarification: Replace the sentence in the Public API constraint block:

  > Additional public functions (e.g., `FormatHelp`) are NOT permitted.

  With:

  > Additional public functions are NOT permitted under any name. Explicitly prohibited: `FormatHelp`, `HelpText`, `GetHelpText`, `PrintHelp`, `HelpString`, and any other public function not in the six listed above. The help output string MUST be defined as an unexported module-level constant or inlined directly in the router module. It MUST NOT be a public function, method, or variable in the formatter module.

- Do not change: The six mandatory formatter function names (`FormatExpenseList`, `FormatMonthlySummary`, `FormatAddSuccess`, `FormatRemoveSuccess`, `FormatError`, `FormatEmpty`) or their signatures or behavior.
