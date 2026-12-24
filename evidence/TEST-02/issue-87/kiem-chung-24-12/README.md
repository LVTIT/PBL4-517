# Kiểm chứng bổ sung ngày 24/12/2026

Refs #87. Đọc cùng Phụ lục F.8–F.9 trang 79–80. Giờ UTC+7 trên Windows, Python 3.12.10. Các phép thử độc lập với EC2. Dữ liệu thử được tạo trong thư mục tạm.

| Hồ sơ | Cách đọc |
|---|---|
| [A6](storage.txt) | Ba thư mục mới, mỗi lần một tiến trình giữ khóa và ghi audit. Dừng tiến trình tại dòng 197 của state_store.py phiên bản d99fc24 sau flush, trước fsync. Kiểm tra tệp cũ, dấu thử, tệp tạm, lấy lại khóa bằng tiến trình mới, phục hồi từ bản sao sau khi làm hỏng JSON thử. |
| [B14](fat.txt) | pyfatfs 1.1.0, ảnh FAT12 giới hạn ở 2.880 sector 512 byte. Giới hạn cấp phát trong vùng dữ liệu của ảnh. Tệp mẫu và bộ ghi của thư viện FAT, chưa thử đầy ổ trên EC2. |
| [A7](receivers.txt) và [dừng sau xác nhận](ack.txt) | T và D là hai định dạng của bộ gửi, máy chủ HTTP cục bộ nhận cả hai. Bộ thử chọn kênh gửi lại. Tạm dừng phản hồi 11 giây trong khi bên gửi chờ 10 giây. Ca sau dùng cờ chờ riêng, dừng tiến trình sau HTTP 204. Đây là kiểm tra cơ chế truyền tin, chưa kiểm chứng hai nhà cung cấp thật. |
| [B11](localui.txt) | Tính bằng ms từ ngay trước khi đóng dịch vụ thử. Mốc check là lúc bắt đầu kiểm tra, detected là khi nhận lỗi từ chối kết nối Windows 10061, created là lúc tạo xong nội dung, ack là khi nhận HTTP 204, ui là sau khi Tk cập nhật và kiểm tra nhãn. [Telegram T3](../B11-87-T3.md) là phép đo độc lập. |
| [A10](build.txt) | Dựng sạch từ f629ff9, kiểm tra bằng verify-local.mjs và đối chiếu từng tệp với [hai manifest lưu ngày 21/12](../local-20261221/README.md). Khoảng thời gian bao gồm cài phụ thuộc và xác minh. Hai dòng frontend và backend trong storage.txt chỉ là kiểm kê thư mục dist cũ của máy trước khi dựng sạch. Không dùng chúng để kết luận phiên chạy #45. |

Gói đối chiếu gồm sáu tệp TXT ở đây, hai manifest, B11-87-T3.md, observations.csv và snapshot-288.json của #86. Đã đọc lại đủ 11 tệp và so từng byte với nguồn. Đây là bản sao minh chứng công khai, không chứa baseline vận hành riêng. Mốc giữ 30 ngày trong F.8 là đề xuất.
