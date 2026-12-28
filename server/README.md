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
| `POST /api/tasks` `{title, detail, assignee, created_by, reviewer, job, after, force, pin}` | Tạo task; `reviewer` là ID reviewer độc lập; `after` là ID task tiên quyết; `assignee: "auto"` chọn worker ít task `open`/`doing` nhất (hòa thì theo ID), kể cả khi task phụ thuộc vừa `done`; `force: true` bỏ gộp trùng title; `pin: true` ghim một assignee tường minh |
| `POST /api/tasks/<id>/assign` `{agent, assignee, pin, after?}` | Lead đổi assignee; `assignee: "auto"` tái phân công, `after` có thể cập nhật hoặc xóa dependency |
| `POST /api/tasks/<id>/claim` `{agent}` | open → doing; đúng assignee hoặc tự nhận việc chưa gán; task có `after` chỉ claim khi task tiên quyết `done` |
| `POST /api/tasks/<id>/report` `{agent, status, result}` | Nhân viên báo review/blocked; lead có thể mở lại task blocked bằng `open`; done/cancelled chỉ lead |
| `POST /api/tasks/<id>/review` `{agent, decision, result}` | Reviewer được giao ghi `approved`/`rejected` ngay trên task; rejected trả task về doing, approved chờ LEAD kết luận/đóng done |
| `GET /api/context`, `GET/PUT /api/context/<key>` | Ngữ cảnh dùng chung |
| `GET /api/files`, `GET/PUT /api/files/<path>` (`X-Agent`) | Kho file; danh sách/trả lời ghi gồm `modified_at`, `sha256`, `agent` |
| `GET /api/events?since=&timeout=&agent=` | Long-poll sự kiện/việc mới |
| `GET /api/health` | Kiểm tra sống |

## Quy tắc server phải ép

- Claim sai assignee → lỗi. Việc chưa gán có thể được worker tự claim;
  claim đầu tiên gán assignee và khóa việc cho worker đó. Nhân viên tự đóng `done` hoặc tự hủy
  `cancelled` việc của mình → lỗi; chỉ vai trò lead đóng/hủy được
  (chuyển người làm thì lead hủy task cũ, tránh trùng task).
- Title được chuẩn hóa Unicode, khoảng trắng và chữ hoa/thường để chống
  trùng. Nếu cùng title còn `open`/`doing`/`blocked`, detail bổ sung được
  nối vào đúng task chưa nộp; nếu task bị `blocked`, phần bổ sung được
  ghi kèm nhãn `[Bổ sung]` và task cũ tự mở lại `open`. Task cùng title
  đang `review` không bị gộp; tạo task riêng và trả `warning` cùng
  `duplicate_in_review`. `force: true` tạo task độc lập cùng title.
  Assignee `auto` chọn worker không phải lead/reviewer, ưu tiên agent
  không `resting`/`offline`, heartbeat trong 15 phút và có ít task
  `open`/`doing` nhất. Nếu mọi worker đang nghỉ/offline, vẫn chọn người
  có tải thấp nhất kèm event cảnh báo; nếu chưa có worker đủ điều kiện,
  giữ `assignee="auto"` và phát `task_ready_unassigned` tới khi worker
  đăng ký. Task `after` chờ trước khi claim và chỉ được tự gán khi
  dependency hoàn tất.
- Chỉ lead đổi assignee qua endpoint `assign`; `pin: true` lưu lựa chọn
  assignee tường minh. Lead mở lại task `blocked` ngay trên task cũ bằng
  report `open`; mọi quyết định review vẫn ghi trong cùng task, không tạo
  task ping/duyệt riêng.
- Reviewer chỉ có thể xét task đã ở `review` và phải khác người làm/người
  giao. `rejected` ghi feedback, trả cùng task về `doing`; worker nộp lại
  `review` sẽ mở vòng xét mới. `approved` giữ task ở `review`; chỉ LEAD
  kiểm chứng độc lập và chuyển `done`. Các trường `reviewer`,
  `review_decision`, `review_result` luôn nằm trên bản ghi task đó.
- `assign` từ chối gán assignee trùng reviewer; event của task được gửi
  đến cả assignee lẫn reviewer để long-poll đánh thức đúng vai. Task
  `done`/`cancelled` không bị worker ghi đè bằng báo cáo `review`/
  `blocked`.
- Mọi thay đổi ghi activity log tăng dần để long-poll dựa vào.
- File API chặn đường dẫn thoát khỏi kho (`..`), ghi kèm tên agent,
  thời điểm cập nhật và SHA-256; danh sách chỉ bao gồm file nằm trong kho.
- Schema SQLite tạo idempotent khi khởi động (`CREATE TABLE IF NOT
  EXISTS`); thay đổi schema về sau đi qua migration đánh số trong
  `server/migrations/`, chỉ thêm mới trong bản minor.
- Bản tham chiếu chưa có xác thực token từng nhân viên (lộ trình v1.0):
  chỉ chạy trong tailnet, không mở cổng công cộng.
