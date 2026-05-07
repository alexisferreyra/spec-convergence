# Algorithms

---

### ALG-001: Generate Next Unique ID
Purpose: Compute the next unique integer ID for a new expense record such that IDs are monotonically increasing and never reused, including across sessions where all expenses have been deleted.
Inputs:
- `existing_records` — a list of DS-001 ExpenseRecord values (may be empty)
- `last_id` — a PositiveInteger representing the highest ID ever assigned, loaded from the storage file (DS-005); pass 0 on the very first invocation before any ID has ever been assigned
Output: `PositiveInteger` — the next available unique ID
Complexity: O(n) time, O(1) space

```pseudocode
function generate_next_id(existing_records: List<ExpenseRecord>, last_id: PositiveInteger) -> PositiveInteger:
  if existing_records is empty:
    return last_id + 1
  current_max = maximum value of record.id FOR EACH record IN existing_records
  return max(current_max, last_id) + 1
```

Edge cases:
- Empty list with last_id = 0 (first ever expense): returns 1.
- Empty list with last_id = 5 (all expenses deleted, five previously assigned): returns 6 — previously used IDs are NOT reused.
- Non-empty list with gaps from deletions (e.g., IDs 1, 3, 5 after deletions): returns 6, not 2 — ensures no ID reuse even after removes.
- Integer overflow: not expected in practice for personal use (up to 10,000 records per NFR-004), but implementations should use a data type capable of holding at least 2^31 - 1.

**No-reuse guarantee across sessions:** The no-reuse guarantee applies across sessions. If all expenses are deleted and new ones are added in a future session, the new IDs MUST NOT be previously-used values. To guarantee this, callers MUST pass the `last_id` value loaded from the storage file (DS-005), not derive it solely from the current expense list. After assigning a new ID, the Storage Layer MUST update `last_id` to the newly assigned value before persisting.

---

### ALG-002: Parse and Validate Amount
Purpose: Convert a user-supplied string into a fixed-point two-decimal-place monetary value, rejecting invalid inputs.
Inputs: `raw_input` — a string token from the command line
Output: `FixedDecimal(2)` on success, or a `ParseError` on failure
Complexity: O(k) where k is the length of the input string

```pseudocode
function parse_amount(raw_input: String) -> Result<FixedDecimal(2), ParseError>:
  trimmed = trim_whitespace(raw_input)
  if trimmed is empty:
    return ParseError("amount is required")

  // Attempt to parse as a decimal number
  parsed = try_parse_decimal(trimmed)
  if parsed fails:
    return ParseError("amount must be a number (e.g., 9.99 or 10)")

  // Check decimal precision: reject more than 2 decimal places
  decimal_part = extract_decimal_part(trimmed)
  if length(decimal_part) > 2:
    return ParseError("amount must have at most two decimal places")

  // Round to exactly 2 decimal places for storage
  value = round_half_up(parsed, 2)

  // Validate range
  if value <= 0:
    return ParseError("amount must be greater than zero")

  return value
```

Edge cases:
- Input "10" (no decimal): valid, stored as 10.00.
- Input "10.5": valid, stored as 10.50.
- Input "10.999": rejected — more than two decimal places.
- Input "-5.00": rejected — not greater than zero.
- Input "0": rejected — must be greater than zero.
- Input "0.00": rejected — must be greater than zero.
- Input "abc": rejected — not parseable as a number.

**Mandatory separate check:** The decimal-precision check (rejecting more than 2 decimal places) is a SEPARATE validation step that MUST produce its own distinct error message `"amount must have at most two decimal places."`. This check occurs AFTER confirming the input is a parseable number and BEFORE the range check (value > 0). An input like `"9.999"` is a valid number but MUST be rejected by this step with `ParseError("amount must have at most two decimal places.")` — it MUST NOT be rejected by the numeric-format check. The string `"amount must have at most two decimal places."` is a **Mandatory Message Constant** and MUST be copied verbatim, including the trailing period.

> **Implementation note (ALG-002 and ALG-003):** All amount values must be computed using a representation that avoids floating-point precision errors. Languages that provide a native fixed-precision decimal type in their standard library SHOULD use it. Languages without a native decimal type MUST use an equivalent integer-based representation (e.g., amounts stored as integer cents, where $4.50 = 450 cents). In all cases: the JSON storage format stores amounts as decimal strings with exactly two decimal places (e.g., `"4.50"`, `"10.00"`); the display formatter produces the same two-decimal-place string form; and all intermediate summation must use the chosen fixed-precision representation throughout — never a floating-point intermediate. See `specs/tech-stack.md` for the language-specific implementation choice.

---

### ALG-003: Compute Monthly Summary
Purpose: Group a list of expense records by calendar month and year, computing the sum of amounts per group.
Inputs: `records` — a list of DS-001 ExpenseRecord values (may be empty)
Output: a list of DS-002 MonthlySummaryRecord values sorted chronologically ascending
Complexity: O(n log n) time, O(m) space where n = number of records, m = number of distinct month/year groups

```pseudocode
function compute_monthly_summary(records: List<ExpenseRecord>) -> List<MonthlySummaryRecord>:
  if records is empty:
    return empty list

  // Build a map from (year, month) to accumulated total
  totals = empty Map<(Integer, Integer[1..12]), FixedDecimal(2)>

  for each record in records:
    key = (record.date.year, record.date.month)
    if key exists in totals:
      totals[key] = totals[key] + record.amount
    else:
      totals[key] = record.amount

  // Convert map entries to MonthlySummaryRecord structs
  result = empty List<MonthlySummaryRecord>
  for each (year, month), total in totals:
    summary = MonthlySummaryRecord {
      year:        year,
      month:       month,
      month_label: month_number_to_label(month),  // e.g., 1 -> "January"
      total:       total
    }
    append summary to result

  // Sort chronologically: primary key = year ascending, secondary key = month ascending
  sort result by (summary.year, summary.month) ascending

  return result
```

Edge cases:
- Empty input: returns empty list (caller displays "no data" message).
- Single record: returns a list of one MonthlySummaryRecord.
- Multiple records in same month: total is their sum.
- Records spanning multiple years: each distinct (year, month) pair is a separate entry.
- Mathematical correctness invariant: sum of all `total` fields in result equals sum of all `record.amount` fields in input.

---

### ALG-004: Atomic File Write
Purpose: Write the serialized expense list to disk without risk of data loss or corruption if the write is interrupted.
Inputs:
- `target_path` — the canonical path of the expense storage file (from DS-004)
- `serialized_data` — the complete serialized representation of the current expense list (a byte sequence)
Output: Success signal or WriteError
Complexity: O(n) time and space, where n = size of serialized data

```pseudocode
function atomic_write(target_path: FilesystemPath, serialized_data: Bytes) -> Result<Void, WriteError>:
  // Derive a temporary file path in the same directory (same filesystem as target)
  dir = parent_directory(target_path)
  temp_path = dir + path_separator + "_expenses_tmp_" + random_suffix() + extension(target_path)

  // Write full content to the temporary file
  result = write_bytes_to_file(temp_path, serialized_data)
  if result is error:
    attempt delete_file(temp_path)  // best-effort cleanup
    return WriteError("could not write to temporary file: " + result.message)

  // Flush OS buffers to ensure bytes reach storage medium
  result = flush_and_sync(temp_path)
  if result is error:
    attempt delete_file(temp_path)
    return WriteError("could not sync temporary file: " + result.message)

  // Atomically rename temp file to target (atomic on POSIX; best-effort on Windows)
  result = rename_file(temp_path, target_path)
  if result is error:
    attempt delete_file(temp_path)
    return WriteError("could not finalize write: " + result.message)

  return Success
```

Edge cases:
- Target file does not yet exist (first write): rename from temp creates it.
- Storage directory does not yet exist: caller (Storage Layer) must create the directory before calling this function.
- Write interrupted before rename: temp file is left behind; target file is unchanged (data integrity preserved). On next startup, the temp file may be cleaned up by the Storage Layer.
- Windows rename semantics: on Windows, rename over an existing file is not guaranteed atomic at the OS level; implementations should document this limitation but still use the rename approach as it is the closest available approximation.

---

## Public Function Signatures for the Algorithms Module

The following three functions MUST be the only public module-level exports of the algorithms module:

```pseudocode
GenerateNextID(existingRecords: List<ExpenseRecord>, lastID: PositiveInteger) -> PositiveInteger
  ALG-001. Returns the next monotonically increasing integer ID that has never been assigned before.
  existingRecords: the current in-memory expense list (may be empty).
  lastID: the highest ID ever assigned, loaded from the storage file (DS-005); pass 0 if no ID has ever been assigned.

ParseAmount(rawInput: String) -> Result<FixedDecimal(2), ParseError>
  ALG-002. Returns a validated monetary amount, or ParseError on failure.

ComputeMonthlySummary(records: List<ExpenseRecord>) -> List<MonthlySummaryRecord>
  ALG-003. Returns a list of MonthlySummaryRecord sorted chronologically ascending.
  **Mandatory caller:** `SummarizeExpenses` (the Summary Handler's public function) MUST invoke `algorithms.ComputeMonthlySummary` to produce its `[]models.MonthlySummaryRecord` slice. It MUST NOT recompute monthly groupings or totals locally.
```

All other helper functions within the algorithms module (e.g., internal string-to-number conversion, month-label mapping) MUST be private (unexported/module-internal). Do not add a public month-to-name or format-amount helper function to the algorithms module's public API.

**Mandatory exhaustive whitelist — algorithms package exports:** The `algorithms` package MUST export EXACTLY AND ONLY these three identifiers: `GenerateNextID`, `ParseAmount`, `ComputeMonthlySummary`. This list is exhaustive. Every other identifier in the algorithms package — without exception and regardless of name — MUST begin with a lowercase letter. There is no exemption for any identifier whose name is not on this list. Adding any exported symbol beyond these three (regardless of its name) is a spec violation.

In particular, currency-conversion helpers such as `CentsToDisplayString`, `DecimalStringToCents`, `CentsToString`, `StringToCents`, `CentsToDecimalString`, `FormatCents`, `ParseCents`, `AmountToString`, `StringToAmount`, and any other helper function MUST be unexported (e.g., `centsToString`, `stringToCents`). The prohibition list above is illustrative, not exhaustive — the whitelist of three names is the authoritative rule.

**Mandatory — exhaustive list of permitted private (unexported) functions in the `algorithms` package:**
The algorithms package MUST contain AT MOST ONE private (unexported) function beyond the three exported ones: a month-number-to-label mapping helper (e.g., `monthLabel(m int) string` or equivalent) used by `ComputeMonthlySummary`. No other private function is permitted.

Specifically:
- `ParseAmount` MUST be implemented as a single function body using Go standard library functions directly — `strings.TrimSpace`, `strings.Contains`, `strings.Index`, `strconv.ParseFloat` or `strconv.ParseInt`, `strings.Split`. It MUST NOT delegate to private numeric-parsing helpers. The following private function names — and all functional equivalents — are explicitly prohibited: `isDigits`, `parseDigits`, `parseInt4`, `parseInt2`, `extractYearMonth`, `parseYear`, `parseMonth`, `parseTwoDigits`, and any other private function that parses or validates numeric character sequences.
- `GenerateNextID` MUST be implemented as a single function body. No private helper is permitted for this function.
- `ComputeMonthlySummary` MAY delegate to a single private month-label helper (e.g., `monthLabel(m int) string`). This is the only permitted private function in the package.

The total function count of the algorithms package MUST be 3 (exported) + at most 1 (private) = at most 4 functions.

---

## Argument Parser LOC Constraint

**Mandatory — minimal private surface for argument parsers:** The argument parser for each command (add, list, remove, summary, help, unknown) MUST NOT define more than two unexported helper functions per command. All argument validation logic (missing args, type errors, out-of-range values) MUST be handled inline within the command's parse function or within a single shared `parseArgs` helper — it MUST NOT be spread across multiple private utility functions. The total lines of code for the argument parsing layer (all command parsers combined, in all files) MUST NOT exceed 120 lines.
