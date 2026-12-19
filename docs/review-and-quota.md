# Review and Quota

## Required review

Every task must include a completion review containing:

- Summary of work
- Changed file names
- Validation command and result
- Unresolved or blocked items
- Quota/usage status

## Coordinator ping

The template uses `BB-9` as the sample coordinator name. A real notification requires a configured coordinator handle and approved integration.

Before the final review, set `coordinator_handle` in `config/user.local.yml`.

If no handle or notification channel is configured, report:

```text
Coordinator ping: NOT CONFIGURED
```

Do not invent an account or claim that a ping was sent.

## Quota report

Report quota as measured, for example:

```text
Quota: 12/100
```

If quota cannot be measured, report:

```text
Quota: NOT AVAILABLE
```

Do not infer or fabricate quota numbers.
