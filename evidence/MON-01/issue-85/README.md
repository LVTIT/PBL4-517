# MON · Kiểm chứng sau rà soát #85

[Word bàn giao cho Toàn](Word-issue-85-phan-duoc-giao.docx) ·
[Log unittest cục bộ](scanner-tests-20261223.txt) ·
[Mã kiểm thử](../../../scanner/tests/test_issue85.py) ·
[PR #91](https://github.com/LVTIT/PBL4-517/pull/91)

## A10 · Kết quả ngày 23/12/2026, giờ Việt Nam

Mã scanner: `f5d9aa4855d77159b78824a80290b504f3d7b2a2`. Cùng lệnh
`python -m unittest discover -s scanner/tests -v` từ thư mục gốc.
Mục tiêu: mọi ca phù hợp nền tảng đều đạt. Xem [hướng dẫn chạy](../../../scanner/README.md).

| Giờ | Nền tảng | Kết quả |
| --- | --- | --- |
| 02:41:46 | Windows 11, Python 3.13.7, Nmap 7.993 | 107 ca trong 6,088 giây: 106 đạt, 1 bỏ qua (`test_systemd_units`). Log là luồng stderr của unittest, bỏ khoảng trắng cuối dòng. |
| 02:42:40 | Ubuntu 24.04.5, Python 3.12.16, Nmap 7.94 (gói Ubuntu) | [107/107 trong 0,956 giây](https://github.com/LVTIT/PBL4-517/actions/runs/51152179026/job/157975319897), gồm kiểm tra unit systemd. |

Mốc [7f18f0b](https://github.com/LVTIT/PBL4-517/actions/runs/51125212059/job/157881055296):
66 ca scanner (4 cấu hình, 6 Nmap, 14 an toàn, 13 độ bền, 29 báo cáo) + 6 Web24.
[Bản đầu #85](https://github.com/LVTIT/PBL4-517/blob/0dbc000/evidence/MON-01/issue-85/README.md)
thêm 28 ca. Bản rà soát thêm 7, tổng 107. Trong `test_issue85.py`: lịch sử 7,
đích 5, độ bền 10, hàng đợi 4, ChatOps 4 và RedactionTests 5 (3 che bí mật,
2 A2). Tên từng ca và kết quả nằm trong log; các dòng lỗi giả lập có kết quả `ok`
ở dòng sau. Thời gian chạy bộ test không phải độ trễ thông báo.

## Bảy ca hồi quy bổ sung

| Ca (`test_…`) | Trước | Kết quả sau sửa, trùng kỳ vọng |
| --- | --- | --- |
| `status_separates_open_filtered_and_missing` | `/status` lấy tập mốc làm cổng đang mở | 80 FILTERED, 81 bỏ đo, chỉ 82 xuất hiện trong nhóm mở. |
| `subset_does_not_recover_unmeasured_ports` | Đo 443 có thể gây báo phục hồi cho 80/81 | Chờ xác nhận cả hai, không phục hồi chỉ vì đổi tập đo. |
| `dns_case_and_root_dot_do_not_create_new_baselines` | Viết hoa tạo khóa khác | Với DNS giả, `Owned.invalid.` và `OWNED.INVALID` dùng cùng tên chuẩn. Đổi IP bị chặn trước Nmap. |
| `report_failure_preserves_baseline_and_change_for_retry` | Lỗi báo cáo sau khi nâng mốc | Giữ nguyên byte state, chưa gửi thay đổi mới. Lần sau còn phát hiện đóng 80. |
| `late_audit_failure_identifies_published_state` | Lỗi muộn ghi như lỗi trước lưu | Lỗi ghi `committed` trả 2; `partial` có cùng mã lượt và sự kiện với state. |
| `dns_reset_retains_old_queue_until_acknowledged` | Reset đổi IP loại hàng đợi cũ | Không gửi thì chặn reset; sau thời gian chờ, thử lại đúng mã và đích cũ trước khi chuyển. |
| `polling_rejects_callback_during_command_without_queueing` | Vòng polling bị chặn | Một gói cập nhật giả gồm lệnh và nút. Lệnh chạy, nút nhận báo bận, không có lượt thứ hai. |

## Đối chiếu vận hành

- **A2:** Kiểm tra số đếm trong cả hai HTML: 1 mở, 1 đóng, 0 FILTERED.
  Mẫu 443 và 5432 có mức tra cứu INFO và CRITICAL khác nhau. HTML/Markdown
  không xếp hạng tổng thể; số cổng không chứng minh chính sách thực tế hay CVSS.
- **A4:** OPEN → FILTERED × 2 → CLOSED chỉ có hai lượt bất định. OPEN →
  FILTERED → OPEN phục hồi, không mở mới. Ngưỡng mặc định: lần FILTERED
  liên tiếp thứ ba hoặc tuổi xác nhận OPEN từ 24 giờ khi quan sát FILTERED.
  Thời gian mô phỏng. Bỏ đo tăng bộ đếm thiếu và ngắt chuỗi FILTERED nhưng
  không xóa yêu cầu xác nhận lại.
- **A5:** DNS lỗi/rỗng, nhiều IPv4, ngoài danh sách và đổi IP cùng tên đều
  dừng trước đo. IPv4 trực tiếp dùng mốc riêng. Cùng IP/EIP cấp lại cho máy khác
  không thể nhận biết chỉ bằng TCP. Cần đối chiếu hồ sơ hạ tầng trước reset.
- **A8:** Kiểm tra cả chat và người gửi cho lệnh/nút, chỉ IPv4 cho phép, tối đa
  32 cổng. Mặc định 3 lượt/60 giây mỗi cặp trong một listener. Dùng bí mật giả
  để kiểm tra lỗi notifier, stderr, báo cáo, audit và phản hồi ChatOps.

### A6 và B14 · Trước và sau sự cố

| Trước / nguyên nhân | Thực tế và giới hạn |
| --- | --- |
| Có mốc, lỗi đồng bộ tệp hoặc thay tệp giả lập | Giữ mốc cũ trong các ca lỗi trước thay. Ghi tạm rồi thay nguyên tử từng tệp, không có giao dịch chung. |
| Ghi được `intent`, lỗi lưu state | `failed`, không có `committed`. Có thể đã xuất báo cáo ứng viên; phải đối chiếu audit. |
| Hết chỗ khi mở audit | Trả 2, mốc không đổi. Nếu không ghi được audit cuối sau thay state, kiểm tra `last_scan_id` và `last_events` trước lượt tiếp. |
| JSON hỏng hoặc đang giữ khóa | Từ chối ghi đè hoặc từ chối lượt thứ hai. Thử tranh khóa bằng hai lần mở tệp trong cùng tiến trình, không phải cắt điện hoặc reboot thật. |
| Lưu rồi khôi phục | `.bak` là trước lần ghi, không nhất thiết trước lượt quét. `--restore-backup` sao lưu hiện tại thành `.before-restore.bak`; từ chối nguồn hỏng. |
| 12 snapshot | Giữ 10 theo mtime và tên. Audit có `snapshot_path` và `pruned_snapshots`. Không giới hạn số ngày; muốn xem nội dung đã xóa cần sao lưu ngoài. Audit 1 MiB và hai tệp xoay vòng. |

Độ bền: đồng bộ tệp và thư mục (thư mục trên Linux). Chưa thử mất điện thật.
Tính nhất quán: nếu audit hết chỗ kéo dài, ngay cả `partial` cũng có thể thiếu.
Thay đổi thoáng qua có thể mất trước khi lưu hoặc khi phục hồi bản cũ.

### A7 · Theo mã sự kiện và từng kênh

| Dữ liệu mô phỏng | Kết quả |
| --- | --- |
| Discord được xác nhận, Telegram lỗi | Khi đọc lại state, chỉ thử Telegram. |
| Cả hai lỗi rồi một kênh thành công | Giữ hai kênh rồi loại riêng kênh đã xác nhận. |
| Telegram nhận E rồi timeout | Bộ nhận giả ghi hai lần cùng cặp (E, Telegram) sau backoff. |
| Ngắt sau gửi, nạp lại state | Gửi lại cùng mã; `KeyboardInterrupt` mô phỏng ngắt, không khởi động lại hệ điều hành. |
| Đủ 100 sự kiện | Thử giải phóng chỗ. Nếu vẫn thiếu, không nâng mốc. |

Gửi lại theo nguyên tắc at-least-once khi duy trì state, có lượt chạy tiếp và
kênh phục hồi. Không loại trừ trùng. Không gửi tin thật. Nmap thật chỉ trên
loopback; các ca Web24 dùng dữ liệu thử. Gói EC2 `a9d7e716` do Thương theo dõi
ở #86 là phiên bản riêng, chờ đối chiếu sau 00:30 ngày 24/12. Ninh theo dõi
review PR #91; Toàn ghép báo cáo ở #87. Chưa nghiệm thu AWS, reboot hay độ trễ.
