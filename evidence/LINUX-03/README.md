# Đối chiếu log KEVILO ngày 23/12/2026

Refs #42. Related to #86, #45. Giờ UTC, cộng 7 giờ để đọc theo giờ Việt Nam.
Thương phụ trách hạ tầng. Nhật ký dưới đây được trích theo trường, bỏ địa chỉ,
tên tài khoản, khóa, PID, session, nội dung cookie và chuỗi truy vấn.

## Từ yêu cầu tới log

| Giờ UTC | Nguồn | Kỳ vọng và kết quả quan sát |
|---|---|---|
| 07:45:00 | EC2 đo, slot 173 (lượt 174) | Bắt đầu ở giây 00,525. TCP OPEN và HTTPS OK, kết thúc ở giây 00,641. |
| 07:45:00 | EC2 web, Nginx access.log | GET /api/health trả 200 trong cùng giây. Khớp lịch, chưa có ID tương quan chung để chứng minh duy nhất nguồn. |
| 07:48:11 | Máy phát triển, GET với nhãn KEVILO-86-check | GET / và GET /api/health qua TLS 1.3 cùng trả 200. Log Nginx ghi đúng hai đường dẫn, trạng thái và giây theo nhãn. |
| 07:48 | Máy web qua Session Manager, journal trong boot hiện tại | Nginx 18 dòng, backend 10 dòng. Khi lọc mức err trở lên cả hai cho 0 dòng. Đây là số dòng trong journal, không bao gồm mọi lỗi ứng dụng. |
| 07:52:13–14 | SSH hợp lệ tới **máy đo** | Phiên SSH bằng public key có dòng Accepted publickey trong journal của ssh và /var/log/auth.log. Dùng đồng hồ máy đo, không dùng thời gian máy cá nhân làm chuẩn. |

Đường SSH trực tiếp từ máy phát triển tới **máy web** hết thời gian chờ. Phiên
SSM kiểm tra được tệp /var/log/auth.log và journal nhưng không phải đăng nhập
SSH. Chưa có cặp SSH thành công và log tương ứng trên **web**. Không thay đổi
SG để thử lại. Không gộp kết quả hai máy. Lệnh sudo có thể tự ghi chuỗi tìm kiếm
vào auth.log, vì vậy chỉ đếm dòng có tên tiến trình sshd ở trường chương trình.

## Đọc lại tại máy tương ứng

Dùng cửa sổ thời gian nhỏ. Chỉ xem tại chỗ và trích số đếm hoặc giờ.

```sh
sudo journalctl --utc -u nginx -u pbl4-backend -b -p err --no-pager -q | wc -l
sudo awk '$7=="/api/health" && $4 ~ /23\/Dec\/2026:07:45:/ {print $4,$6,$7,$9}' /var/log/nginx/access.log
sudo awk '$3 ~ /^sshd/ && /Accepted publickey/ {print $1}' /var/log/auth.log | tail -3
sudo journalctl -u ssh --utc -o short-iso --since '2026-12-23 07:52:00 UTC' --until '2026-12-23 07:52:20 UTC' --grep='Accepted publickey' --no-pager -q | cut -c1-25
```

Một lần bắt tay TCP chưa tạo yêu cầu HTTP. Nginx có thể không ghi access log
cho kết nối đó. Khi thiếu dòng GET, kiểm tra thời gian UTC và log đã xoay,
sau đó đối chiếu lỗi TLS, đường dẫn và upstream. Với lỗi 502, xem trạng thái
backend và listener loopback. Với SSH timeout, đối chiếu nguồn được phép,
đường mạng và nhật ký máy đích trước khi kết luận lỗi xác thực.

[Phiên bản, mốc máy đo và giới hạn](../TEST-02/issue-86/README.md)
