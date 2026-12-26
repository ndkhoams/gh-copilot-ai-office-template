# Cập nhật template lên bản mới

Nguyên tắc: update chỉ thay vùng template, không chạm vùng của bạn
(`local/`, `.env`, `data/`, `work/`, `_ai/`).

1. Đọc `CHANGELOG.md` của bản đích, chú ý mục "Cần làm tay khi nâng cấp".
2. Chạy thử không ghi gì: `scripts/update-template.sh --to vX.Y.Z --dry-run`
   — xem danh sách file sẽ thay; script dừng nếu file vùng template bị bạn
   sửa tay (hãy chuyển phần tùy biến đó vào `local/` trước).
3. Chạy thật: `scripts/update-template.sh --to vX.Y.Z`. Script sao lưu bản
   cũ, chép vùng template + bản mẫu mới, chạy migration, rồi kiểm chứng
   checksum vùng của bạn không đổi.
4. Đối chiếu các file `.example` mới với bản thật trong `local/`/`.env`
   của bạn và bổ sung biến mới nếu có (script không tự sửa bản thật).
   `project-root.example/` là bản mẫu; bản `_ai/` đã copy vào project được
   bảo vệ và chỉ nâng cấp bằng merge thủ công.
5. Cập nhật `template_version` trong `local/config/office.yaml`, kiểm tra
   `/api/health` và một việc thử. Lỗi thì chạy lại script với tag cũ để
   rollback; dữ liệu trong `data/` không bị phá hủy.
