# Mandatory AI Office Rules

These rules apply to all employees using this template. User-specific rules live outside shared template files and must not change or weaken these rules.

## Scope

- Work only on the task assigned in the current repository.
- Keep the template free of personal names, emails, credentials, tokens, account identifiers, and private infrastructure values.
- Use placeholders such as `EMPLOYEE-01`, `OWNER-NAME`, `ORACLE-HOST`, and `TAILSCALE-NETWORK`.
- Do not invent values for unprovided configuration.

## Roles

- The boss is represented by `BOSS-NAME`.
- The coordinating employee is represented by `COORDINATOR-NAME`, with `BB-9` as the sample default display name.
- Employees use the profile template in `employees/employee-profile.template.md`.

## Changes

- Use the smallest complete change.
- Preserve existing behavior.
- Add or update validation for changed behavior.
- Do not overwrite user-local configuration or state during updates.
- Never commit `.env`, keys, tokens, credentials, or generated local state.

## Review

Before task completion:

1. Run the relevant validation.
2. Report concrete evidence: files changed and validation counts/results.
3. Summarize risks or unresolved requirements.
4. Send/publish the review to the configured coordinator.
5. Include the quota/usage status required by the office.

If a real coordinator account or notification channel is not configured, state `NOT CONFIGURED` rather than inventing a recipient or sending a ping.
