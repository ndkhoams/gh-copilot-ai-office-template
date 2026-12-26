#!/usr/bin/env bash
# Cập nhật vùng template từ bản mới, không bao giờ chạm vùng người dùng
# (local/, .env, data/, work/, _ai/ — danh sách cấm cứng, kể cả manifest sai).
# Dùng:
#   scripts/update-template.sh --source <thư-mục-template-mới> [--dry-run] [--force]
#   scripts/update-template.sh --to vX.Y.Z [--dry-run] [--force]
#     (--to clone tag từ TEMPLATE_REPO_URL hoặc git remote origin)
set -euo pipefail
SOURCE=""; TO=""; DRY=0; FORCE=0
while [ $# -gt 0 ]; do case "$1" in
  --source) SOURCE="$2"; shift 2;;
  --to) TO="$2"; shift 2;;
  --dry-run) DRY=1; shift;;
  --force) FORCE=1; shift;;
  *) echo "Tham số lạ: $1" >&2; exit 2;;
esac; done
TMP=""
cleanup() { if [ -n "$TMP" ]; then rm -rf "$TMP"; fi; }
trap cleanup EXIT
if [ -z "$SOURCE" ] && [ -n "$TO" ]; then
  REPO_URL="${TEMPLATE_REPO_URL:-$(git remote get-url origin 2>/dev/null || true)}"
  [ -n "$REPO_URL" ] || { echo "Thiếu TEMPLATE_REPO_URL và git remote origin để tải $TO" >&2; exit 2; }
  TMP="$(mktemp -d)"
  git clone -q --depth 1 --branch "$TO" "$REPO_URL" "$TMP/template"
  SOURCE="$TMP/template"
fi
[ -n "$SOURCE" ] && [ -d "$SOURCE" ] || { echo "Thiếu --source <thư-mục-template-mới> hoặc --to vX.Y.Z" >&2; exit 2; }
DENY="local .env data work _ai"
python3 - "$SOURCE" "$DRY" "$FORCE" $DENY <<'PY'
import datetime, hashlib, json, os, shutil, sys
source, dry, force = sys.argv[1], sys.argv[2] == "1", sys.argv[3] == "1"
deny = set(sys.argv[4:])
def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()
def safe(rel):
    parts = rel.replace("\\", "/").split("/")
    return bool(rel) and not os.path.isabs(rel) and ".." not in parts
# 1) File vùng template bị sửa tay (checksum lệch manifest hiện tại) -> dừng.
if os.path.isfile("template-manifest.json") and not force:
    current = json.load(open("template-manifest.json", encoding="utf-8"))
    edited = [rel for rel, expected in sorted(current.get("checksums", {}).items())
              if safe(rel) and rel.split("/")[0] not in deny
              and (not os.path.isfile(rel) or sha256(rel) != expected)]
    if edited:
        print("DỪNG: file vùng template bị sửa tay (chuyển tùy biến vào local/ "
              "trước, hoặc chạy lại với --force để đè):")
        for rel in edited:
            print(f"  - {rel}")
        sys.exit(1)
with open(os.path.join(source, "template-manifest.json"), encoding="utf-8") as f:
    manifest = json.load(f)
paths = manifest.get("template_owned", []) + manifest.get("seed_example", [])
def checksum_user_zone():
    result = {}
    for d in sorted(deny):
        if os.path.isfile(d):
            result[d] = sha256(d)
        elif os.path.isdir(d):
            h = hashlib.sha256()
            for root, _, names in os.walk(d):
                for n in sorted(names):
                    fp = os.path.join(root, n)
                    h.update(os.path.relpath(fp, d).encode())
                    h.update(open(fp, "rb").read())
            result[d] = h.hexdigest()
    return result
before = checksum_user_zone()
# 2) Sao lưu vùng template hiện tại trước khi ghi đè.
if not dry:
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    backup = os.path.join(".template-backup", stamp)
    for rel in paths:
        if safe(rel) and rel.split("/")[0] not in deny and os.path.exists(rel):
            dst = os.path.join(backup, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            if os.path.isdir(rel):
                shutil.copytree(rel, dst, dirs_exist_ok=True)
            else:
                shutil.copy2(rel, dst)
    print(f"Đã sao lưu bản cũ vào {backup}/")
# 3) Chỉ chép vùng template + bản mẫu; vùng cấm bỏ qua tuyệt đối.
for rel in paths:
    if not safe(rel):
        print(f"BỎ QUA (đường dẫn không an toàn): {rel}"); continue
    if rel.split("/")[0] in deny:
        print(f"BỎ QUA (vùng cấm): {rel}"); continue
    src = os.path.join(source, rel)
    if not os.path.exists(src):
        print(f"BỎ QUA (bản mới không có): {rel}"); continue
    print(f"{'[dry-run] ' if dry else ''}cập nhật: {rel}")
    if dry:
        continue
    if os.path.isdir(src):
        shutil.copytree(src, rel, dirs_exist_ok=True,
                            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    else:
        os.makedirs(os.path.dirname(rel) or ".", exist_ok=True)
        shutil.copy2(src, rel)
# 4) Kiểm chứng vùng người dùng nguyên vẹn từng byte.
after = checksum_user_zone()
assert before == after, "LỖI: vùng người dùng bị thay đổi!"
print("OK: vùng người dùng (local/.env/data/work/_ai) nguyên vẹn.")
PY
