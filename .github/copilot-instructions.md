# Copilot Instructions

Follow `AGENTS.md` as mandatory repository policy.

- Preserve the separation between shared template rules and user local configuration.
- Never place secrets or personal data in template files.
- Treat `config/user.local.yml` and `employees/active/` as user-owned state.
- Validate changes with `./scripts/validate-template.sh`.
- Use `EMPLOYEE-01`, `BOSS-NAME`, `COORDINATOR-NAME`, `ORACLE-HOST`, and `TAILSCALE-NETWORK` placeholders.
- Finish with a concrete review: changed files, validation evidence, unresolved items, and quota status.
