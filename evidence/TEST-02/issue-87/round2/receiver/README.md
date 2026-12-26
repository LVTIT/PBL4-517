# Đối chiếu phía nhận trên Telegram Desktop ngày 26/12/2026

Đây là đợt B trên EC2 đo, tách khỏi đợt A lúc 04 giờ và dữ liệu Web24 cũ. Giờ hiển thị quy đổi sang UTC+7. **Chỉ kiểm tra ngoại tuyến** bằng `python -B evidence/TEST-02/issue-87/round2/receiver/verify_receiver.py`. Không chạy lại bộ gửi.

## Nguồn dữ liệu

- Bộ thử của đợt B giữ nguyên nội dung [acceptance.py](../acceptance.py) ở daeb6d5 ngoài việc đổi tiền tố sự kiện từ PBL4-R2-26 thành PBL4-R2B-26. Hàm kiểm tra đọc tệp theo UTF-8, chuẩn hóa xuống dòng LF và đối chiếu SHA-256 với [audit](trial.jsonl) và [lịch sử](history.json). Mã các hàm health, gửi và relay trên EC2 đã đối chiếu lại trước khi thử với [versions.txt](../versions.txt).
- Điểm thử dùng HTTPS vòng lặp trên chính máy đo. Dịch vụ thử trả 200, 503 và 200. Trường TCP trong lịch sử là dữ liệu đầu vào tương thích với relay và không phải phép đo TCP riêng. Đợt B không thay cấu hình trang KEVILO, timer chính hay Security Group.
- [Cảnh báo](desktop-1.json) và [phục hồi](desktop-2.json) chỉ lưu những lần đọc liên quan. Mỗi hàng ghi giờ laptop ngay trước và sau lần đọc giao diện, tính theo ms Unix. Trường `valid` chỉ lần đọc đúng cửa sổ nhóm PBL4-517 Alerts. Nội dung trích từ mục tin của bot trong danh sách Messages, loại phần xem trước của danh sách hội thoại. Giờ ghi trên tin chỉ tới phút. Không lưu hội thoại khác.
- Bốn tệp clock ghi các loạt 10 mẫu trước và sau khoảng quan sát. Ba cột đầu là giờ laptop trước, giờ EC2 và giờ laptop sau yêu cầu, tính theo ns Unix. Hai cột cuối là cận dưới và trên của độ lệch, tính theo ms.

## Cách tính

Trong mỗi loạt, lấy giao các khoảng từ giờ EC2 trừ giờ laptop sau đến giờ EC2 trừ giờ laptop trước. Giả sử độ lệch trong thời gian đo nằm giữa cận dưới nhỏ nhất và cận trên lớn nhất của hai loạt. Cộng thêm sai số 1 ms mỗi phía cho đồng hồ giao diện. Thời gian bắt đầu lần đọc chưa có tin và thời gian kết thúc lần đọc đã có tin tạo hai cận quan sát. Tin không thể xuất hiện trước khi gửi. Lấy cận dưới muộn hơn trong hai mốc này rồi trừ giờ đổi trạng thái trên EC2. Làm tròn ra ngoài đến mili giây.

Phép đo phản ánh sự xuất hiện của mục tin trong giao diện ứng dụng theo các lần đọc, không đo khung hình hiển thị đầu tiên hay thời gian người đọc phản ứng. Mẫu chỉ có một sự cố và một lần phục hồi. Hai mốc API và giao diện có thể khác thứ tự vì Telegram có thể chuyển tin trước khi máy gửi nhận phản hồi.

## Kết quả ngày 26/12, giờ Việt Nam

| Sự kiện | Đổi trạng thái trên EC2 | Đến API | Cửa sổ đọc trên laptop | Khoảng trễ có điều kiện tới giao diện |
|---|---|---:|---|---:|
| PBL4-R2B-26-1, lỗi 503 | 06:18:49,000 | 65,667 s | 06:19:36,489 – 06:22:07,523 | 65,000–200,571 s |
| PBL4-R2B-26-2, phục hồi 200 | 06:23:19,000 | 95,659 s | 06:25:01,297 – 06:25:11,354 | 104,308–114,406 s |

Đợt B chỉ gửi hai tin, mỗi tin một lần. Cả hai phản hồi gửi đều thành công, con trỏ kết thúc ở 3 và tiến trình thử thoát với mã 0. Lần đọc tin lỗi bị gián đoạn do công cụ đọc giao diện ngừng phản hồi. Mốc chưa có tin lấy từ lần kiểm tra nhóm ngay trước đó. Tin phục hồi được thấy trong một lần xem không ghi giờ giữa hai lần đọc có dấu thời gian ở bảng trên. Không suy ra Telegram mất hơn 9 giây để chuyển tin sau xác nhận API vì ứng dụng và công cụ đọc giao diện đều có thể cập nhật chậm.

Bản kiểm tra nhất quán đã phát hiện ba thay đổi thử trên các bản sao tạm gồm sai nội dung HTTP ở tin lỗi, thay xác nhận thành thất bại và đảo thứ tự giờ đọc tin phục hồi. Kiểm tra này không xác thực nguồn gốc bản ghi một cách độc lập.
