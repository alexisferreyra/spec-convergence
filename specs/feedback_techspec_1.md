# Tech Spec Feedback — Iteration 1

## Context

These clarifications are needed because the following convergence dimensions failed:

| Dimension | Measured | Threshold | Status |
|-----------|----------|-----------|--------|
| api_surface_similarity_pct | 69.7% | 90% (minimum) | FAIL |
| ui_text_similarity_pct | 97.3% | 100% (minimum) | FAIL |

All structural thresholds passed (LOC 0.7%, class count 10.5%, method count 9.5%, cyclomatic complexity 14.1%). Re-entry is at `tech_spec` only — the high-level spec does not require changes.

---

## Required Clarifications

### Clarification 1: Mandate exact constructor names for the Storage component

- Affects dimension: api_surface_similarity_pct (69.7% vs 90%)
- Current spec location: `specs/tech-spec/api-surface.md` — `StorageLayerInterface` section
- Observed divergence: Three coders used entirely different constructor naming schemes:
  - Coder-1: `New()` (default path) and `NewWithPath(path string)`
  - Coder-2: `NewStorage()` and `NewStorageConfig()`
  - Coder-3: `NewFileStorage()` and `NewFileStorageAt(path)`
- Required clarification: Add the following **Mandatory naming rule** block immediately after the `StorageLayerInterface` pseudocode in `api-surface.md`:

  > **Mandatory naming rule — Storage constructors:** The public constructor that creates a Storage instance using the default path MUST be named `NewStorage()`. The public constructor that accepts an explicit file path MUST be named `NewStorageAt(path string)`. No other constructor names are acceptable. The names `New`, `NewWithPath`, `NewStorageConfig`, `NewFileStorage`, `NewFileStorageAt`, and any other variant are explicitly prohibited.

- Do not change: The `Load()` and `Save()` method names and signatures, the `StorageLayerInterface` pseudocode body, the atomic write requirement, or the storage serialization contract.

---

### Clarification 2: Mandate the name `StorageFile` for the on-disk JSON schema struct

- Affects dimension: api_surface_similarity_pct (69.7% vs 90%)
- Current spec location: `specs/tech-spec/api-surface.md` — `StorageLayerInterface` section; `specs/tech-spec/data-structures.md` — DS-005
- Observed divergence: Coder-1 and Coder-3 named the on-disk JSON struct `StorageFile`; Coder-2 named it `StorageFileSchema`.
- Required clarification: Add the following **Mandatory naming rule** block to the `StorageLayerInterface` section in `api-surface.md`, immediately after the Storage constructor naming rule added by Clarification 1:

  > **Mandatory naming rule — Storage schema struct:** The Go struct used to serialize and deserialize the top-level storage file (the struct whose fields map to `last_id` and `expenses` as defined in DS-005) MUST be named `StorageFile`. The names `StorageFileSchema`, `StorageData`, `StorageJSON`, and any other variant are explicitly prohibited.

- Do not change: The field names (`last_id`, `expenses`) defined in DS-005, or any other data structure definitions.

---

### Clarification 3: Declare amount conversion helpers as package-internal (unexported)

- Affects dimension: api_surface_similarity_pct (69.7% vs 90%)
- Current spec location: `specs/tech-spec/algorithms.md` — "Public Function Signatures for the Algorithms Module" section; `specs/tech-spec/tech-stack.md` — Section 3 (Monetary Amount Handling)
- Observed divergence:
  - Coder-1 exported `CentsToString`
  - Coder-2 exported both `CentsToDecimalString` and `DecimalStringToCents`
  - Coder-3 exported neither
- Required clarification: Add the following sentence at the end of the "Public Function Signatures for the Algorithms Module" section in `algorithms.md`:

  > **Mandatory rule — conversion helpers are unexported:** The helper functions that convert between `int64` cents and decimal string form (e.g., a cents-to-string converter and a string-to-cents converter) are package-internal implementation details and MUST NOT be exported. These functions MUST begin with a lowercase letter. The only exported symbols of the algorithms module are `GenerateNextID`, `ParseAmount`, and `ComputeMonthlySummary`. Any function whose name begins with an uppercase letter that is not one of these three is a spec violation.

- Do not change: The three public algorithm function names (`GenerateNextID`, `ParseAmount`, `ComputeMonthlySummary`) or their signatures.

---

### Clarification 4: Prohibit exporting Go interface types or constructors not explicitly named in the spec

- Affects dimension: api_surface_similarity_pct (69.7% vs 90%)
- Current spec location: `specs/tech-spec/components.md` — Implementation Layout section; `specs/tech-spec/api-surface.md` — all interface sections
- Observed divergence: Coder-3 exported 4 Go `interface` types (`ArgumentParser`, `CommandRouter`, `FileStorage`, `IDGenerator`) and 9 constructors not mentioned anywhere in the spec (`NewArgumentParser`, `NewCommandRouter`, `NewFileStorage`, `NewFileStorageAt`, `NewIDGenerator`, and others). Coders 1 and 2 used concrete struct types and did not export Go `interface` types.
- Required clarification: Add the following prohibition block to the "Implementation Layout" section in `components.md`, immediately after the "One module per component" rule:

  > **Mandatory rule — no unspecified exported interface types or constructors:** Implementations MUST NOT export Go `interface` types that are not explicitly named in `api-surface.md`. The internal interface definitions in `api-surface.md` describe component contracts for documentation purposes only; they do NOT prescribe that Go `interface` type declarations must be exported from their packages. Concrete struct types are the required implementation choice for all components. Go `interface` types (such as `ArgumentParser`, `CommandRouter`, `FileStorage`, `IDGenerator`) MUST NOT be exported from any package unless this spec explicitly names them as exported types. Any constructor function not listed in the mandatory naming rules of `api-surface.md` MUST NOT be exported.

- Do not change: The six `DisplayFormatterInterface` function names, the `StorageLayerInterface` `Load`/`Save` method names, or any of the mandatory handler/router/parser function names.

---

### Clarification 5: Prohibit exporting a `RouteResult` or equivalent wrapper type from the router

- Affects dimension: api_surface_similarity_pct (69.7% vs 90%)
- Current spec location: `specs/tech-spec/api-surface.md` — `CommandRouterInterface` section
- Observed divergence: Coder-1 exported a `RouteResult` type. Coders 2 and 3 did not. The spec does not name this type anywhere.
- Required clarification: Add the following sentence to the `CommandRouterInterface` mandatory naming rule block in `api-surface.md`:

  > **Mandatory rule — no RouteResult type:** The `Route` function MUST follow the Go idiomatic error-return pattern and return only `error`. No wrapper type named `RouteResult`, `RoutingResult`, `CommandResult`, or any similar name is defined or permitted as an exported type. If a result wrapper is needed internally, it MUST be unexported (lowercase first letter).

- Do not change: The function name `Route` or the mandatory prohibition on the name `Dispatch`.

---

### Clarification 6: Require a distinct validation step and error message for amounts with more than two decimal places

- Affects dimension: ui_text_similarity_pct (97.3% vs 100%)
- Current spec location: `specs/tech-spec/algorithms.md` — ALG-002 pseudocode ("Check decimal precision" step); `specs/tech-spec/api-surface.md` — Command: add, Error outputs section and Mandatory Message Constants block
- Observed divergence: Coders 1 and 2 produced `"Error: amount must have at most two decimal places."` as a distinct error output for inputs like `9.999`. Coder-3 did not produce this message — they treated it as subsumed by the `"must be a number"` check, stating (in their ambiguity notes) that over-precision was covered by the numeric-format validation.
- Required clarification:

  **In `api-surface.md`**, add the following entry to the Command: add Error outputs list, between the "Non-numeric amount" entry and the end of the list:

  > - Amount with more than two decimal places (checked AFTER confirming the input is a parseable number, BEFORE the range check): `Error: amount must have at most two decimal places.`

  Also add the following string to the **Mandatory Message Constants — `add` command** block:

  > ```
  > "amount must have at most two decimal places."
  > ```

  **In `algorithms.md`**, add the following note immediately after the "Check decimal precision" pseudocode step in ALG-002:

  > **Mandatory separate check:** The decimal-precision check (rejecting more than 2 decimal places) is a SEPARATE validation step that MUST produce its own distinct error message `"amount must have at most two decimal places."`. This check occurs AFTER confirming the input is a parseable number and BEFORE the range check (value > 0). An input like `"9.999"` is a valid number but MUST be rejected by this step with `ParseError("amount must have at most two decimal places.")` — it MUST NOT be rejected by the numeric-format check with the generic `"amount must be a number"` message. The string `"amount must have at most two decimal places."` is a **Mandatory Message Constant** and MUST be copied verbatim, including the trailing period.

- Do not change: The order of the other three validation checks (empty check, numeric check, range check), or any other error message wording.
