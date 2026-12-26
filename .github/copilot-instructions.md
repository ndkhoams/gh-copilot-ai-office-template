# Copilot Instructions

Follow `AGENTS.md` and `core/rules/00-mandatory.md` as mandatory policy.

- Preserve the separation between template-owned files and user-owned
  state (`local/`, `.env`, `data/`, `work/`, `_ai/` — never overwrite on update).
- Never place secrets or personal data in template files; use sample IDs
  such as `LEAD-01`/`BUILD-01` and placeholders like `<TAILSCALE_IP>`.
- Validate with `python3 -m unittest discover -s tests -v` and
  `scripts/check-no-secrets.sh`; refresh manifest checksums after edits.
- Finish with a concrete review: changed files, validation evidence,
  unresolved items, and quota status.
