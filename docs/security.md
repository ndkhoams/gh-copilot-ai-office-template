# Bảo mật

- Secret chỉ ở `.env` từng máy (chmod 600). Repo chỉ chứa `.env.example`
  trống. Không dán token/key/mã xác thực vào bảng việc, commit hay tài liệu.
- Bật GitHub secret scanning + push protection; CI chạy
  `scripts/check-no-secrets.sh`. Danh sách cấm riêng (tên thật, IP thật,
  hostname nội bộ) đặt trong `local/forbidden.txt`, không commit.
- Máy chủ chỉ truy cập qua Tailscale; không mở cổng công cộng, không
  port-forward. Token từng nhân viên cấp riêng, thu hồi được.
- Trước khi công khai bất kỳ bản sao nào: rà soát không còn tên người/nhân
  viên thật, IP/hostname thật, đường dẫn máy cá nhân, lịch sử việc thật.
- Quyền tối thiểu: nhân viên chỉ nhận quyền (GitHub, cloud...) đúng việc
  được giao; việc chi tiền/xóa dữ liệu/nói thay chủ nhà phải xin phép trước.
