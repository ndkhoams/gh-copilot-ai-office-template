# Quy trình làm việc chuẩn

1. Chủ nhà giao việc cho LEAD; LEAD chia lát nhỏ, giao từng nhân viên một
   phần rõ ràng, không chồng file.
2. Nhân viên long-poll `/api/events` chờ việc; có việc của mình thì claim,
   xác nhận đang làm với LEAD, đọc context/quy tắc trước khi thi công.
3. Việc lớn chia lát: mỗi lát sửa + test liên quan + báo review riêng.
   Checkpoint tiến độ mỗi 20–30 phút với việc dài.
4. Xong: report `review` kèm bằng chứng + đường dẫn sản phẩm + quota,
   ping LEAD ngay. REVIEW kiểm tra; không đạt trả về sửa, đạt LEAD đóng.
5. Chống sót việc ba lớp: long-poll (chính) + rà soát dự phòng 5 phút/lần +
   cảnh báo việc open quá ngưỡng chưa claim. Heartbeat thưa: khi đổi trạng
   thái và 10–15 phút/lần giữ hiện diện.
