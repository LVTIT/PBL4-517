# A3 · Đối chứng gián đoạn đường kết nối

Refs #45. Related to #86, #44. Ngày 23/12/2026, giờ Việt Nam.
Bổ sung cho [33 lượt cùng nguồn](https://github.com/LVTIT/PBL4-517/blob/7e7d6c2fe568b6b5eb40156498b0fad8e6b3e33c/evidence/TEST-02/issue-86/lab.md).
Không cộng ba lượt mới vào số đo B15 hay cửa sổ Web24.

## Điều kiện

Trên máy đo Ubuntu 24.04.5 ARM64, tạo không gian mạng Linux tạm.
Kiểm tra nó khác không gian mạng máy chủ, chỉ có giao diện loopback.
Không có đường ra mạng ngoài. Dịch vụ giả giữ nguyên một socket tại
127.0.0.1 cổng 21000 đến hết ba lượt. Trước mỗi lượt, đọc cờ giao diện,
kiểm tra SO_ACCEPTCONN và dùng kết nối thông thường với thời hạn 1 giây
làm đối chứng. Không đổi quy tắc lọc. Chỉ thay trạng thái của giao diện
bên trong môi trường tạm. Đóng socket và kết thúc môi trường ngay sau đó.

Phần đo sử dụng Python 3.12.3 và Nmap 7.94SVN dưới tài khoản không đặc
quyền, thời gian chờ cấu hình 200 ms. Kiểm tra scanner/nmap_backend.py
trùng SHA-256 của a9d7e716 trước khi gọi. Đọc thêm state và reason từ
XML gốc rồi chuyển nguyên dữ liệu cho hàm phân tích có sẵn.
[Trích xuất ba kết quả](network-control.txt) ghi UTC sau từng kết nối đối
chứng và trước lượt đo tương ứng. Thời điểm này không phải lúc mất mạng.

## Từ điều kiện đã biết tới kết luận

| Tình huống | Listener | Kỳ vọng | Quan sát Nmap | Diễn giải |
|---|---|---|---|---|
| Ban đầu, 15:52:17 | Có | Kết nối được | OPEN, syn-ack | Đối chứng thành công |
| Ngắt giao diện tạm, 15:52:19 | Có | Không kết nối được | FILTERED, no-response | Kết nối đối chứng trả mã 11, không có xác nhận đóng |
| Phục hồi, 15:52:19 | Có | Kết nối lại được | OPEN, syn-ack | Đo lại được trên cùng socket |

Bảng tổng hợp cả hai đợt lab. Các hàng dưới đây dùng đúng phạm vi quan sát
của mỗi đợt, không dùng cùng một mẫu cho hai nguyên nhân.

| Điều kiện gán nhãn | Còn lắng nghe | Quan sát | Nguồn |
|---|---|---|---|
| Cho phép | Có | OPEN | Đợt 1, hàng 1 |
| Dừng dịch vụ | Không | CLOSED | Đợt 1, hàng 2 |
| Chính sách từ chối | Có | CLOSED | Đợt 1, hàng 4 |
| Chính sách loại gói | Có | FILTERED | Đợt 1, hàng 6 và 7 |
| Đường kết nối bị ngắt | Có | FILTERED | Đợt 2, hàng 2 |
| Phục hồi đường kết nối | Có | OPEN | Đợt 2, hàng 3 |

Trong phép thử này, cả loại gói và mất kết nối đều cho FILTERED.
Kết quả không đủ để phân biệt hai nguyên nhân. Khi xử lý vận hành,
đối chiếu tình trạng giao diện, dịch vụ và chính sách tại cùng thời điểm.
Không suy rộng thành mọi lần mất mạng đều trả FILTERED. Đổi nguồn trong
bài B13 trước đó vẫn là mô phỏng. Không gây gián đoạn mạng thật của AWS
hoặc điều chỉnh quyền truy cập máy chủ.
