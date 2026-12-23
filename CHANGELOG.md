# Changelog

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
- `docs/agent-roster.md`: thêm AT-Thomas backup review/audit và hai cầu
  Windows thực thi; phân vai dây chuyền mặc định.
- Cần làm tay khi nâng cấp: không có. DB cũ tự thêm cột `job` khi
  server khởi động.

## v0.3.0
- `docs/setup-muse-agent.md`: thêm nhân viên Muse theo chuẩn GD-49 —
  kết nối tailnet, đăng ký, hook nhận việc (long-poll `timeout=25`, rà
  soát 300 giây, heartbeat 600 giây, đánh thức lại việc `open` sau 600
  giây), quy trình claim/xác nhận/report/ping, kiểm chứng, gỡ nhân viên.
- `docs/agent-roster.md`: roster mẫu — `BB-9` điều phối, `GD-49` và
  `WR-11` worker Muse, `GH-Copilot` chỉ việc GitHub cần quyền;
  `RB-13` đã xóa khỏi roster đang chạy.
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
