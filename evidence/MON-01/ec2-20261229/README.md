# KEVILO · Hai lượt đầu của pbl517-monitor trên EC2 Scanner

Refs #35. Related to #43. Thời gian trong bảng theo UTC+7 ngày 29/12/2026.

Máy EC2 giám sát chạy riêng với EC2 web. Đã kiểm tra danh tính hai máy và phiên bản web `bf99eeb` trước khi bật lịch. Gói lấy từ [8b630ce](https://github.com/LVTIT/PBL4-517/commit/8b630ce0528ef3197478d3e48bbefc63daccea89) gồm 13 tệp và mã bản chạy. Python 3.12.3 và Nmap 7.94SVN. Đã kiểm tra SHA-256 khi chuyển gói, so sánh hai unit với bản gốc và chạy `systemd-analyze verify`. Xem [hướng dẫn vận hành](../../../scanner/systemd/README.md).

| Giờ đo | Quan sát từ EC2 Scanner | Sự kiện | Mã thoát | Tin chờ |
| --- | --- | --- | --- | --- |
| 08:50:49 | 2 OPEN, 4 FILTERED | INITIAL_SCAN và SCAN_UNCERTAIN | 1 | 0 |
| 08:51:59 | 2 OPEN, 4 FILTERED | NO_CHANGE | 1 | 0 |

Hai lượt tự chạy bằng systemd, mỗi lượt có cặp dòng `intent` và `committed` trùng mã lượt trong [bản trích audit](audit.jsonl). Không có phiên SSH của người triển khai trong lúc chờ lịch lần hai. Cổng 80 và 443 kết nối được. Với 22, 3000, 5432 và 8080, chưa thể kết luận mở hay đóng. Mã 1 phản ánh các kết quả chưa xác định. Không thu thập banner.

## Đối chiếu Telegram

Telegram Desktop hiển thị hai thông báo lúc 08:50. Đối chiếu trực tiếp mã trong từng tin với HTML và audit lấy từ máy giám sát.

| Nội dung đã nhận | Mã sự kiện |
| --- | --- |
| Đã lưu baseline | `75d7ff69c4804cb1ae0a9452150216fa` |
| Kết quả quét chưa đầy đủ | `f75d434932db4ac89c8b53f043616f54` |

Đây là các tin của lần lập mốc. Chưa có sự kiện mở cổng mới, kiểm tra Discord hay thử khởi động lại trong phiên này. Cả hai EC2 thuộc AWS. Phần máy đo bên ngoài AWS của #35 vẫn để mở. Không thay đổi máy web. Bản trích bỏ địa chỉ máy, thông tin tài khoản, nội dung riêng tư của nhóm và thông tin xác thực.

## Kiểm tra sau khi bật lịch

- Đến 08:55:12 có bốn cặp audit. Hai lượt sau lúc 08:53:09 và 08:54:18 cùng ghi NO_CHANGE, mã 1, hàng đợi rỗng. Tệp trích chỉ chứa hai lượt đầu.
- 13/13 tệp trên máy trùng nội dung trong gói. Các unit HTTPS và bot có cùng SHA-256 trước và sau cài đặt. Tiến trình bot giữ nguyên PID. Lịch HTTPS ghi mẫu thứ 12 lúc 08:55:03 với kết quả `ok` và không còn tin chờ.
- Hai timer và dịch vụ bot đều `active`, `enabled`. Đã thu hồi luật SSH tạm sau khi kiểm tra. AWS Console xác nhận chỉ còn luật gốc của nhóm bảo mật máy đo.
- Trên Windows với Nmap 7.92, bộ 117 kiểm thử scanner có 114 đạt, 2 bỏ qua và 1 lỗi. Kiểm thử `test_real_nmap_cli_detects_lower_new_port_and_feeds_both_channels` gặp FILTERED ở cổng loopback đã bind nhưng chưa listen, nên lần đầu trả 1. Chạy riêng tái hiện được lỗi. Phân biệt với phép đo trên máy Ubuntu và CI của bản chạy [8b630ce](https://github.com/LVTIT/PBL4-517/actions/runs/52271012668).
