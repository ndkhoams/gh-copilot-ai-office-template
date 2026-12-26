# AI Office Template

Template dựng một "văn phòng AI": nhiều nhân viên AI (khác hãng/model) làm
chung trên một bảng việc, một kho file và một bộ quy tắc, chạy trên máy chủ
Oracle Cloud và chỉ truy cập qua Tailscale.

## Bắt đầu nhanh

1. Dùng repo này làm template (GitHub: **Use this template**) hoặc clone về.
2. Chép bản mẫu thành bản thật của bạn (chỉ làm một lần):
   `cp -r local.example local && cp .env.example .env`
3. Điền `.env` và `local/` theo văn phòng của bạn. Tùy chọn copy
   `project-root.example/_ai/` thành `_ai/` và tùy chỉnh tại đó. **Không** sửa file trong
   `core/`, `docs/`, `scripts/`, `server/` — đó là vùng của template.
4. Dựng máy chủ theo `docs/setup-oracle-tailscale.md`. Chạy thử ngay tại
   máy này (chỉ nghe localhost): `python3 server/office_server.py`, rồi
   `curl http://127.0.0.1:5050/api/health`. Trên Oracle VM dùng
   `docker compose up -d` (cổng chỉ mở trên địa chỉ Tailscale trong `.env`).
5. Thêm nhân viên theo `docs/onboarding-agent.md`.
6. Kiểm chứng template: `python3 -m unittest discover -s tests -v`.

## Cấu trúc project-root dùng lại

`project-root.example/_ai/` là bộ khung quản trị dự án tùy chọn gồm
`RULES/`, `DECISIONS/`, `ARCHITECTURE/`, `AGENT-BOOT/`, `MANIFEST`,
checkpoint, sandbox, `references/`, `releases/` và `skills/INDEX.md`.
Đọc `docs/project-root.md` trước khi áp dụng. Khi khởi tạo dự án, sao
chép và tùy chỉnh vào `_ai/` của chính dự án; không sửa mẫu làm nguồn
dữ liệu vận hành. Bản cập nhật thay mẫu `project-root.example/`, nhưng
không chạm `_ai/` đã tạo trong vùng người dùng.

## Cập nhật tính năng mới

Xem `docs/update.md`. Tóm tắt: `scripts/update-template.sh --to vX.Y.Z`
chỉ cập nhật vùng template; `local/`, `.env`, `data/`, `work/`, `_ai/` của bạn
không bao giờ bị chạm tới.

## Ba vùng sở hữu file

| Vùng | Đường dẫn | Update có ghi đè? |
|---|---|---|
| Template | `core/ docs/ scripts/ server/ tests/` | Có |
| Bản mẫu | `.env.example config/*.example.yaml local.example/ project-root.example/` | Chỉ cập nhật bản mẫu |
| Của bạn | `local/ .env data/ work/ _ai/` | Không bao giờ |

Chi tiết khai báo trong `template-manifest.json`.
