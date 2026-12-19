#!/usr/bin/env sh
set -eu

mkdir -p config/user employees/active secrets state user

if [ ! -f config/user.local.yml ]; then
  cp config/user.example.yml config/user.local.yml
fi

printf '%s\n' "Initialized local AI office directories."
printf '%s\n' "Review config/user.local.yml before configuring infrastructure."
