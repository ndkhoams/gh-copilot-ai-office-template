#!/usr/bin/env sh
set -eu

required_files="
README.md
AGENTS.md
.github/copilot-instructions.md
config/office.template.yml
config/user.example.yml
employees/employee-profile.template.md
docs/setup.md
docs/update-policy.md
docs/review-and-quota.md
"

checked=0
for file in $required_files; do
  if [ ! -f "$file" ]; then
    printf 'MISSING: %s\n' "$file" >&2
    exit 1
  fi
  checked=$((checked + 1))
done

for file in config/office.template.yml config/user.example.yml; do
  if grep -Eq '(gh[pousr]_[A-Za-z0-9]+|sk-[A-Za-z0-9]+|AKIA[A-Z0-9]{16})' "$file"; then
    printf 'SECRET-LIKE VALUE FOUND: %s\n' "$file" >&2
    exit 1
  fi
done

if [ -f config/user.local.yml ] && grep -q 'github_token: "[^"]*"' config/user.local.yml; then
  value=$(sed -n 's/^  github_token: "\(.*\)"$/\1/p' config/user.local.yml)
  if [ -n "$value" ]; then
    printf 'WARNING: config/user.local.yml contains a GitHub token; keep it uncommitted.\n'
  fi
fi

printf 'Template validation passed: %s required files checked.\n' "$checked"
