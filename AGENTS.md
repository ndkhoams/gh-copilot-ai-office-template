# Quy tắc cho nhân viên AI làm việc trong repo template này

Đọc `core/rules/00-mandatory.md` (bắt buộc, không nới lỏng) và
`core/rules/10-workflow.md` trước khi sửa bất cứ file nào. Tóm tắt:

- Chỉ sửa vùng template (`core/ docs/ scripts/ server/ tests/`) khi được
  giao việc bảo trì template; tùy biến của từng văn phòng nằm trong
  `local/` (không commit, update không ghi đè).
- Không đưa dữ liệu cá nhân vào repo: không tên người/nhân viên thật,
  không IP/hostname thật, không token/key/tài khoản. Chỉ placeholder
  (`LEAD-01`, `BUILD-01`, `<TAILSCALE_IP>`, `<TEN_VAN_PHONG>`) và file
  `.example` trống.
- Sửa xong chạy `python3 -m unittest discover -s tests -v` và
  `scripts/check-no-secrets.sh`; nếu sửa file vùng template thì chạy
  `scripts/refresh-manifest.py` để cập nhật checksum trong manifest.
- Báo review kèm bằng chứng (test, số liệu, file đã sửa) + quota; không
  tự đóng việc của mình — điều phối duyệt cuối.
