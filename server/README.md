# office-server (bản tham chiếu)

Một dịch vụ duy nhất, SQLite + thư mục file trên volume dữ liệu.
Bản tham chiếu đi kèm: `office_server.py` (chỉ thư viện chuẩn Python
3.10+, không cần cài gói). Chạy trực tiếp `python3 server/office_server.py`
hoặc `docker compose up -d` ở thư mục gốc. Cấu hình qua `.env`:
`OFFICE_HOST` (địa chỉ Tailscale của VM; mặc định `127.0.0.1`),
`OFFICE_PORT`, `OFFICE_DATA_DIR`, `OFFICE_LEAD_IDS` (ID được đóng `done`,
mặc định `LEAD-01`). Người dựng có thể thay bằng ngôn ngữ/framework khác
miễn giữ đúng hợp đồng API dưới đây.

## API tối thiểu

| Endpoint | Mục đích |
|---|---|
| `POST /api/agents/register` `{name, kind}` | Đăng ký (idempotent) |
| `POST /api/agents/heartbeat` `{name, status, note, quota}` | Hiện diện + quota |
| `GET /api/tasks?status=...&job=...` | Bảng việc, lọc theo trạng thái/job |
| `POST /api/tasks` `{title, detail, assignee, created_by, job}` | Tạo một task/ping; nút Gọi điều phối dùng ID lead/requester cấu hình; `job` chỉ gắn chuỗi task phụ thuộc |
| `POST /api/tasks/<id>/claim` `{agent}` | open → doing; đúng assignee hoặc tự nhận việc chưa gán |
| `POST /api/tasks/<id>/report` `{agent, status, result}` | review/blocked; done/cancelled chỉ lead |
| `GET /api/context`, `GET/PUT /api/context/<key>` | Ngữ cảnh dùng chung |
| `GET /api/files`, `GET/PUT /api/files/<path>` (`X-Agent`) | Kho file; danh sách/trả lời ghi gồm `modified_at`, `sha256`, `agent` |
| `GET /api/events?since=&timeout=&agent=` | Long-poll sự kiện/việc mới |
| `GET /api/health` | Kiểm tra sống |

## Quy tắc server phải ép

- Claim sai assignee → lỗi. Việc chưa gán có thể được worker tự claim;
  claim đầu tiên gán assignee và khóa việc cho worker đó. Nhân viên tự đóng `done` hoặc tự hủy
  `cancelled` việc của mình → lỗi; chỉ vai trò lead đóng/hủy được
  (chuyển người làm thì lead hủy task cũ, tránh trùng task).
- Mọi thay đổi ghi activity log tăng dần để long-poll dựa vào.
- File API chặn đường dẫn thoát khỏi kho (`..`), ghi kèm tên agent,
  thời điểm cập nhật và SHA-256; danh sách chỉ bao gồm file nằm trong kho.
- Schema SQLite tạo idempotent khi khởi động (`CREATE TABLE IF NOT
  EXISTS`); thay đổi schema về sau đi qua migration đánh số trong
  `server/migrations/`, chỉ thêm mới trong bản minor.
- Bản tham chiếu chưa có xác thực token từng nhân viên (lộ trình v1.0):
  chỉ chạy trong tailnet, không mở cổng công cộng.
