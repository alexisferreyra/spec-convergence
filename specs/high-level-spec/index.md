# High-Level Specification: Personal Expense Tracker CLI
Version: 2
Last Updated: 2026-03-23

## Purpose and Scope
A command-line application that allows individual users to record, review, and summarize their personal expenses. The application runs entirely on the user's local machine with no network connectivity required and no dependency on any external service or runtime beyond what is bundled with the application itself.

## Actors Summary
- User — The individual operating the CLI to manage their personal expense records.

→ Full actor definitions: see `actors.md`

## Functional Requirements Summary
- FR-001 — Add Expense — Must Have
- FR-002 — List Expenses — Must Have
- FR-003 — Remove Expense — Must Have
- FR-004 — Summarize Expenses by Month — Must Have
- FR-005 — Persistent Local Storage — Must Have
- FR-006 — Unique Expense Identification — Must Have

→ Full requirements with acceptance criteria: see `functional-requirements.md`

## Non-Functional Requirements Summary
- NFR-001 — Portability — Compatibility
- NFR-002 — Standalone Operation — Dependency
- NFR-003 — Data Locality — Privacy
- NFR-004 — Command Response Time — Performance
- NFR-005 — Data Durability — Reliability
- NFR-006 — Usability — Usability

→ Full requirements: see `non-functional-requirements.md`

## Constraints Summary
- The application must run without any network access.
- The application must not depend on any external package, library, or runtime not bundled within it.
- All user data must remain on the local file system of the machine running the application.
- The application must operate on any mainstream operating system without modification.
- The application must use only its language's standard library — no third-party packages permitted.

→ Full details including Out of Scope and Open Questions: see `constraints.md`

## Changelog

### Version 2 (2026-03-23)

Changes applied per `specs/feedback_highlevel_1.md`:

- **`constraints.md`** — Added Constraint 6: implementation language mandated as Python 3.10+, standard library only. Resolved all three Open Questions (date handling, amount precision, list filtering) and added corresponding Out of Scope entries (items 7 and 8).
- **`non-functional-requirements.md`** — Updated NFR-002 Measurable Target to reflect Python 3 script distribution model.
- **`index.md`** — Added implementation language constraint to Constraints Summary. Incremented version to 2.
