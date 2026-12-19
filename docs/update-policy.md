# Template Update Policy

## Ownership

There are two categories of data:

1. **Shared template**: universal files maintained in the repository.
2. **User local**: configuration and state owned by a specific office instance.

Shared template files may be updated. User-local files must not be overwritten.

## Protected paths

Updates must preserve or exclude:

- `config/user.local.yml`
- `.env` and `.env.*`
- `user/`
- `employees/active/`
- `secrets/`
- `credentials/`
- `state/`

## Applying an upstream update

1. Commit or back up user-local state.
2. Fetch the template update.
3. Review shared-file changes before applying them.
4. Merge only shared template changes.
5. Restore or merge user-local configuration afterward.
6. Run `./scripts/validate-template.sh`.

## Rule precedence

Mandatory shared rules in `AGENTS.md` and `.github/copilot-instructions.md` apply to all office instances. User-local rules may add preferences but may not weaken, replace, or contradict mandatory template rules.
