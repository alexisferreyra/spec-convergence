MANDATORY: Go (standard library only)

This system MUST be implemented in Go. No third-party packages are permitted. The `go.mod` file MUST contain zero `require` entries. The minimum Go version is 1.21.

---

## 1. Standard Library Usage

Use only the Go standard library. Relevant packages for this system:

- `encoding/json` — JSON serialization/deserialization
- `os` — file system operations, environment variables, process exit
- `path/filepath` — platform-native path construction
- `fmt` — string formatting
- `strconv` — string-to-number conversions
- `strings` — string manipulation
- `sort` — sorting slices
- `time` — date and time operations
- `io` — I/O abstractions
- `testing` — unit tests

---

## 2. Data Type Guidelines

| Abstract type (tech spec) | Recommended Go type |
|---------------------------|---------------------|
| `PositiveInteger` (IDs)   | `int64` |
| `FixedDecimal(2)` (amounts) | `int64` cents — avoids floating-point precision errors |
| `CalendarDate`            | `string` in ISO-8601 (YYYY-MM-DD) format |
| `NonEmptyString`          | `string` (validate before use) |
| `FilesystemPath`          | `string` |
| `List<T>`                 | `[]T` slice |
| `Result<V, E>`            | `(V, error)` idiomatic Go pair |

---

## 3. Monetary Amount Handling

Monetary amounts MUST be stored and computed as **`int64` cents** to avoid floating-point precision errors.

- Example: $4.50 → `int64(450)`
- Example: $10.00 → `int64(1000)`
- JSON persistence stores amounts as decimal strings (e.g., `"4.50"`, `"10.00"`) — not raw integers
- Convert between `int64` cents and decimal strings at the storage boundary (on load and save)
- Display format: `fmt.Sprintf("%d.%02d", cents/100, cents%100)`

---

## 4. Go Idioms and Best Practices

- Use idiomatic error handling: return `(value, error)` tuples; do not use panics for expected errors
- Prefer `io.Writer` parameters over writing directly to `os.Stdout` to enable testability
- Call `os.Exit` only in `main`; propagate errors via return values in all other code
- Define custom error types (structs implementing the `error` interface) for categories that callers need to distinguish
- Use atomic file writes (write to a temp file, then rename) when persisting data to avoid corruption on crash
- Exported symbols must have Go doc comments
- Organize code into packages that reflect the component boundaries defined in `components.md`
- Package names should be short, lowercase, and descriptive of their single responsibility

---

## 5. Testing Guidelines

- Place test files alongside the code they test (use `package xxx_test` external test style or same-package style as appropriate)
- Run all tests with: `go test ./...`
- Use table-driven tests for functions with multiple input/output cases
- Prefer testing behavior over implementation details
- Test each component in isolation where possible; avoid dependencies between test packages
