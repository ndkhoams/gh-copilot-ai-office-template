#!/usr/bin/env bash
# Quét secret/dữ liệu cá nhân trong repo template. Thoát 1 nếu thấy.
set -uo pipefail
fail=0
patterns='(sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----|xox[baprs]-[A-Za-z0-9-]{10,}|100\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}|[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,})'
if grep -RInE "$patterns" --exclude-dir=.git --exclude=check-no-secrets.sh . ; then
  echo "LỖI: có dấu hiệu secret trong repo." >&2; fail=1
fi
# Danh sách cấm riêng của từng văn phòng (tên thật, IP thật...), không commit.
if [ -f local/forbidden.txt ]; then
  while IFS= read -r term; do
    [ -n "$term" ] || continue
    if grep -RInF --exclude-dir=.git --exclude-dir=local "$term" . ; then
      echo "LỖI: thấy mục cấm riêng: $term" >&2; fail=1
    fi
  done < local/forbidden.txt
fi
[ "$fail" -eq 0 ] && echo "OK: không thấy secret/mục cấm."
exit "$fail"
