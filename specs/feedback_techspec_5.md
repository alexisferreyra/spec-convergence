# Tech Spec Feedback — Iteration 5

Generated: 2026-03-28T12:00:00Z
Re-entry stage: tech_spec
Failing dimension: loc_divergence_pct (45.3% measured, ~33.7% true source divergence; threshold ≤15%)

---

## Summary

All dimensions passed except `loc_divergence_pct`. All structural, behavioral, API surface, and UI text dimensions are within threshold. The LOC divergence is caused entirely by four tech-spec ambiguities that led coder-1 to write materially more code than coders 2 and 3. The high-level spec (functional requirements, actors, NFRs) does not need to change. Re-entering at tech_spec only.

The Tech Spec Agent must apply the four clarifications below to `specs/tech-spec/api-surface.md` and `specs/tech-spec/components.md`.

---

## Clarification 1 — Route function signature: single io.Writer only (CRITICAL)

**Affects dimension:** `loc_divergence_pct`
**File to update:** `specs/tech-spec/api-surface.md`
**Section:** CommandRouterInterface

**Root cause:** Coder-1 implemented `Route` with two `io.Writer` parameters (`w io.Writer, errW io.Writer`) — one for stdout and one for stderr. Coders 2 and 3 used a single `io.Writer`. This structural difference propagated into handlers, tests, and the CLI entry point, causing approximately 50–70 extra lines in coder-1.

**Required fix:** Clarify in the `CommandRouterInterface` section that the `Route` function MUST accept EXACTLY ONE `io.Writer` parameter. Its Go signature is:

```go
func Route(cmd models.ParsedCommand, store *storage.Storage, w io.Writer) error
```

There is no second `errWriter` parameter. Error messages are written to the same `w io.Writer` that receives success output. The router calls `formatter.FormatError(msg)` and writes the result to `w` when a handler returns an error. The CLI entry point passes `os.Stdout` as `w`; it does NOT pass `os.Stderr` as a second writer to `Route`.

Remove or update any language in `api-surface.md` or `components.md` that could be read as implying a dual-writer pattern. The single `io.Writer` on each handler (and on `Route`) is the only output channel from the routing layer.

---

## Clarification 2 — StorageConfig MUST NOT be exported (IMPORTANT)

**Affects dimension:** `loc_divergence_pct`
**File to update:** `specs/tech-spec/api-surface.md`, `specs/tech-spec/components.md`
**Section:** StorageLayerInterface, Storage Layer component

**Root cause:** Coder-1 exported a `StorageConfig` type from the storage package. Coders 2 and 3 kept storage configuration internal. The inconsistency caused divergent class counts and added approximately 20 lines in coder-1.

**Required fix:** Add an explicit prohibition to the `StorageLayerInterface` section of `api-surface.md`: the storage package MUST NOT export any type named `StorageConfig` (or any other configuration struct). Storage path configuration is an internal implementation detail. The only exported types from the storage package are `Storage` (struct) and `StorageError` (struct), as already mandated. Any configuration data needed to construct a `Storage` instance is passed as primitive parameters to `NewStorage()` and `NewStorageAt(path string)` — not via an exported config struct.

---

## Clarification 3 — CommandArguments base type MUST NOT be exported (IMPORTANT)

**Affects dimension:** `loc_divergence_pct`
**File to update:** `specs/tech-spec/api-surface.md`
**Section:** Models package exports

**Root cause:** Coder-1 exported a `CommandArguments` umbrella type (an interface or base struct) from the models package. Coders 2 and 3 did not. This extra export added to coder-1's class and method count.

**Required fix:** Add an explicit prohibition to `api-surface.md`: the models package MUST NOT export any type named `CommandArguments` (or any other umbrella, union, or base type that groups the five per-command argument structs). The only exported argument types from the models package are the five concrete per-command structs: `AddArguments`, `RemoveArguments`, `ListArguments`, `SummaryArguments`, and `HelpArguments`. No base interface, embedded struct, or union type encompassing these five is permitted as an exported type.

---

## Clarification 4 — No convenience Route wrapper shall be exported (IMPORTANT)

**Affects dimension:** `loc_divergence_pct`, `api_surface_similarity_pct`
**File to update:** `specs/tech-spec/api-surface.md`
**Section:** CommandRouterInterface

**Root cause:** Coder-2 added `RouteWithDefaults` and coder-3 added `RouteDefault` — independently invented convenience wrappers around `Route` that are not in the spec. They chose different names, causing an API surface split. Coder-1 correctly did not add any such wrapper.

**Required fix:** Add the following prohibition to the `CommandRouterInterface` section of `api-surface.md`: the router package MUST export EXACTLY ONE public function: `Route`. No convenience wrapper function that supplies default writers (such as `RouteDefault`, `RouteWithDefaults`, `RouteToStdout`, or any other variant) shall be exported from the router package or from any other package. `Route` is the sole exported entry point of the router package. The CLI entry point calls `Route` directly, passing `os.Stdout` as the writer.

---

## Summary of Required Tech Spec Changes

| Clarification | File(s) to update | Root cause addressed |
|---|---|---|
| 1 — Route single io.Writer | `api-surface.md` (CommandRouterInterface) | Eliminates dual-writer pattern (~50–70 extra lines in coder-1) |
| 2 — StorageConfig unexported | `api-surface.md`, `components.md` | Eliminates extra exported type (~20 extra lines in coder-1) |
| 3 — CommandArguments unexported | `api-surface.md` | Eliminates umbrella type export in coder-1 |
| 4 — No Route wrapper | `api-surface.md` (CommandRouterInterface) | Eliminates RouteDefault/RouteWithDefaults split between coders 2 and 3 |

These four clarifications address all identified root causes of the LOC divergence. No changes to the high-level spec are needed.
