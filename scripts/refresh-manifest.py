#!/usr/bin/env python3
"""Người bảo trì template chạy trước mỗi bản phát hành: cập nhật version
(từ VERSION) và checksum sha256 của mọi file template_owned trong
template-manifest.json, để script update phát hiện file bị sửa tay.
template-manifest.json tự loại khỏi checksum (tránh tự tham chiếu).
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
manifest_path = ROOT / "template-manifest.json"
manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
manifest["version"] = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
checksums = {}
for rel in manifest["template_owned"]:
    path = ROOT / rel
    files = sorted(p for p in path.rglob("*") if p.is_file()
                   and "__pycache__" not in p.parts and p.suffix != ".pyc") if path.is_dir() else [path]
    for f in files:
        key = f.relative_to(ROOT).as_posix()
        if key == "template-manifest.json":
            continue
        checksums[key] = hashlib.sha256(f.read_bytes()).hexdigest()
manifest["checksums"] = dict(sorted(checksums.items()))
manifest_path.write_text(
    json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"OK: manifest v{manifest['version']}, {len(checksums)} checksum")
