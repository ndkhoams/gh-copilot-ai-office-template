# Changelog

## v0.6.2
- Sửa hợp đồng auto-assignment: chờ worker khi chưa đăng ký, ưu tiên
  worker khả dụng, cảnh báo khi fallback sang worker đang nghỉ và tự gán
  lại task phụ thuộc khi sẵn sàng.
- Chống gộp task `blocked` mà không mở lại, cảnh báo task trùng đang
  `review`, chặn gán assignee trùng reviewer và bảo vệ task terminal.
- Long-poll gửi event đến reviewer; hook mẫu đánh thức reviewer cho task
  `review`. Bổ sung chi tiết đặc tả dashboard theo vai trò và trạng thái.
- Cần làm tay khi nâng cấp: không có.

## v0.6.1
- Server hỗ trợ giao `auto` theo tải thấp nhất, dependency `after`, ghim
  assignee, chống trùng title có `force` và mở lại `blocked` trên task cũ.
- Reviewer độc lập ghi `approved`/`rejected` trên cùng task; task bị
  reject quay về `doing`, còn LEAD giữ quyền kết luận `done`.
- Hoàn thiện đặc tả dashboard Agent/Task/Job, dock mobile, trạng thái
  review và nút Gọi điều phối đặt cạnh thông tin người giữ/kẹt.
- Cần làm tay khi nâng cấp: không có.

## v0.6.0
- Quy trình ghi rõ một việc/một task; chỉ gom các task phụ thuộc theo
  thứ tự trong cùng `job`. Worker làm theo một task đã claim và gửi
  `review` trên task đó.
- Lead ghi quyết định và bằng chứng duyệt trong cùng task; chỉ lead
  chuyển `done` sau khi kiểm chứng.
- Đặc tả dashboard thêm nút Gọi điều phối: tạo một task giao cho ID lead
  cấu hình, chống gửi trùng, hiển thị lỗi API và trạng thái task.
- Cần làm tay khi nâng cấp: không có.

## v0.5.0
- Thêm `project-root.example/_ai/`: bộ khung tổng quát cho RULES,
  DECISIONS, ARCHITECTURE, AGENT-BOOT theo vai trò, MANIFEST, checkpoint,
  sandbox có retention cấu hình, references, releases và skills index.
  `docs/project-root.md` mô tả 8 giai đoạn áp dụng và cách merge thủ công.
- Thêm `scripts/update-skills-index.py` để tạo `skills/INDEX.md` từ các
  skill Markdown; thêm test sinh index ổn định.
- File API trả `modified_at`, `sha256`, `agent`; agent cũ không có metadata
  ghi nhận sẽ trả chuỗi rỗng. Thêm bảng metadata idempotent.
- Worker có thể claim task chưa gán; claim đầu tiên gán task cho worker,
  còn task đã gán tiếp tục chỉ claim được bởi đúng agent.
- Thêm hướng dẫn adapter ping Muse Network theo task API, không cấu hình
  endpoint/credential thật trong template. Dashboard mô tả metadata kho file
  và cảnh 3D trung tính theo ID roster.
- Roster, cấu hình Muse và hướng dẫn setup được đổi sang ID ví dụ theo vai
  trò; bỏ các mã agent/office riêng khỏi tài liệu template.
- Cần làm tay khi nâng cấp: không có. User-owned `_ai/` không tự cập nhật;
  đối chiếu `project-root.example/_ai/` và merge thủ công nếu cần.

## v0.4.1
- `docs/dashboard.md`: tab Job đồ họa gọn một dòng một task (bỏ ba hộp
  Người giao/Người làm/Check), thanh tiến độ 5px, luồng giao→check chữ
  nhỏ cuối dòng, desktop/mobile dùng chung một đoạn render.
- Cần làm tay khi nâng cấp: không có.

## v0.4.0
- Quy trình dây chuyền 4 agent thành chuẩn (`core/rules/10-workflow.md`
  viết lại): Architect viết SPEC đóng băng → Coder → Reviewer độc lập
  APPROVED/REJECTED (tối đa 2 vòng) → Tester chỉ test → lead verify mới
  đóng/push. Hai mức: đầy đủ 4 vai cho code đổi kết quả/tài liệu giao
  ngoài/soát đối chiếu/deploy, gọn 2 vai cho việc nhỏ. Giao người rảnh
  trước, chuyển người thì cập nhật/hủy task cũ tránh trùng, lead duyệt
  review ngay, chat không tạo task.
- Prompt khởi động thêm `core/prompts/architect.md` và
  `core/prompts/tester.md`; lead/worker/reviewer cập nhật theo dây
  chuyền (SPEC, file bàn giao `01_SPEC.md`/`03_REVIEW_STATUS.md`/
  `04_TEST_REPORT.md`).
- Server: task có trường `job` gắn chuỗi việc liên tiếp
  (Người giao → Người làm → Check), lọc `GET /api/tasks?job=...`;
  trạng thái `cancelled` chỉ lead hủy được. Migration cột `job`
  idempotent cho DB cũ, không đổi dữ liệu.
- `docs/context-store.md`: kho ngữ cảnh gọn 3 mục
  (`quy-trinh-lam-viec`/`yeu-cau-tung-job`/`skill`), cách gọn kho từ
  nhiều key cũ có bảng ánh xạ.
- `docs/dashboard.md`: đặc tả dashboard (tab Agent/Task/Job, quota +
  giờ reset, offline theo heartbeat 15 phút, mobile dock, cảnh 3D
  bảng tên đúng người ngồi).
- `docs/agent-roster.md`: thêm vai trò backup review/audit và cầu Windows
  thực thi; phân vai dây chuyền mặc định.
- Cần làm tay khi nâng cấp: không có. DB cũ tự thêm cột `job` khi
  server khởi động.

## v0.3.0
- `docs/setup-muse-agent.md`: thêm hướng dẫn nhân viên Muse —
  kết nối tailnet, đăng ký, hook nhận việc (long-poll `timeout=25`, rà
  soát 300 giây, heartbeat 600 giây, đánh thức lại việc `open` sau 600
  giây), quy trình claim/xác nhận/report/ping, kiểm chứng, gỡ nhân viên.
- `docs/agent-roster.md`: roster mẫu với ID theo vai trò; GitHub-specific
  work được giới hạn vào agent có quyền phù hợp.
- `config/agents.muse.example.yaml` + `examples/muse-hook/`: cấu hình
  và hook mẫu toàn placeholder, không dữ liệu cá nhân/token/IP thật.
- Cần làm tay khi nâng cấp: không có.

## v0.2.0
- office-server tham chiếu chạy được (`server/office_server.py`, chỉ thư
  viện chuẩn Python + SQLite): bảng việc, context, kho file, long-poll
  `/api/events`, ép quyền claim đúng assignee và chỉ LEAD đóng `done`.
- `docker-compose.yml` + `server/Dockerfile` để chạy trên Oracle VM,
  cổng chỉ publish trên địa chỉ Tailscale/localhost trong `.env`.
- Test chấp nhận `tests/test_office_server.py`: vòng đời việc, quyền,
  long-poll đánh thức, update không ghi đè vùng người dùng (kể cả manifest
  bị chèn vùng cấm), sửa tay file template thì update dừng, quét secret.
- `scripts/update-template.sh`: thêm `--to vX.Y.Z` (clone tag), sao lưu
  `.template-backup/`, kiểm checksum file template bị sửa tay, `--force`.
- Cần làm tay khi nâng cấp: không có. Đặt `OFFICE_LEAD_IDS` trong `.env`
  nếu ID điều phối của bạn khác `LEAD-01`.

## v0.1.0
- Khung repo: ba vùng sở hữu file, hai lớp quy tắc, hợp đồng API,
  tài liệu setup Oracle + Tailscale, script update và quét secret.
- Cần làm tay khi nâng cấp: không có.
