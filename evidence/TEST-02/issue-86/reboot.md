# B12 · Kiểm tra tự khởi động trên máy đo

Refs #86. Ngày 23/12/2026 theo giờ Việt Nam (UTC+7).
Mục tiêu là kiểm tra máy đo riêng tự nối tiếp đợt Web24 sau một lần
khởi động lại có kế hoạch. Chủ dự án đồng ý trước khi thực hiện.
Không khởi động lại máy web, không chạy bù, không đổi lịch, mã hoặc cấu hình.

## Trước khi khởi động lại

- Web24 a9d7e716 và dịch vụ Telegram 39658a5. Hai timer đang chạy,
  được cấu hình tự khởi động. Hai dịch vụ theo lượt đều đã kết thúc.
- Lúc 15:26:37 đã sao lưu riêng trên máy phát triển. SHA-256 của bản nén
  `152e8b9cf731a233db90a8e903596d7a2fea6339846e11f9ef7fcf9f4dab059a`.
  Đọc lại 182 tệp mốc và 182 dòng audit. Đối chiếu revision, chỉ số, thời gian
  phát hiện, sự kiện, trạng thái TCP, mã thoát. Một INITIAL_SCAN, 181 NO_CHANGE.
  182 lượt TCP OPEN và HTTPS OK. Không thiếu hoặc dở dang.
- Lúc 15:26:44, summary và journal khớp 182/182. State 217 byte, audit
  50.508 byte. Telegram chờ chỉ số 182. Lượt trước khởi động lại là
  chỉ số 181 lúc 15:25. Lượt kỳ vọng kế tiếp là 182 lúc 15:30.

## Đối chiếu hai lần khởi động

| Giờ Việt Nam | Nguồn | Kết quả |
|---|---|---|
| 15:26:49 | SHA-256 tại máy đo | Ghi nhận riêng mã băm của baseline, audit và cursor Telegram |
| 15:26:55 | Đồng hồ máy đo | Gửi yêu cầu reboot sau khi kiểm tra đúng máy và hai dịch vụ không bận |
| 15:27:05 | uptime -s | Thời điểm bắt đầu phiên khởi động mới |
| 15:27:12 | Journal của hai timer | Cả hai tự chuyển sang hoạt động |
| 15:27:14 | SSH, systemctl và SHA-256 | Mã boot khác, hai timer active và enabled, không có unit failed. Cả ba tệp trùng từng mã băm trước khi đo tiếp |
| 15:27:20 | Journal Telegram | Kết thúc lượt đọc với mã 0, đồng hồ đã đồng bộ |
| 15:30:00,979 | Journal Web24 và tệp 182 | Tự đo sau reboot. TCP OPEN, health OK, NO_CHANGE, mã 0 |
| 15:30:20 | systemctl và cursor | Telegram chạy thành công, chỉ số kế tiếp 183. Vẫn chỉ có lần API xác nhận lúc 00:51:58 |

Bộ đếm lần khởi động trong journal tăng từ một lên hai. Khoảng 17 giây
từ yêu cầu reboot đến lúc hai timer sẵn sàng chỉ mô tả mốc quan sát trên
máy đo. Không dùng khoảng này làm thời gian gián đoạn của website.
[Quy trình đo](../../../scanner/systemd/WEB24.md) và [biên bản AWS](README.md).

## Kết quả sau khi tự đo

[Tổng hợp lúc 15:30:31](snapshot-183.json) có 183/183 lượt khớp journal,
0 lỗi, 0 bất định, 0 thiếu và 0 dở dang. Hai mốc bắt đầu lúc 15:25:00,422
và 15:30:00,979, cách nhau 300,557 giây. Cả hai NO_CHANGE. State 217
byte, audit 50.785 byte, tăng 277 byte tương ứng một dòng mới.

Lúc 15:30:35 đã đọc lại bản sao riêng thứ hai, SHA-256
`da5f7277bf47e0f290e502acae86ffa31b21f595160cb888d6aaeca0c98a5df9`.
Tệp mô tả đợt đo và 182 tệp mốc cũ giữ nguyên từng byte. Nội dung audit
cũ khớp phần đầu của audit sau reboot. Đối chiếu 183 dòng với 183 tệp
của hai phiên khởi động, có một INITIAL_SCAN và 182 NO_CHANGE.
Đạt tiêu chí tự đo tiếp sau reboot. Khoảng thực lúc này là 54.600,524
giây, chưa đủ để chốt 24 giờ.

## Phạm vi

Bài thử dùng khởi động lại bình thường giữa hai mốc khi không có tin chờ
gửi lại. Không chứng minh khả năng phục hồi khi mất điện đột ngột giữa
lúc ghi state hoặc khi hàng đợi còn tin. Các ca ngắt giả lập của Ninh
được ghi riêng trong [hồ sơ #85](../../MON-01/issue-85/README.md).
