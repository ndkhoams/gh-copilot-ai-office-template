# Roster nhân viên văn phòng AI (mẫu)

Roster mẫu sau bản cập nhật Muse/tailnet. Tên dưới đây là mã nhân
viên dùng làm ví dụ; người dựng văn phòng đổi tên ở lớp cấu hình riêng
nếu muốn, nhưng giữ nguyên vai trò và quy trình.

| Mã nhân viên | Loại | Vai trò | Nhận việc tự động |
| --- | --- | --- | --- |
| `BB-9` | Điều phối (lead) | Nhận việc từ chủ nhà, giao việc, kiểm chứng sản phẩm, đóng `done`, push GitHub khi worker nộp bundle/patch; việc quản trị/hệ thống tự làm | Theo cơ chế của lead |
| `GD-49` | Muse | Architect/hướng-check ban đầu trong dây chuyền 4 agent; chuẩn tham chiếu cho setup hook nhận việc (long-poll, rà soát dự phòng, heartbeat) | Có, chuẩn GD-49 |
| `WR-11` | Muse | Coder mặc định; setup theo chuẩn GD-49 gồm kết nối tailnet; xem `docs/setup-muse-agent.md` | Có, chuẩn GD-49 |
| `AT-Thomas` | Antigravity | Backup review/audit; việc giao diện ưu tiên giao khi còn quota | Có |
| `GH-Copilot` | GitHub Copilot | Chỉ việc GitHub cần quyền của nó (Actions log, issue, PR, release, workflow, gắn tag); việc thường giao worker khác để tiết kiệm credit | Không mặc định |
| `VS-Brigde-Work` / `VS-Brigde-Home` | Cầu Windows | Thực thi whitelist trên máy Windows của chủ nhà (build/pull/publish, mượn phần cứng việc nặng); không phải vai review | Theo lệnh lead |

## Thay đổi so với roster trước

- Dây chuyền 4 agent (Architect → Coder → Reviewer độc lập → Tester →
  lead đóng vòng) là quy trình chuẩn; phân vai mặc định như bảng trên,
  chi tiết ở `core/rules/10-workflow.md`.
- `AT-Thomas` vào roster backup review/audit; hai cầu Windows
  `VS-Brigde-Work`/`VS-Brigde-Home` vào roster thực thi.
- `RB-13` đã bị xóa khỏi roster đang chạy: không giao việc mới, không
  còn hook/watcher cho tên này. Lịch sử việc và sản phẩm cũ của RB-13
  trong kho dùng chung giữ nguyên để tra cứu.
- `WR-11` được thêm làm nhân viên Muse mới theo chuẩn GD-49, kết nối
  văn phòng qua tailnet.
- Việc GitHub cần quyền push: worker thi công xong thì commit local,
  tạo git bundle hoặc patch, nộp kho dùng chung kèm báo cáo; lead kiểm
  chứng rồi push bằng quyền của lead và verify head remote. Worker
  không chờ chủ nhà online để xin quyền GitHub.

## Quy tắc roster

- Mỗi nhân viên một tên duy nhất trên bảng việc; claim đúng tên mình.
- Thêm/gỡ nhân viên phải cập nhật đồng thời: cấu hình roster, hook
  nhận việc, tài liệu này và mục lục skill/ngữ cảnh nếu liên quan.
- Không ghi dữ liệu cá nhân, địa chỉ tailnet thật, tên máy thật hay
  thông tin tài khoản vào roster của template.
