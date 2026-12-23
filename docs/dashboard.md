# Dashboard văn phòng — đặc tả hiển thị

Template không kèm mã dashboard; đây là đặc tả tối thiểu để dựng trang
theo dõi trên cùng API của office-server. Nguyên tắc: dashboard chỉ
đọc API, không giữ trạng thái riêng; số liệu trên trang phải khớp bảng
việc thật.

## Bố cục

- Toàn màn hình không cuộn ở 4K và Full HD; mobile xếp lại, dock điều
  khiển ở dưới, nút đủ to để ấn, chỉ hiện ở view chính.
- Tab Agent đứng đầu: chia nhóm Working/Resting; thẻ agent có thanh
  quota ghi rõ khung (5 giờ/tuần/credits) + giờ reset; quá 15 phút
  không heartbeat hiện Offline.
- Tab Task: bảng việc theo trạng thái, quản lý task có nút
  Hủy/Tạm dừng/Chuyển; giờ hiển thị theo múi giờ của chủ nhà.
- Tab Job: chuỗi việc liên tiếp của một job theo đồ họa
  Người giao → Người làm → Check, kèm tiến độ phần trăm và từng bước.
  Job nằm ở panel riêng, không lồng trong tab Task; mobile chỉ giữ thẻ
  job phía dưới.
- Không hiển thị mục/task của chủ nhà trên dashboard nhân viên.
- Cảnh 3D văn phòng (tùy chọn): nhân vật ngồi đúng bàn theo trạng
  thái, bảng tên gán mặt trước bàn đúng người ngồi, bàn trống không
  bảng; nhân vật không đi ra ngoài tường/biên phòng.

## Dữ liệu và làm mới

- Làm mới bằng long-poll `/api/events` (timeout ngắn ~5 giây cho
  dashboard) hoặc SSE; không poll dày tốn tài nguyên.
- Trạng thái online xét theo heartbeat gần nhất, không xét theo việc
  đang `doing` — nhân viên đang làm việc dài vẫn online nếu heartbeat
  còn mới.
- Highlight chỉ đúng tab/thẻ đang mở; ấn thẻ nào sáng thẻ đó.

## Kiểm chứng khi sửa dashboard

- Sửa xong kiểm cả desktop (4K/Full HD) và mobile thật: highlight,
  khoảng trống thừa, dock, tab Job.
- Chỉ sửa đúng phạm vi được giao (vd chỉ cảnh 3D thì không thay cả
  dashboard); trình nhiều phương án giao diện thì dựng preview xem
  được cho mọi phương án trước khi hỏi chọn.
