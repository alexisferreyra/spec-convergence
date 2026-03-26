# Functional Requirements

Each requirement must be independently testable.

---

### FR-001: Add Expense
- Description: The user can record a new expense by providing a description and a monetary amount. The system assigns a unique identifier to each expense and records the date the expense was added.
- Trigger: The user invokes the add command with at minimum a description and an amount.
- Actors involved: User
- Acceptance Criteria:
  - [ ] After a successful add command, the new expense appears in the expense list with the description, amount, date, and a unique ID.
  - [ ] If the amount provided is zero or negative, the system rejects the entry and displays a clear error message without recording anything.
  - [ ] If either the description or the amount is omitted, the system rejects the command and displays a usage hint.
  - [ ] The date recorded is the calendar date on which the add command was executed (local system date).
- Priority: Must Have

---

### FR-002: List Expenses
- Description: The user can view all recorded expenses. Each expense is displayed with its unique ID, description, amount, and date.
- Trigger: The user invokes the list command.
- Actors involved: User
- Acceptance Criteria:
  - [ ] All expenses are displayed, one per line (or one per clearly delimited row), each showing: unique ID, date, description, and amount.
  - [ ] When no expenses have been recorded, the system displays a message indicating the list is empty rather than producing an error or blank output.
  - [ ] The list output is consistent: the same set of records always produces the same display order.
- Priority: Must Have

---

### FR-003: Remove Expense
- Description: The user can permanently delete a single expense record by specifying its unique ID.
- Trigger: The user invokes the remove command with a valid expense ID.
- Actors involved: User
- Acceptance Criteria:
  - [ ] After a successful remove command, the deleted expense no longer appears in the expense list.
  - [ ] If the provided ID does not match any existing expense, the system displays a clear error message and makes no change to stored data.
  - [ ] A removed expense's ID is never reused for a new expense in the same installation.
  - [ ] The remove operation affects exactly one expense record — no other records are modified or deleted.
- Priority: Must Have

---

### FR-004: Summarize Expenses by Month
- Description: The user can request a summary of their spending grouped by calendar month and year. Each group shows the total amount spent within that month.
- Trigger: The user invokes the summary command.
- Actors involved: User
- Acceptance Criteria:
  - [ ] The output lists every calendar month for which at least one expense exists, alongside the sum of all expense amounts for that month.
  - [ ] Each month is identified by both its name (or abbreviation) and its four-digit year to avoid ambiguity across multiple years.
  - [ ] The totals are mathematically correct: the sum of all monthly totals equals the sum of all individual expense amounts.
  - [ ] When no expenses have been recorded, the system displays a message indicating there is no data to summarize rather than producing an error.
- Priority: Must Have

---

### FR-005: Persistent Local Storage
- Description: All expense records are saved to the user's local file system automatically after every add or remove operation, without the user having to issue an explicit save command.
- Trigger: Any successful add or remove operation.
- Actors involved: User
- Acceptance Criteria:
  - [ ] After the application exits normally, re-launching it and listing expenses shows the same records that existed before the exit.
  - [ ] If the user adds an expense, closes the application, and reopens it, the added expense is present.
  - [ ] If the user removes an expense, closes the application, and reopens it, the removed expense is absent.
- Priority: Must Have

---

### FR-006: Unique Expense Identification
- Description: Every expense record is assigned a unique, stable identifier at creation time. This identifier is used to reference the expense in remove operations and is always visible in list output.
- Trigger: A new expense is successfully added.
- Actors involved: User
- Acceptance Criteria:
  - [ ] No two expense records ever share the same identifier within a single installation, even across separate sessions.
  - [ ] The identifier format is human-readable enough to be typed without error (e.g., a short integer or similarly compact value).
  - [ ] The identifier displayed in the list output can be used directly in the remove command without any transformation.
- Priority: Must Have
