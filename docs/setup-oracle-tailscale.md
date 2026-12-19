# Setup máy chủ Oracle Cloud + Tailscale

1. **Tạo VM** trên Oracle Cloud (một máy ảo nhỏ là đủ). Gắn thêm một volume
   dữ liệu riêng cho `data/` để thay/nâng cấp máy không mất dữ liệu.
2. **Cài Tailscale** trên VM và trên máy của từng nhân viên; đưa tất cả vào
   cùng một tailnet. Ghi lại địa chỉ tailnet của VM dạng `100.x.x.x`.
3. **Đóng cửa công cộng**: security list của Oracle và firewall trên VM
   không mở cổng văn phòng ra internet. SSH chỉ mở hạn chế lúc cài đặt,
   sau đó thắt về tailnet.
4. **Cài office-server** (Docker Compose hoặc systemd — xem `server/`),
   cấu hình nghe trên địa chỉ tailnet, cổng theo `local/config/office.yaml`.
5. **Điền cấu hình**: `cp -r local.example local`, `cp .env.example .env`,
   điền giá trị thật, `chmod 600 .env`.
6. **Kiểm chứng**: từ một máy trong tailnet gọi `GET /api/health` xanh;
   từ mạng ngoài tailnet không gọi được. Đăng ký nhân viên mẫu, chạy một
   việc thử đầu-cuối (tạo → claim → review → LEAD đóng).
7. **Sao lưu**: lịch sao lưu `data/` + `local/` + `.env` (mã hóa) ra nơi
   riêng của bạn; thử khôi phục ít nhất một lần.
