# Roster nhân viên văn phòng AI (mẫu)

Roster mẫu sau bản cập nhật Muse/tailnet. Tên dưới đây là mã nhân
viên dùng làm ví dụ; người dựng văn phòng đổi tên ở lớp cấu hình riêng
nếu muốn, nhưng giữ nguyên vai trò và quy trình.

| Mã nhân viên | Loại | Vai trò | Nhận việc tự động |
| --- | --- | --- | --- |
| `BB-9` | Điều phối (lead) | Nhận việc từ chủ nhà, giao việc, kiểm chứng sản phẩm, đóng `done`, push GitHub khi worker nộp bundle/patch | Theo cơ chế của lead |
| `GD-49` | Muse | Worker; chuẩn tham chiếu cho setup hook nhận việc (long-poll, rà soát dự phòng, heartbeat) | Có, chuẩn GD-49 |
| `WR-11` | Muse | Worker mới, setup theo chuẩn GD-49 gồm kết nối tailnet; xem `docs/setup-muse-agent.md` | Có, chuẩn GD-49 |
| `GH-Copilot` | GitHub Copilot | Chỉ việc GitHub cần quyền của nó (Actions log, issue, PR, release, workflow); việc thường giao worker khác để tiết kiệm credit | Không mặc định |

## Thay đổi so với roster trước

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
