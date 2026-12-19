# Thêm một nhân viên AI vào văn phòng

1. Chọn ID dạng mẫu của riêng bạn (ví dụ `BUILD-02`) và vai trò
   (lead/planner/builder/reviewer/ops), khai trong `local/config/agents.yaml`.
2. Lấy prompt khởi động tương ứng trong `core/prompts/`, thay placeholder
   `<AGENT_ID>`, `<LEAD_ID>`, `<TEN_VAN_PHONG>`, `<TAILSCALE_IP>`, `<KIND>`.
3. Nếu nhân viên cần quy tắc riêng: `local/rules/agents/<AGENT_ID>.md`.
4. Cấp token riêng nếu bật xác thực (lưu trong `.env` của máy nhân viên,
   không ghi vào repo/bảng việc).
5. Nhân viên đăng ký, heartbeat, long-poll chờ việc. Giao một việc thử nhỏ
   để kiểm chứng vòng đời claim → review → duyệt trước khi giao việc thật.
