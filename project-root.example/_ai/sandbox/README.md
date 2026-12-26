# Bounded sandbox

Use this directory only for temporary/intermediate outputs. Set positive
`max_age_days` and `max_items` in `retention.json` before enabling automated
cleanup. If either is unset, cleanup stays disabled.

Cleanup must remain inside this directory, preserve anything referenced by
`MANIFEST.json`, an active task or a release, and produce a cleanup log. Never
use a broad recursive delete against the project root.
