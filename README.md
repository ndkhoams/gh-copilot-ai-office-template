# AI Office GitHub Template

A universal, reusable template for teams that operate an AI employee office. It is infrastructure-agnostic, contains no personal data, and keeps user-specific rules isolated from template updates.

## Purpose

- Start a new AI office with one repository.
- Keep employee names and identities as placeholders.
- Separate mandatory template rules from user-owned overrides.
- Support Oracle host and Tailscale network setup.
- Leave credentials, tokens, keys, and accounts empty until setup.
- Keep future template updates safe for existing installations.

## Quick start

1. Use this repository as a GitHub Template or copy its contents.
2. Run `./scripts/bootstrap.sh`.
3. Copy `config/user.example.yml` to `config/user.local.yml`.
4. Fill only user-owned values in `config/user.local.yml`.
5. Review `config/office.template.yml` and do not add secrets there.
6. Read `docs/setup.md` and configure the Oracle host and Tailscale network.
7. Run `./scripts/validate-template.sh`.

## Repository layout

- `AGENTS.md` - mandatory shared office rules.
- `.github/copilot-instructions.md` - baseline repository instructions for Copilot.
- `config/office.template.yml` - universal, non-secret template configuration.
- `config/user.example.yml` - example local user configuration.
- `employees/employee-profile.template.md` - example employee identity.
- `docs/update-policy.md` - merge and upgrade rules.
- `docs/setup.md` - first-time setup.
- `docs/review-and-quota.md` - review and quota reporting rules.
- `scripts/bootstrap.sh` - initialize a local office checkout.
- `scripts/validate-template.sh` - validate required files and placeholder-safe content.

## Non-negotiable separation

Template updates may modify shared files, but must not overwrite:

- `config/user.local.yml`
- `.env*`
- `user/`
- `employees/active/`
- `secrets/`
- `state/`

See `docs/update-policy.md` before merging upstream changes.

## Status

The template is ready for local setup. Accounts, API keys, tokens, Oracle host values, Tailscale values, and employee assignments are intentionally blank.
