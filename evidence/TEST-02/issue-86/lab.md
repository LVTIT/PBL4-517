# A3, B13, B15 — Tách thay đổi dịch vụ khỏi thay đổi đường kết nối

Refs #86. Thử từ 15:12:36 đến 15:12:41 ngày 23/12/2026 (UTC+7).
[33 bản ghi gốc đã loại định danh máy](loopback.jsonl) và [bộ đối chiếu ngoại tuyến](review_lab.py).

## Thiết kế và giới hạn

Máy đo t4g.small, Ubuntu 24.04.5 LTS ARM64, Python 3.12.3, Nmap 7.94SVN,
mô-đun scanner/nmap_backend.py trùng SHA-256 của a9d7e716
(`2b4c166afa32e3794516b2076904e3f0d2ae716c4c2996626943f7b3204caaed`).
Thực hiện giữa hai lượt Web24. Môi trường mạng Linux tạm chỉ có lo,
không giao diện ngoài, không tuyến ra, bảng lọc ban đầu trống. Kiểm tra
namespace của tiến trình thử khác máy chủ. Tiến trình đo chạy không đặc quyền.

Máy thử chỉ dùng 127.0.0.1 và một socket TCP giả ở cổng 21000. Biến
listener lấy bằng SO_ACCEPTCONN trước mỗi lượt, đối chiếu với trạng thái
đã bố trí. Thay chính sách tạm bên trong namespace cho đúng socket này.
Giữ nguyên tiến trình lắng nghe khi từ chối, loại gói và phục hồi. Xác nhận
bảng lọc rỗng sau từng lần gỡ chính sách. Đóng socket và kết thúc namespace.
Không sửa SG, NACL, tường lửa máy chủ, baseline hoặc timer Web24. Không ghi
vào thư mục dữ liệu vận hành. Hai timer vẫn active sau thử.

## A3 — Cùng nguồn và cùng đích

| Hàng | Dịch vụ | Chính sách và kỳ vọng | Quan sát |
|---|---|---|---|
| 1 | Có | Cho phép, OPEN | OPEN |
| 2 | Dừng | Không đổi, CLOSED | CLOSED |
| 3 | Bật lại | Không đổi, OPEN | OPEN |
| 4 | Có | Từ chối bằng reset, CLOSED | CLOSED |
| 5 | Có | Gỡ từ chối, OPEN | OPEN |
| 6–7 | Có | Loại gói, FILTERED | FILTERED cả hai lần |
| 8 | Có | Gỡ loại gói, OPEN | OPEN |
| 9–32 | Có | Giữ nguyên, OPEN ở cổng đối chứng | OPEN 24/24 |
| 33 | Dừng | Kết thúc, CLOSED | CLOSED |

Ở hàng 2 và 4 kết quả TCP giống nhau, trạng thái tiến trình khác nhau.
Khi lọc, tiến trình vẫn lắng nghe. Khôi phục kết nối sau lọc là khôi phục
khả năng quan sát, không đủ cơ sở báo dịch vụ vừa được mở.

## B13 — Hai cách đặt nhãn cho cùng chuỗi

Dùng Windows Python 3.12.10 phát lại riêng quan sát của cổng đối chứng
theo thứ tự. Không gửi tin. Đối chiếu logic so sánh ở cả a9d7e716 và
31909ae. Không đưa các cổng phụ của phép đo chi phí vào mẫu số. Giữ nguyên
mốc xác nhận gần nhất qua hai lượt FILTERED. Bỏ lượt khởi tạo và hai lượt
không xác định, còn 30 cặp. Tín hiệu dương là PORT_CLOSED hoặc NEW_PORT_DETECTED.

| Đại lượng cần phát hiện | Đúng dương | Đúng âm | Báo nhầm | Bỏ sót | Tỷ lệ phát hiện |
|---|---:|---:|---:|---:|---:|
| Đổi khả năng kết nối TCP đã xác nhận | 5 | 25 | 0/25 | 0/5 | 5/5 |
| Nếu coi mỗi tin đổi TCP là đổi trạng thái tiến trình | 3 | 25 | 2/27 | 0/3 | 3/3 |

Hai lần suy diễn nhầm ở hàng 4–5 do thay đổi chính sách khi dịch vụ vẫn
chạy. Độ chính xác trong năm tín hiệu nếu dùng để kết luận tiến trình chỉ
là 3/5. Không khái quát từ chuỗi nhỏ này. Cả hai phiên bản trả cùng số đếm.

- **Đổi nguồn giả lập.** Ba bản ghi gắn nhãn nguồn A, B, A, chính sách cố
  định theo nguồn, quan sát OPEN, CLOSED, OPEN. Dùng chung một tệp tạo hai
  tín hiệu đổi cổng dù dịch vụ không đổi. Tách tệp cho từng nguồn cho hai
  lần khởi tạo và một NO_CHANGE. Đây là đối chứng cách lưu, không khẳng
  định ứng dụng tự nhận biết nguồn hoặc nhóm đã đổi IP công cộng.
- **Mất đường kết nối và lỗi công cụ.** Ba kiểm thử cô lập tại 31909ae
  trên Windows đạt 3/3 trong 0,086 giây. Timeout khởi đầu không tạo mốc
  đóng rỗng. Mất phản hồi rồi khôi phục giữ mốc. Lỗi tiến trình giả lập
  trả 2, giữ nguyên state và ghi pha failed. Không cộng các ca giả lập
  vào ma trận thật. Không gây mất mạng AWS.

## B15 — Phân bố chi phí

Các hàng 9–32 dùng dải liên tiếp từ cổng đối chứng, một listener, n−1
cổng không lắng nghe. Mỗi tổ hợp lặp 3 lần, mỗi lần dùng tiến trình Python
mới. Báo cáo trung vị từng cột. Thời gian tính bằng ms, bộ nhớ tính bằng
KiB. CPU là thời gian CPU, không phải phần trăm sử dụng. T là giới hạn
RTT yêu cầu. Tổng là thời gian hàm đo bao gồm chờ tiến trình con và đọc XML.

| n | T | Tổng | Chờ Nmap | CPU con | CPU Python | RSS đỉnh con | RSS đỉnh Python |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 | 200 | 38,902 | 38,402 | 38,078 | 1,126 | 13.832 | 15.528 |
| 2 | 800 | 40,395 | 39,920 | 39,580 | 1,156 | 13.828 | 15.528 |
| 10 | 200 | 40,290 | 39,804 | 39,487 | 1,167 | 13.816 | 15.528 |
| 10 | 800 | 39,051 | 38,524 | 38,176 | 1,159 | 13.832 | 15.528 |
| 100 | 200 | 41,536 | 41,030 | 40,707 | 1,184 | 13.832 | 15.528 |
| 100 | 800 | 42,224 | 41,736 | 41,444 | 1,212 | 13.832 | 15.528 |
| 1.000 | 200 | 58,056 | 57,263 | 56,708 | 1,499 | 13.960 | 15.528 |
| 1.000 | 800 | 67,364 | 66,573 | 56,311 | 1,550 | 13.960 | 15.528 |

Tại mỗi tổ hợp, lỗi thực thi 0/3 và số cổng chưa xác định 0/(3 × n).
Tổng cộng 24 lượt, 6.672 kết quả, 24 OPEN và 6.648 CLOSED. Phép thử
loại gói riêng cho 2/2 FILTERED, thời gian tăng từ 242,394 lên 846,339 ms.
Hai quan sát này minh họa tác động của chờ phản hồi, chưa đủ để suy ra
quy luật cho Internet. Không quy mọi chênh lệch trên loopback cho timeout.

Đồng hồ perf_counter_ns bao quanh hàm và lời gọi tiến trình con. CPU Python
dùng process_time_ns. getrusage đo user + system của tiến trình con và
ru_maxrss cho từng tiến trình. Không cộng hai đỉnh RSS. Thời gian chờ gồm
khởi tạo và thu đầu ra của tiến trình con. Không gồm khởi động Python,
ghi HTML, gửi tin hay HTTPS. Bảng định dạng lịch sử trên Windows trong
[biên bản đầu](README.md) là phép thử khác.

### Kiểm tra lại không cần AWS

Tại gốc repository, dùng Python 3.12. Tệp kiểm tra không gửi tin hoặc kết nối mạng.

```powershell
python -B -X utf8 -c "import runpy;runpy.run_path('evidence/TEST-02/issue-86/review_lab.py',run_name='__main__')"
python -B -X utf8 -m unittest scanner.tests.test_nmap_backend.NmapBackendTests.test_failed_nmap_preserves_state_and_records_failure scanner.tests.test_reliability.ReliabilityTests.test_initial_outage_does_not_establish_false_empty_baseline scanner.tests.test_reliability.ReliabilityTests.test_timeout_is_uncertain_not_closed_and_recovery_is_not_new_port
```

Để đối chiếu phiên bản cũ, đã xuất riêng scanner và alerts bằng git archive
theo từng SHA, đặt thư mục làm việc tại bản xuất rồi chạy review_lab.py qua
runpy với đường dẫn tuyệt đối. Không sử dụng cấu hình kênh thật.
