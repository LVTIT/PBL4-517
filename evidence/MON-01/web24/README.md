# KEVILO · Chuẩn bị B12 (Refs #86)

Ngày 22/12/2026, máy phát triển Windows, Python 3.12. Nền `6a2e4af`.
Đây là kiểm tra khi chuẩn bị gói, chưa phải kết quả từ EC2 giám sát.

| Kiểm tra | Kết quả | Giới hạn |
| --- | --- | --- |
| Đối chiếu hồ sơ có sẵn | Audit cục bộ kiểm tra được có 7 dòng trong khoảng 41 phút ngày 23/11. Chưa tìm thấy hồ sơ đủ 24 giờ cùng phiên bản trong repo. | Không suy ra tình trạng máy khác của nhóm. |
| `python -m unittest scanner.tests.test_web24 -v` | 5 đạt, 1 bỏ qua do thiếu systemd. Bao gồm mốc UTC, lỗi đo, bất định, đổi boot ID, gián đoạn, khác phiên bản, HTTPS và số đếm 288 + 2. | Mock kết nối và dữ liệu tổng hợp. Không phải reboot hay 290 lượt thực. |
| Git Bash `bash -n scanner/systemd/install-web24.sh` | Đạt kiểm tra cú pháp. | Chưa thực thi cài đặt trên Ubuntu. |
| GET HTTPS `/api/health` từ máy phát triển, 16:55:14 UTC | Hàm `health()` trả `ok`. Xác minh chứng chỉ, HTTP 200, status ok và database connected. | Một lần, không xác nhận SHA website, lịch chạy, dịch vụ sau reboot hay OWASP. |

## Hồ sơ cần bàn giao sau khi chạy

Theo [hướng dẫn vận hành](../../../scanner/systemd/WEB24.md), ghi SHA của gói,
Python/Nmap, nguồn đo, ngày giờ UTC bắt đầu/kết thúc và thời điểm xuất.
Đính kèm bản tổng hợp đã rà soát và đối chiếu journal sau reboot. Ghi riêng
lượt thiếu, gián đoạn, mã 1/2, sự kiện, kích thước và hai mốc bổ sung.
Không tải gói dữ liệu riêng lên GitHub. Nếu chưa đủ thời gian, ghi “tạm thời”.
Độ trễ nhận Telegram/Discord chưa đo. Giữ mở B11 và phần tương ứng của B12.
