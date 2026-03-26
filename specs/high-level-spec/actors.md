# Actors and Roles

### Actor: User
- Description: An individual person managing their own personal expenses. The user interacts with the application exclusively through the command line. No registration, authentication, or account creation is required; the application assumes a single user per installation.
- Primary responsibilities:
  - Adding new expense records.
  - Reviewing existing expense records.
  - Removing expense records that were entered in error or are no longer needed.
  - Requesting summarized views of spending grouped by calendar month.
- Permissions:
  - Full read and write access to all expense records stored on their machine.
  - No multi-user access or permission levels exist — whoever runs the application controls all its data.
