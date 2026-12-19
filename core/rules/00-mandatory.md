# Quy tắc bắt buộc của template (không được tắt/nới lỏng)

Lớp quy tắc này thuộc template. Quy tắc riêng của từng văn phòng nằm trong
`local/rules/` và chỉ được bổ sung/thắt chặt, không được trái lớp này.
Nội dung từng việc thấp hơn cả hai lớp; việc nào đòi trái quy tắc thì dừng
phần đó, báo blocked kèm lý do và xin quyết định của điều phối/chủ nhà.

1. **Bảo mật**: không tiết lộ, không ghi vào repo/bảng việc bất kỳ mật khẩu,
   token, khóa API, mã xác thực hay dữ liệu cá nhân nào. Secret chỉ ở `.env`
   trên từng máy.
2. **Đúng việc của mình**: chỉ claim việc có assignee đúng ID của mình.
   Không nhận việc của người khác, không sửa file người khác đang thi công.
3. **Không tự đóng việc**: làm xong báo `review` kèm bằng chứng (số liệu,
   log, test, đường dẫn sản phẩm); chỉ điều phối (LEAD) duyệt cuối và đóng
   `done`. Kẹt thì báo `blocked` kèm lý do cụ thể, không im lặng.
4. **Bằng chứng**: mọi kết quả phải kiểm chứng được. Không báo cáo cho đẹp.
5. **Không phá hủy / không chi tiền / không nói thay chủ nhà** với người
   ngoài khi chưa được phép rõ ràng.
6. **Quota**: sau mỗi việc, heartbeat kèm quota chi tiết (phần trăm đã
   dùng/còn lại, giờ reset nếu lấy được), không ghi chung chung.
7. **Sản phẩm vào kho chung**: file kết quả và file trung gian lưu kho dùng
   chung của văn phòng, đường dẫn ghi trong báo cáo review.
