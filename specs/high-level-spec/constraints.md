# Constraints, Out of Scope, and Open Questions

## Constraints

1. **No network access.** The application must never initiate or receive any network connection. This is a hard constraint, not a default behavior that can be toggled.

2. **No external runtime dependencies.** The application must not require the user to install or configure any external package manager, runtime environment, or system library that is not already guaranteed to be present on a stock installation of the supported operating systems.

3. **Local data only.** All data files created by the application must be stored in a location writable by the current user on the local file system (e.g., the user's home directory or a platform-appropriate application data folder). The location must not be inside system directories requiring elevated privileges.

4. **Single-user model.** The application assumes a single user per installation. There is no concept of user accounts, roles, or shared data within the application.

5. **Monetary amounts in a single currency.** The application does not perform currency conversion or track currency type. All amounts are treated as numbers in an implicit single currency determined by the user's usage context.

6. **Implementation language: Python 3.10+, standard library only.** The application must be implemented in Python 3.10 or later, using only modules that are part of the Python standard library (i.e., no pip packages, no third-party wheels). The application is distributed as Python source files and is invoked via the `python` or `python3` interpreter that the user already has installed. The use of any compiled language (Go, Rust, C, C++, etc.) is explicitly out of scope.

---

## Out of Scope

1. **Multi-user access and authentication.** The application will not support multiple users, login credentials, password protection, or any form of access control. It is a personal, single-user tool.

2. **Budget management and alerts.** The application will not allow users to set spending budgets, configure spending limits, or receive warnings when expenses approach or exceed a threshold.

3. **Data export or import.** The application will not provide commands to export data to external formats (e.g., spreadsheets, accounting software files) or import data from external sources.

4. **Expense categorization.** The application will not support tagging, categorizing, or filtering expenses by category, tag, or merchant type. The only grouping dimension is calendar month.

5. **Editing existing expenses.** The application will not support modifying an already-recorded expense. Users who need to correct a record must remove it and add a new one.

6. **Cloud backup or synchronization.** The application will not offer any mechanism to back up data to a remote service or synchronize data across multiple devices.

7. **Date override.** Users cannot specify a custom date when adding an expense. The date is always the current local system date.

8. **List filtering.** The list command does not accept any filter arguments. It always displays all recorded expenses.

---

## Open Questions

1. **RESOLVED — Date on add:** The date is always set automatically to the current local date at the time the add command executes. No date parameter is accepted. Date override is explicitly out of scope.

2. **RESOLVED — Amount precision and formatting:** Monetary amounts use two decimal places. Input amounts with more than two decimal places are rejected. All stored and displayed amounts are formatted to exactly two decimal places with no currency symbol (e.g., `1.50`, `12.00`, `120.00`). The underlying arithmetic representation for summation is an implementation detail — the displayed result must be rounded to two decimal places using ROUND_HALF_UP semantics.

3. **RESOLVED — List filtering:** The list command always displays all expense records, unfiltered. An optional month-filter parameter is explicitly out of scope. The summary command is the correct tool for month-specific totals.
