# Kịch bản 10 phút · KEVILO local

**Mở đầu.** “Nhóm đối chiếu bốn cơ chế phòng thủ trên dữ liệu local. Các kết quả trình bày hôm nay lấy từ báo cáo đã lưu. Với mỗi lỗi, nhóm sẽ giải thích nguyên nhân, vị trí sửa và bằng chứng cho thấy chức năng hợp lệ vẫn hoạt động.”

Dùng [bảng đối chiếu](audit.md) để trình bày. Số hình dưới đây dùng để tra cứu nội bộ. Chỉ trình chiếu tài liệu đã được nhóm duyệt về thông tin nhạy cảm.

| Thời gian | Nội dung trình bày | Điều cần nói rõ |
| --- | --- | --- |
| 0–1 phút | Phân biệt hướng dẫn sử dụng Burp với báo cáo kết quả. | Bài danh mục minh họa công cụ. Phần hồi quy và quan sát trình duyệt có nguồn riêng. |
| 1–3 phút | **IDOR** · Hình 3.1–3.20. Giải thích vì sao backend kiểm tra quyền trên từng đơn. | Sau vá có đối chứng quyền đọc. Kết quả sửa và hủy được ghi ở mức API, còn thiếu hai ảnh Burp tương ứng. |
| 3–5 phút | **SQL Injection** · Hình 3.21–3.28. Giải thích cách bộ lọc tách dữ liệu khỏi cú pháp truy vấn. | Báo cáo có đối chứng tìm kiếm hợp lệ. Biến thể UNION chỉ có nguồn hồi quy. |
| 5–7 phút | **Stored XSS** · Hình 3.29–3.35. So sánh cách trình duyệt hiển thị cùng nội dung đã lưu. | Căn cứ về thực thi đến từ trình duyệt và DOM. Còn thiếu minh chứng HTTP từ Burp. |
| 7–9 phút | **Giới hạn đăng nhập** · Hình 3.36–3.41. Phân biệt kiểm tra danh tính với giới hạn tần suất. | Có đối chứng đăng nhập hợp lệ. Kết quả chỉ phản ánh môi trường local. |
| 9–10 phút | Tổng kết phạm vi và các khoảng trống trong minh chứng. | A05 thuộc phần giám sát hạ tầng riêng. CI và nghiệm thu trình bày được theo dõi độc lập. |

**Câu kết.** “Bốn nhóm lỗi đã có kết quả được ghi nhận. Mức độ minh chứng khác nhau giữa các chức năng. Nhóm phân biệt kết quả Burp, kết quả trình duyệt và kiểm thử tự động để không kết luận vượt quá dữ liệu hiện có.”

Khi có câu hỏi về mã nguồn, dùng [bản giải thích nguyên nhân và cách vá](labs.md).
