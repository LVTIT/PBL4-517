# KEVILO · B12 trên EC2 riêng (Refs #86)

## Cảnh báo Telegram riêng · 23/12/2026 (giờ Việt Nam)

Đã bổ sung dịch vụ `kevilo-web24-telegram` từ commit `39658a5` trên máy đo
ARM64, đối chiếu SHA-256 của script và hai unit với Git. Giữ nguyên scanner
`a9d7e716`, thư mục đo chỉ đọc đối với dịch vụ mới. Tệp thông tin Telegram
được mã hóa theo máy, thuộc root, quyền 0600. Không lưu bí mật vào hồ sơ.

| Mốc | Kết quả xác nhận |
| --- | --- |
| 00:50 | Mốc 7, 7/7 lượt đến hạn hoàn tất, 0 lỗi. TCP 443 OPEN, HTTPS health OK. |
| 00:51:58 | Lần chạy khởi tạo trên EC2. Journal ghi Telegram chấp nhận tin cho slot 6 (mốc thứ 7). Đã thấy tin xác nhận bật cảnh báo trong nhóm Telegram lúc 00:51. |
| 00:52:20 | Timer tự chạy lại thành công, cùng mốc đo, không ghi nhận gửi thêm. |

Đã thử logic lỗi, phục hồi, chống lặp khi trạng thái không đổi, mốc thiếu,
thử lại khi gửi thất bại và kết thúc lịch bằng dữ liệu giả. Chưa tạo sự cố thật
trên website, chưa có độ trễ nhận tin khi xảy ra lỗi. Tin xác nhận bật chỉ
chứng minh đường gửi Telegram. Không suy ra ChatOps, Discord hay nghiệm thu
24 giờ. [Hướng dẫn vận hành](../../../scanner/systemd/WEB24.md#5-cảnh-báo-telegram-độc-lập).

## Hai lượt tự động đầu tiên · Kết quả tạm thời ngày 23/12/2026

[Bản tổng hợp lúc 00:28 giờ Việt Nam](ec2-start.json) đã bỏ địa chỉ đích
và thêm `audit_extract` chỉ giữ thời gian, sự kiện, mã thoát và số tin chờ.
Nguồn là `summary`, audit và journal của dịch vụ trên EC2 ARM64 (aarch64).
Python 3.12.3, Nmap 7.94SVN. Đồng hồ báo `NTPSynchronized=yes`.

| Giờ Việt Nam | UTC ngày 22/12 | TCP 443 | HTTPS health | Sự kiện audit | Mã thoát |
| --- | --- | --- | --- | --- | --- |
| 00:20 | 17:20 | OPEN | ok | INITIAL_SCAN | 0 |
| 00:25 | 17:25 | OPEN | ok | NO_CHANGE | 0 |

Đã hoàn tất 2/2 mốc đến hạn trong 288 mốc dự kiến. Không có mốc trống,
lỗi hay lượt bất định trong mẫu này. Một sự kiện khởi tạo, không có sự kiện
thay đổi. State 217 byte, audit 648 byte. Timer `enabled` và `active`,
service `Result=success`, `ExecMainStatus=0`. Thư mục dữ liệu có quyền 0700,
baseline, audit và HTML mới nhất có quyền 0600.

**Đối chiếu phiên bản.** EC2 chạy `a9d7e716dafba5ffe888d475d37f542929a0879c`.
SHA-256 của gói lưu cục bộ là
`5ade2e8bbf99e2ea59dfec430bd3fe5a6140f7013ad03bd6cf5243b364ea545c`.
Đã đối chiếu nội dung gói với Git và SHA-256 của cả 15 tệp được cài
(gồm REVISION và hai unit) trên EC2, tất cả khớp. Hai tệp còn lại là hướng dẫn
và script cài đặt. Không có systemd drop-in cho hai unit. [CI lúc đóng gói](https://github.com/LVTIT/PBL4-517/actions/runs/51116239794/job/157849515977)
đạt 72/72 kiểm thử scanner trên Ubuntu. Commit `59e7fab` sau đó chỉ sửa
phụ thuộc backend và tài liệu để xử lý lỗi audit của PR. Không triển khai lại.

**Bàn giao.** Cửa sổ chính kết thúc 00:20 ngày 24/12 giờ Việt Nam. Giữ nguyên
gói và dữ liệu đang chạy. Không chạy service thủ công để bù mốc. Sau 00:30
đối chiếu hai lượt bổ sung, thời lượng thực, số mốc trống và lưu bản sao theo
[runbook](../../../scanner/systemd/WEB24.md). Người phụ trách #86 tổng hợp
kết quả để #87 ghép vào Word. Ghi riêng các thử nghiệm bằng phiên bản #85.
Chỉ quan sát một boot. Chưa kiểm chứng reboot hoặc 24 giờ liên tục.
Gói tắt gửi tin. Kết quả loopback cũ trong Telegram không phải bằng chứng
nhận cảnh báo của đợt này. Máy đo thuộc AWS nên tiêu chí ngoài AWS của #35 còn mở.

## Kiểm tra trước triển khai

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
