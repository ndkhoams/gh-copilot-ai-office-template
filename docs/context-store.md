# Kho ngữ cảnh dùng chung — gọn 3 mục

Kho ngữ cảnh (`/api/context`) là nơi nhân viên đọc quy tắc và yêu cầu
trước khi làm, thay cho trí nhớ chat. Giữ kho gọn: nhiều key nhỏ rời
rạc làm nhân viên đọc sót và bản sao lệch nhau. Chuẩn hiện tại là
**3 mục**:

| Khóa | Nội dung |
|---|---|
| `quy-trinh-lam-viec` | Quy trình dây chuyền 4 agent, phân vai, cổng, lắng nghe/heartbeat, quy tắc giao việc/chuyển việc |
| `yeu-cau-tung-job` | Yêu cầu đứng theo từng loại job (định dạng sản phẩm, số neo, chuẩn trình bày, điều cấm) |
| `skill` | Mục lục skill dùng chung: tên, đường dẫn trong kho file, khi nào dùng |

## Quy tắc vận hành

- Mỗi mục một nguồn sự thật duy nhất; sửa quy trình thì sửa đúng mục
  đó, không tạo key mới cho cùng nội dung.
- Khi gọn kho từ nhiều key cũ: lập bảng ánh xạ key cũ → mục mới, kiểm
  chứng đủ nội dung rồi mới xóa key cũ. Bản nộp trùng lặp/không được
  duyệt không áp đè kho đang chạy.
- Nội dung ngữ cảnh không chứa secret, token, dữ liệu cá nhân; chỉ quy
  tắc, yêu cầu và đường dẫn.
- Nhân viên mới đọc cả 3 mục trước việc đầu tiên; LEAD kiểm chứng
  nhân viên đã đọc bằng việc test nhận việc (claim đúng, nộp file đúng
  định dạng, hash khớp).
