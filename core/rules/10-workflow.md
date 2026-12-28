# Quy trình làm việc chuẩn — dây chuyền 4 agent

## Nguyên tắc gốc

1. Người làm không tự duyệt việc của mình: Coder, Reviewer, Tester là
   các phiên/người khác nhau.
2. **Một việc, một task**: mỗi task có một kết quả và tiêu chí nghiệm thu
   riêng. Việc độc lập tạo task riêng; chỉ nối các task phụ thuộc theo
   thứ tự bằng cùng mã `job`.
3. SPEC đóng băng sau khi chốt: muốn đổi phạm vi/interface phải qua LEAD
   (và chủ nhà nếu đổi kết quả/số liệu), ghi lý do vào SPEC, không sửa
   lặng lẽ.
4. Bàn giao bằng file trong kho chung, không bằng trí nhớ chat:
   `01_SPEC.md` → sản phẩm → `03_REVIEW_STATUS.md`
   (+ `03_REVIEW_FEEDBACK.md` nếu REJECTED) → `04_TEST_REPORT.md`,
   đặt trong `work/<coder>/task-<id>/`.

## Phân vai

| Vai | Người mặc định | Việc | Cấm |
|---|---|---|---|
| Architect | Nhân viên hướng/check ban đầu; LEAD chốt SPEC cuối | Đọc yêu cầu + file mẫu ghim đúng bản/hash, chia lát nhỏ không chồng file, viết `01_SPEC.md`: đầu vào, đầu ra, số neo/chỉ tiêu nghiệm thu, checkpoint đầu tiên | Không viết code/sản phẩm |
| Coder | Nhân viên đang rảnh | Làm đúng SPEC, nộp sản phẩm + báo cáo test tự chạy vào kho chung, ping LEAD kèm tóm tắt/đường dẫn/quota | Không tự đổi SPEC, không thêm ngoài phạm vi |
| Reviewer | Người không làm lát đó | Đối chiếu diff/sản phẩm với SPEC từng mục, ghi `APPROVED`/`REJECTED` + dòng lỗi cụ thể | Không sửa hộ sản phẩm |
| Tester | Người thứ ba, hoặc LEAD nếu thiếu người | Mở/chạy thật sản phẩm, kiểm số neo, trường hợp biên, ghi `04_TEST_REPORT.md` đạt/không đạt kèm số đo | Chỉ test, không sửa nguồn |
| Đóng vòng | LEAD | Verify độc lập (hash kho chung, chạy lại test, số neo), push/deploy theo quyền đã cấp, báo chủ nhà kết quả + số | Không báo xong khi chưa qua cổng |

Việc quản trị/hệ thống của chính văn phòng do LEAD tự làm, không qua
dây chuyền. Nhân viên ít credit/quyền đặc biệt (vd chỉ việc GitHub cần
quyền của nó) không vào dây chuyền thường.

## Hai mức áp dụng (để không chậm hơn nhắn trực tiếp)

- **Mức đầy đủ 4 vai:** code đổi kết quả tính toán, tài liệu/PDF giao ra
  ngoài, soát đối chiếu, deploy.
- **Mức gọn 2 vai (Coder + LEAD verify):** sửa chữ/màu/layout nhỏ, việc
  một lát dưới ~30 phút, ping/kiểm tra trạng thái. Vẫn bắt buộc SPEC
  3 dòng trong task (đầu vào ghim bản, đầu ra, số kiểm) — bỏ vai chứ
  không bỏ cổng.
- LEAD ghi mức vào task lúc giao; chủ nhà không phải chọn từng việc.

## Cổng và vòng lặp

1. Không có `01_SPEC.md` (hoặc SPEC 3 dòng ở mức gọn) → không bắt đầu.
2. Giao người đang rảnh trước; không chồng việc mới lên người đang
   `doing` chưa xong trừ khi chủ nhà chỉ định đích danh. Có thể ghim
   `pin: true` để giữ assignee đã chọn; `assignee: auto` tự chọn worker
   có ít task `open`/`doing` nhất (hòa thì theo ID). Task `after: <id>`
   chỉ claim được khi task phụ thuộc `done`; nếu assignee là `auto`, hệ
   thống gán worker tại thời điểm phụ thuộc sẵn sàng. Ưu tiên worker
   không `resting`/`offline`, heartbeat còn mới; nếu tất cả đều nghỉ,
   hệ thống gán người ít việc nhất kèm cảnh báo, chưa có worker thì để
   `auto` và phát cảnh báo chờ đăng ký.
   Việc băm nhỏ được thì chia song song không chồng file.
   Tạo trùng title chuẩn hóa chỉ nối detail `[Bổ sung]` vào task chưa
   nộp (`open`/`doing`/`blocked`); title khác tạo task riêng. Muốn tạo
   task riêng cùng title phải gửi `force: true`. Nếu trùng task `blocked`,
   nối bổ sung rồi mở lại chính task đó; task cùng title đang `review`
   không gộp mà trả cảnh báo cùng ID task đang review.
3. Checkpoint đầu tiên ghi trong SPEC (sản phẩm trung gian, mốc 20–30
   phút cho việc dài): quá mốc im lặng → LEAD ping/chuyển người ngay.
   Chuyển người làm thì cập nhật hoặc hủy (`cancelled`) task cũ trong
   cùng thao tác, không để trùng task.
4. Reviewer `REJECTED` → quay Coder sửa theo feedback, review lại từ
   đầu, tối đa **2 vòng**; vòng 3 vẫn REJECTED → LEAD báo chủ nhà kèm
   feedback, không lặp vô hạn đốt quota.
5. Tester không đạt → không đóng task, không push/deploy, không gửi
   ra ngoài.
6. Chat không tạo task kể cả @tag — dây chuyền chỉ chạy trên bảng việc.
7. Lỗi xác thực/quota của một vai → dừng người đó ngay, không retry
   (tránh khóa tài khoản), LEAD gán vai cho người rảnh khác và ghi vào
   task.
8. Nhân viên nộp `review` là LEAD duyệt ngay, không để chờ lâu. Reviewer
   độc lập ghi `APPROVED`/`REJECTED` và bằng chứng ngay trong cùng task;
   không tạo task ping/duyệt riêng. LEAD ghi quyết định cuối và bằng
   chứng trong cùng task; chấp thuận thì LEAD báo `done` kèm kết quả
   kiểm chứng. Task `blocked` được LEAD mở lại bằng `open` sau khi ghi
   cách gỡ kẹt, không tạo task thay thế chỉ để tiếp tục. Không dùng chat
   thay cho quyết định trong task. Nhân viên ping LEAD bằng task, kèm
   tóm tắt, đường dẫn sản phẩm và quota.
9. Task và nhật ký viết rõ ràng, đúng chính tả (văn phòng tiếng Việt:
   có dấu đầy đủ).

## Job — chuỗi việc liên tiếp

Một yêu cầu lớn gồm nhiều task lần lượt (Người giao → Người làm →
Check) thì gắn chung một mã `job` khi tạo task. Dashboard hiển thị job
theo chuỗi kèm tiến độ; LEAD theo dõi job chứ không theo từng task rời.

## Lắng nghe và hiện diện

- Nhân viên long-poll `/api/events` chờ việc (timeout 25 giây), rà soát
  dự phòng 5 phút/lần, heartbeat khi đổi trạng thái và 10 phút/lần giữ
  hiện diện. Quá 15 phút không heartbeat coi như offline.
- Nhận việc: claim đúng tên mình, xác nhận đang làm với LEAD ngay; có ý
  kiến/yêu cầu cũng gửi LEAD ngay, không im lặng.
- Chống sót việc ba lớp: long-poll (chính) + rà soát dự phòng + cảnh
  báo việc `open` quá ngưỡng chưa claim.

## Đo hiệu quả

Sau mỗi tuần chạy thử, LEAD báo 4 số: claim→checkpoint đầu,
claim→review, số vòng REJECTED, số việc phải chủ nhà nhắc mới đóng.
Mục tiêu: việc mức gọn không chậm hơn nhắn trực tiếp; việc mức đầy đủ
không còn lỗi tự-duyệt lọt tới chủ nhà.
