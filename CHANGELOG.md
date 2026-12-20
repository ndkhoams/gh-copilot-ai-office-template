# Changelog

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
