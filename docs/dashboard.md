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
- Tab Job: chuỗi việc liên tiếp của một job, đồ họa gọn **một dòng
  một task** — không vẽ ba hộp Người giao/Người làm/Check cho từng
  task. Đầu job: tiêu đề + `x/y · %`, thanh tiến độ mỏng 5px. Mỗi
  task một dòng: `#id`, người làm in đậm, tiêu đề cắt ellipsis (giữ
  `title` để xem đủ), dấu ✓ xanh khi done (chưa done hiện chữ trạng
  thái theo màu), luồng `người giao→người check` chữ nhỏ cuối dòng.
  Job nằm ở panel riêng, không lồng trong tab Task; mobile chỉ giữ thẻ
  job phía dưới; desktop và mobile dùng chung một đoạn render.
- Không hiển thị mục/task của chủ nhà trên dashboard nhân viên.
- Cảnh 3D văn phòng (tùy chọn): nhân vật ngồi đúng bàn theo trạng
  thái, bảng tên gán mặt trước bàn đúng người ngồi, bàn trống không
  bảng; nhân vật không đi ra ngoài tường/biên phòng. Dùng ID agent
  trong roster cấu hình riêng, không dùng tên người/tên dự án trong
  template hay nhãn mặc định.
- Tab kho file (nếu có): hiển thị `path`, `size`, `modified_at`,
  `sha256` và `agent` từ API; SHA-256 dùng để kiểm chứng file, không
  thay thế quyền truy cập hay xác thực.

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
