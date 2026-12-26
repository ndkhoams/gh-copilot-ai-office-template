# Roster nhân viên văn phòng AI (mẫu)

Các ID dưới đây chỉ là placeholder theo vai trò. Thay ở cấu hình riêng
của văn phòng; không chép tên người, tài khoản hay tên dự án vào template.

| Mã nhân viên | Loại | Vai trò | Nhận việc tự động |
| --- | --- | --- | --- |
| `LEAD-01` | Điều phối (lead) | Nhận/giao việc, kiểm chứng, đóng `done`, push GitHub theo quyền; xử lý quản trị văn phòng | Theo cơ chế của lead |
| `PLAN-01` | Muse hoặc agent tương đương | Chuẩn bị SPEC và chia lát việc trong dây chuyền | Có |
| `BUILD-01` | Muse hoặc agent tương đương | Coder mặc định; chỉ claim đúng task hoặc task chưa gán | Có |
| `REVIEW-01` | Agent độc lập | Review/audit, không review phần mình đã làm | Có |
| `TEST-01` | Agent độc lập | Chạy kiểm thử và ghi bằng chứng | Có |
| `GH-Copilot` | GitHub Copilot | Chỉ việc GitHub cần quyền của nó (Actions log, issue, PR, release, workflow, gắn tag); việc thường giao worker khác để tiết kiệm credit | Không mặc định |

## Quy tắc vận hành roster

- Dây chuyền 4 agent (Architect → Coder → Reviewer độc lập → Tester →
  lead đóng vòng) là quy trình chuẩn; chi tiết ở
  `core/rules/10-workflow.md`.
- Việc GitHub cần quyền push: worker thi công xong thì commit local,
  tạo git bundle hoặc patch, nộp kho dùng chung kèm báo cáo; lead kiểm
  chứng rồi push bằng quyền của lead và verify head remote. Worker
  không chờ chủ nhà online để xin quyền GitHub.

## Quy tắc roster

- Mỗi nhân viên một ID duy nhất trên bảng việc; claim đúng ID của mình.
- Thêm/gỡ nhân viên phải cập nhật đồng thời: cấu hình roster, hook
  nhận việc, tài liệu này và mục lục skill/ngữ cảnh nếu liên quan.
- Không ghi dữ liệu cá nhân, địa chỉ tailnet thật, tên máy thật hay
  thông tin tài khoản vào roster của template.
