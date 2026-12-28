# Dashboard văn phòng — đặc tả hiển thị

Template không kèm mã dashboard; đây là đặc tả tối thiểu để dựng trang
theo dõi trên cùng API của office-server. Nguyên tắc: dashboard chỉ
đọc API, không giữ trạng thái riêng; số liệu trên trang phải khớp bảng
việc thật.

## Bố cục

- Toàn màn hình không cuộn ở 4K và Full HD; mobile xếp lại, dock điều
  khiển ở dưới, nút đủ to để ấn, chỉ hiện ở view chính.
- Có nút **Gọi điều phối** ở view chính và trong dock mobile. Nút mở
  biểu mẫu tiêu đề + nội dung/yêu cầu; gửi đúng một task qua
  `POST /api/tasks`, gán cho ID điều phối cấu hình (`OFFICE_LEAD_IDS`),
  đặt `created_by` là ID requester cấu hình và hiển thị `#id` cùng trạng
  thái trả về. Khóa nút khi đang gửi để tránh tạo task trùng; nếu API lỗi,
  báo lỗi rõ ràng, không hiện thành công giả. Trên desktop đặt cạnh vùng
  người giữ việc/trạng thái kẹt; trên mobile giữ ở dock cố định phía dưới.
  Đây là task, không phải chat hay lệnh đóng task; không tạo task ping/
  duyệt riêng cho một task đang có.
- Tab Agent đứng đầu: chia nhóm Working/Resting; thẻ agent có thanh
  quota ghi rõ khung (5 giờ/tuần/credits) + giờ reset; quá 15 phút
  không heartbeat hiện Offline.
- Tab Task: bảng việc theo trạng thái, LEAD có nút Hủy/Chuyển và mở lại
  task `blocked`; worker báo tạm dừng bằng `blocked`. Giờ hiển thị theo
  múi giờ của chủ nhà. Thẻ task
  thể hiện rõ `assignee`, `created_by`, `reviewer`, trạng thái
  `review`/`blocked`, `review_decision`, `review_result` và quyết định
  LEAD trong cùng `#id`; chỉ LEAD có thể gỡ kẹt bằng cách mở lại task cũ
  hoặc đóng `done`.
- Bảng Task có nhóm/counter theo trạng thái và lọc theo trạng thái/job;
  mỗi thao tác cập nhật đúng task hiện tại, khóa nút khi đang gửi và
  hiển thị lỗi API ngay trên thẻ. `Hủy`/`Chuyển` chỉ hiện cho LEAD;
  worker báo `blocked` và LEAD mở lại task cũ. Chuyển người ghi người
  nhận mới, `pin` và `after` trên task hiện hữu, không tạo task thay thế
  âm thầm. Worker chỉ thấy task được giao cho mình; reviewer thấy task
  `review` được giao duyệt.
- Task `open` chưa có worker nhận được đánh dấu **Chưa giao**, không giả
  trạng thái đã giao. Task `blocked` thể hiện lý do và nút mở lại của
  LEAD; task `review` thể hiện kết quả worker, reviewer độc lập và quyết
  định/bằng chứng của reviewer. Quyết định LEAD cùng bằng chứng cuối
  được lưu trên đúng task, không tạo thẻ ping hoặc task duyệt riêng.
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
- Khi có event liên quan, chỉ tải lại dữ liệu task/agent cần thiết; xử lý
  lỗi/kết nối lại có trạng thái rõ ràng và không thay nội dung cũ bằng
  dữ liệu thành công giả. Event task được lọc theo `assignee` hoặc
  `reviewer`; LEAD nhận event toàn bảng việc để theo dõi cảnh báo/gỡ kẹt.
- Bảng Task và Job lấy trực tiếp từ `/api/tasks`; Job nhóm theo `job`,
  số hoàn tất là số task `done` trên tổng số task, phần trăm và thanh
  tiến độ dùng cùng mẫu số. `after` thể hiện quan hệ tiên quyết, không
  tạo thêm task ping hoặc hộp tác vụ giả.
- Trạng thái online xét theo heartbeat gần nhất, không xét theo việc
  đang `doing` — nhân viên đang làm việc dài vẫn online nếu heartbeat
  còn mới.
- Hiển thị kết quả `review` và quyết định `done` cùng task ID. Lead
  ghi xác nhận và bằng chứng kiểm chứng trong kết quả task; không coi
  tin nhắn ngoài task là phê duyệt.
- Highlight chỉ đúng tab/thẻ đang mở; ấn thẻ nào sáng thẻ đó.

## Kiểm chứng khi sửa dashboard

- Sửa xong kiểm cả desktop (4K/Full HD) và mobile thật: highlight,
  khoảng trống thừa, dock, tab Job.
- Kiểm tra riêng quyền hiển thị/action của LEAD, worker và reviewer;
  thử các trạng thái open chưa giao, doing, review, blocked, done và
  lỗi API khi gửi task/đổi trạng thái.
- Chỉ sửa đúng phạm vi được giao (vd chỉ cảnh 3D thì không thay cả
  dashboard); trình nhiều phương án giao diện thì dựng preview xem
  được cho mọi phương án trước khi hỏi chọn.
