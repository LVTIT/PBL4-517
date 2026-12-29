# KEVILO · Telegram và thay đổi TCP 8080 ngày 29/12/2026

Refs #35, #36. Related to #41, #43. Giờ Việt Nam (UTC+7).
Hai máy EC2 của nhóm ở cùng vùng AWS. Lịch TCP dùng mã `8b630ce`.
Chỉ bot và phần chia sẻ kết quả được cập nhật thủ công trên EC2 Scanner.

## Kiểm tra bot trong nhóm

| Giờ | Phiên bản | Đối chiếu thực tế |
| --- | --- | --- |
| 09:20:05 | `10f24e5` | Telegram nhận kết quả `/status` với TCP 09:19:32 và HTTPS 09:15:07. |
| 09:20:45 | `10f24e5` | Telegram Desktop tải `KEVILO-TCP-HTTPS.html` (4.294 byte). Có 6 dòng cổng lúc 09:20:37 và 17/17 lượt HTTPS đạt, gần nhất 09:20:08. |
| 09:27:19 | `eb5cc55` | `/scan` trả 80 và 443 OPEN, 22/3000/5432/8080 FILTERED. Mẫu HTTPS 09:25:09 đạt. Lượt định kỳ 09:27:11 vẫn khớp nhật ký. |

SHA-256 tệp Telegram đã tải là `74ecab7a51390d25b76a3ed6ea17e12c41c137edf8ca617d51fc7a1300911198`.
Đã kiểm tra cấu hình nhóm và thành viên bổ sung với phản hồi mô phỏng, không mạo danh người gửi.
Menu của nhóm có sáu lệnh. Xem [hướng dẫn](../../../scanner/README.md#4-telegram-chatops-bot-tương-tác-hai-chiều).

## Cảnh báo từ lịch tự động

Đầu phiên, 8080 không có tiến trình lắng nghe. 3000 và 5432 chỉ lắng nghe trên loopback.
Dịch vụ thử tạm thời nhận kết nối rồi đóng, giới hạn thời gian 5 phút và giới hạn nguồn ở địa chỉ Scanner /32.
Luật 8080 trên nhóm bảo mật web cũng chỉ cho phép địa chỉ đó.

| Giờ | TCP 8080 | Dữ kiện |
| --- | --- | --- |
| 09:32:47 | FILTERED | Trước khi cho phép nguồn Scanner qua nhóm bảo mật, mốc mở 80 và 443. |
| 09:33:52 | OPEN | Máy web ghi nhận kết nối. Telegram báo cổng mới 8080, mã bắt đầu `2a8b1d9e`. Cùng lượt có tin về 22/3000/5432 chưa xác định. |
| 09:34:09 | — | Dừng dịch vụ thử. `ss` xác nhận 8080 đã hết tiến trình lắng nghe. Giữ luật /32 đến lượt kế tiếp. |
| 09:35:01 | CLOSED | Telegram báo đã đóng 8080, mã bắt đầu `0c6db060`. Sau đó thu hồi luật thử. |
| 09:36:10 | FILTERED | Quan sát trở về trạng thái ban đầu. Mốc xác nhận mở còn 80 và 443, không còn tin chờ. |

So sánh toàn bộ mã của hai tin mở và đóng trên Telegram Desktop với [bốn bản ghi đã lọc](audit.jsonl).
Nhật ký dùng UTC. Cả bốn lượt có mã thoát 1 do vẫn còn cổng chưa xác định.
Tình trạng FILTERED riêng lẻ không đủ chứng minh một dịch vụ đã dừng.
Nginx hoạt động, 3000 và 5432 vẫn chỉ lắng nghe trên loopback. HTTPS đạt lúc 09:30:10 và 09:35:11.
Đã đối chiếu mã luật sau khi dọn. Nhóm web giữ ba luật gốc, nhóm Scanner giữ một luật gốc.

## Kiểm thử và giới hạn

- `python -B -m unittest -q scanner.tests.test_kevilo_health` đạt 13/13 trên Windows và Ubuntu của Scanner ở `eb5cc55`. Các kiểm thử này mô phỏng I/O.
- `systemd-analyze verify` kiểm tra unit, `systemctl list-timers` đối chiếu lịch. Kiểm tra hàm băm trước và sau cho thấy service và timer HTTPS, service và timer TCP cùng cấu hình TCP cũ giữ nguyên. Phần xuất kết quả TCP nằm trong drop-in riêng.
- Chưa thử khởi động lại, máy đo ngoài AWS hoặc cảnh báo Discord. Chỉ thử 8080 trong phiên này. Không thay đổi quyền truy cập API hoặc cơ sở dữ liệu. Nghiệm thu nhóm và đánh giá của người phụ trách vẫn chờ.
