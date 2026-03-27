# Non-Functional Requirements

---

### NFR-001: Portability
- Category: Compatibility
- Requirement: The application must run without modification on any mainstream desktop or server operating system, including but not limited to Windows, macOS, and Linux distributions.
- Measurable Target: The application produces identical functional behavior on Windows 10+, macOS 12+, and any Linux distribution with a mainstream kernel (5.x+). File path handling and data storage must not rely on OS-specific conventions that would break on other platforms.
- Rationale: Users may work on different machines or operating systems and expect the tool to behave consistently.

---

### NFR-002: Standalone Operation
- Category: Dependency
- Requirement: The application must execute without requiring the user to install any external package, library, runtime, or tool beyond what is delivered as part of the application itself.
- Measurable Target: The application requires only its language runtime (or is fully self-contained if compiled). No additional packages, libraries, or installation steps beyond the base runtime are required to run the application.
- Rationale: The portability and ease-of-use goals require that the application not impose setup burdens on the user.

---

### NFR-003: Data Locality
- Category: Privacy
- Requirement: All expense data must be stored exclusively on the local file system of the machine running the application. No data may be transmitted over any network connection, synchronized to any remote service, or made accessible to any process other than the application itself.
- Measurable Target: Monitoring network traffic while using the application must show zero outbound or inbound connections. All data files must reside under a user-writable directory on the local file system.
- Rationale: Personal financial data is sensitive. Users must have full control and ownership of their data.

---

### NFR-004: Command Response Time
- Category: Performance
- Requirement: Every command (add, list, remove, summary) must complete and return control to the shell within an acceptable time for an interactive CLI tool, even when a significant number of expense records have accumulated.
- Measurable Target: All commands complete in under 500 milliseconds for a dataset of up to 10,000 expense records on a standard consumer laptop (manufactured within the last 5 years).
- Rationale: Slow response on a simple local data tool degrades user experience and discourages adoption.

---

### NFR-005: Data Durability
- Category: Reliability
- Requirement: The data storage mechanism must ensure that a successfully completed add or remove operation is not silently lost due to application crash, power interruption, or abnormal termination.
- Measurable Target: If the application returns a success confirmation to the user for an add or remove command, that change must be present in the data store upon the next launch in at least 99.9% of cases under normal operating conditions (i.e., excluding hardware failure).
- Rationale: Users trust the application to reliably retain their records. Losing financial data destroys that trust.

---

### NFR-006: Usability
- Category: Usability
- Requirement: The application must provide clear, human-readable feedback for every command outcome — both success and failure. Error messages must describe what went wrong and, where applicable, how to correct the invocation.
- Measurable Target: A user with no prior experience with the tool can successfully add, list, remove, and summarize expenses within 5 minutes using only the help output produced by the application itself, without consulting external documentation.
- Rationale: A CLI tool is only useful if its interface is discoverable and its error messages are actionable.
