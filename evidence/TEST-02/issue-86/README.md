# KEVILO trên AWS ngày 23–24/12/2026

**Kết quả cuối** · [B12 và hướng dẫn ghép báo cáo](B12.md) · [Dữ liệu 290 lượt](observations.csv)
· [Tổng hợp](snapshot-288.json) · [Hai thử nghiệm Telegram](B11.md).
Đã đối chiếu 288/288 mốc chính và 2/2 mốc bổ sung. Các bản tạm bên dưới
ghi lại tiến độ ngày 23/12, không cộng dồn vào kết quả cuối.

Refs #86. Related to #17, #33, #36, #41, #42, #44, #45, #83, #87, #88.
Phần của Lê Viết Thương. Giờ Việt Nam (UTC+7) trừ nơi ghi UTC.
[Bản Word](Thuong-86.docx) · [Ma trận nhóm](../handoff.md) · [Đối chiếu log](../../LINUX-03/README.md).

**Bổ sung sau bản 14:55.** [Kết quả lab cô lập A3, B13 và B15](lab.md)
ghi 33 phép đo, trong đó 24 phép đo chi phí thực tế. [B16](web-release.md)
đối chiếu phiên ẩn danh qua HTTPS trên AWS và chạy lại 17/17 kiểm thử
trên Windows với mã web 601c237. [B11](B11.md) dùng đúng một tin thử.
Số liệu ban đầu bên dưới được giữ để truy vết.

## A9, A10 và B16 — Phạm vi bản phát hành

| Thành phần | Nguồn và thời điểm | Kết quả |
|---|---|---|
| Web | Session Manager, 14:48–14:52. Git HEAD trên máy và git diff --quiet HEAD -- website | 601c2374d3b2ca4b88e00cd33fcd925ee3fde5da, các tệp website được Git theo dõi không đổi. Ubuntu 24.04.5 x86_64, t3.micro, Node 24.21.0, psql 16.16, Nginx 1.24.0 |
| Build web | stat và [hồ sơ kích hoạt](../../UI-01/ec2-checkout-phone-20261019/README.md) | Ngày 19/10, mtime backend dist/server.js 16:28:48, frontend dist/index.html 16:37:29, kích hoạt 16:37:29. Đây là thời gian tệp và kích hoạt, chưa có giờ bắt đầu build hoặc phép so khớp từng byte hôm nay. |
| Web24 | Máy đo riêng t4g.small, Ubuntu 24.04.5 ARM64, SSH xác thực host đã lưu | a9d7e716dafba5ffe888d475d37f542929a0879c, Python 3.12.3, Nmap 7.94SVN. [Khởi tạo và 15 tệp](../../MON-01/web24/README.md) |
| Telegram | Kiểm tra SHA-256 của web24_telegram.py trên máy đo với git show | Khớp 39658a575b8ddfd49ee6a014db777bc01ec74922. Hai timer active và enabled. |
| Bản đối chiếu | Windows, Python 3.12.10, Node 24.11.0, [CI main](https://github.com/LVTIT/PBL4-517/actions/runs/51277567756) | 31909ae4d124190292d91019219fbad8e6c4c741. Phần #85 và #90 trên GitHub không làm đổi phiên bản website hay gói đo đang chạy. |

### Bằng chứng mạng lúc 14:46–14:52

AWS Console Singapore hiển thị hai máy Running, mỗi máy đạt 3/3. Từ máy web
mở Security, đối chiếu VPC và subnet ở Details với Subnet associations của
NACL. Cùng đối tượng trong [hồ sơ tháng 11](../../AWS-04/README.md).
Bảng chỉ ghi phạm vi, không công bố địa chỉ quản trị. Không sửa rule.

| Lớp | Kết quả quan sát | Đối chiếu hai ảnh đợt 1 cách nhau khoảng 5 giây |
|---|---|---|
| SG web, chiều vào | TCP 80, 443 từ mọi IPv4. TCP 22 từ một IPv4 quản trị /32. Không có rule vào cho 3000, 5432, 8080 | 80/443 OPEN phù hợp. 22 FILTERED có thể do nguồn, không biết nguồn cũ có khớp /32 khi đó. SSH trực tiếp hôm nay timeout. |
| SG web, chiều ra | All traffic tới 0.0.0.0/0 | Không suy ra quyền vào từ chiều ra. |
| NACL subnet web | Inbound và outbound đều có 100 Allow all IPv4 rồi * Deny. Đã kiểm tra liên kết subnet | IPv4 khớp 100 trước. Hai ảnh không chứng minh NACL gây FILTERED. |
| ss -lntpH trên web | Nginx trên 0.0.0.0 và [::] cổng 80, 443. Backend MainThread trên 127.0.0.1:3000, postgres trên 127.0.0.1:5432. Không thấy listener 8080 | 3000/5432/8080 FILTERED không xác định được tiến trình. Loopback và SG là hai lớp khác nhau. Không mở cổng để kiểm tra. |

Nginx chuyển /api/ về Express trên loopback. nginx -t đạt. Máy web boot
19/12 lúc 16:37:30 UTC, journal backend có bản ghi lúc 16:37:38 và 16:37:41.
Nginx, pbl4-backend, postgresql đều active và enabled. Đối chiếu
[lần kiểm tra reboot riêng tháng 10](../../LINUX-02/README.md).
Máy đo khởi động lại riêng lúc 15:26:55 theo [biên bản B12](reboot.md).
Lần khởi động backend dưới đây diễn ra trước đó trên máy web.

### Kiểm tra web và thay đổi giữa hai mốc

- 14:48:11, GET / và /api/health qua TLS 1.3 trả 200. Kiểm tra chuỗi tin cậy và tên đích bằng ngữ cảnh TLS mặc định. Chứng chỉ hết hạn 29/12/2026 16:36:08 UTC. snap.certbot.renew.timer active, enabled. Chưa kiểm chứng lần gia hạn kế tiếp.
- 14:51:10, HTTP / trả 308 về đúng HTTPS. HTTPS / và /api/health trả 200, data.status ok và database connected. Phản hồi API có CSP, Referrer-Policy, HSTS, X-Content-Type-Options, X-Frame-Options. Không thấy năm header này trên HTML ở mẫu đó.
- 14:53:38–14:53:40, theo phê duyệt của chủ dự án, tắt chế độ demo quyền đơn hàng và restart riêng pbl4-backend. Xác minh giá trị false trong cấu hình và tiến trình mới, service active. Không sửa mã nguồn, database hoặc timer. Đây là cửa sổ thao tác, không phải số giây downtime.
- 14:53:47 trang chủ 200, 14:53:48 health 200, TLS 1.3, ok và connected. Không suy ra không có gián đoạn giữa hai lượt.

So với bản local, mã web 601c237 có middleware kiểm tra CSRF theo phiên và
giới hạn đăng nhập 10 lần trong 15 phút, bỏ qua thành công. Bản main có
thêm APP_PROFILE và ràng buộc cấu hình lab, thay đổi auth-service,
order-service và login-audit. [B16](web-release.md) xác nhận luồng CSRF
hợp lệ của phiên ẩn danh. Chưa thử đăng nhập, ngưỡng đăng nhập hoặc quyền
đọc/sửa đơn thật trên AWS. Chỉ khẳng định kết quả OWASP
trên môi trường thử ghi trong [ma trận](../handoff.md).

## B12 và B11 — Kết quả tạm thời

**15:30:31** — [183/183 mốc](snapshot-183.json) khớp journal.
[Thử khởi động lại máy đo](reboot.md) đạt, hai timer tự hoạt động và
không lỡ mốc nào. Kiểm tra hai bản sao trước và sau, xác nhận còn đủ
182 tệp cũ và một tệp mới. Chưa đủ 24 giờ.

**15:15:22** — [180/180 lượt](snapshot-180.json) khớp 180 dòng journal.
TCP 443 OPEN và HTTPS OK 180 lần. Không lỗi, thiếu, dở dang hay bất định.
Relay Telegram đã xử lý đến hết chỉ số 179. State 217 byte, audit 49.954
byte. Khoảng thực 53.700,037 giây. Trung vị và p95 của scanner là 69 và
116 ms, của cả lượt là 136,985 và 208,67 ms. Hai mốc 15:10 và 15:15
đều đạt. Không cộng dồn số liệu các bản chụp.

**15:04** — Bản sao lưu tạm lưu riêng tại máy phát triển, SHA-256
`485c0b5e918da6ff4a54accef3b4cd26dd07741517bc2b2dd5ef93c7e3be4472`.
Đọc lại trực tiếp từ tar.gz, xác nhận 177 tệp mốc hoàn tất liên tiếp
và 177 dòng audit khớp detected_at, events, trạng thái cổng, mã thoát.
Tất cả OPEN, health OK. Chưa có mốc bổ sung. Không commit bản sao gốc.
[Thử riêng B11 với một tin Telegram](B11.md) lúc 15:00 trên Windows.

**Cập nhật 14:55:22** — [176/176 lượt](snapshot-176.json), 176 dòng journal
khớp, cả 176 TCP OPEN và HTTPS OK. Slot 174 (14:50) và 175 (14:55)
đều có scanner_exit=0, health=ok, nằm hai phía của lần restart backend.
Cursor Telegram next 176. Chưa có sự cố mới. State 217 byte, audit 48.846
byte, khoảng thực 52.499,978 giây. Hai snapshot lồng nhau, không cộng dồn.

[Snapshot 14:49:56](snapshot-174.json) ghi 174/174 mốc đến hạn trong 288 mốc chính.
Đối chiếu đúng một dòng journal cho mỗi chỉ số 0–173, mã thoát và health
khớp tệp mốc. Không thiếu, dở dang, bất định hay lỗi. TCP OPEN và HTTPS OK
174 lần. Chỉ có INITIAL_SCAN. State 217 byte, audit 48.292 byte.
Khoảng quan sát 51.900,07 giây. Theo từng tệp mốc, thời gian phần scanner
trung vị 69 ms, p95 117 ms, cả lượt 136,475 ms và 209,10 ms. P95 lấy phần
tử thứ ceil(0,95 × n) sau sắp tăng. Không coi thời gian này là độ trễ gửi.

| Mốc thời gian | Đã xác minh | Giới hạn |
|---|---|---|
| Thay đổi | Tắt chế độ demo lúc 14:53:38 | Không phải sự kiện đổi trạng thái 443 hay HTTPS |
| Phát hiện và tạo sự kiện | Có INITIAL_SCAN. Không có sự cố trong 174 mẫu | Không có cặp thời gian thay đổi dịch vụ và phát hiện |
| Gửi | Journal Telegram accepted lúc 00:51:58 cho slot 6. Cursor next 174, không lặp tin trong snapshot | Đây là phản hồi API cho tin khởi tạo, không có giờ người dùng nhận cảnh báo sự cố |
| Nhận | Chưa đo cùng sự kiện với Ninh | B11 để trống. Tính t_phát_hiện trừ t_đổi và t_nhận trừ t_đổi cho cùng ID |

alerts_enabled=false chỉ thuộc scanner gốc. Dịch vụ Telegram riêng đọc tệp
mốc, không đổi baseline. Nếu sự cố bắt đầu và kết thúc giữa hai lần đo,
có thể bỏ sót hoàn toàn. Sau 00:30 ngày 24/12, dùng [quy trình xuất](../../../scanner/systemd/WEB24.md),
đối chiếu đủ 288 lượt và hai lượt bổ sung riêng, kiểm tra khoảng thực ít nhất
86.400 giây và sao lưu. Không chạy bù.

## Đối chiếu kiểm thử #85 và #90

Ngày 23/12, [bản Ninh bàn giao](../../MON-01/issue-85/README.md) dùng
f5d9aa4. Ubuntu đạt 107/107. Windows đạt 106, bỏ qua một ca systemd.
So sánh scanner/tests từ f5d9aa4 đến 31909ae chỉ có thêm
[bảy ca Telegram](../../../scanner/tests/test_web24_telegram.py).
[CI trên 60854c6](https://github.com/LVTIT/PBL4-517/actions/runs/51284879522/job/158421252180)
ghi 114/114 trên Ubuntu trong 1,121 giây. Đây là số ca thử mã nguồn,
tách biệt với số lượt Web24 của a9d7e716.

## A3, B13, B15 — Đối chứng ngoại tuyến

Từ thư mục gốc tại 31909ae, dùng [chương trình thử](offline.py) với dữ liệu tự tạo.
Mọi tệp trạng thái nằm trong thư mục tạm. Không liên hệ đích hoặc gửi tin.

```powershell
python -X utf8 -B -c "import runpy;runpy.run_path('evidence/TEST-02/issue-86/offline.py',run_name='__main__')"
```

[Kết quả và nhãn](offline.json) theo thứ tự tình huống, đầu vào giả lập,
sự kiện kỳ vọng, thực tế, nhóm tính điểm. Nhãn dừng dịch vụ và từ chối
đều cho CLOSED. Loại gói và mất mạng đều cho FILTERED. Chỉ dữ liệu lab
độc lập mới phân biệt được nguyên nhân. Đây là kiểm tra cách Python xử lý
quan sát đã gán nhãn, chưa đo mạng hoặc thay chính sách.

Trong 10 hàng có 1 khởi tạo và 2 bất định bị loại. Bốn thay đổi được
nhận ra trên 4 thay đổi, 0 bỏ sót. Ba trường hợp không đổi đều không báo
đổi cổng, 0 báo nhầm trên 3. SCAN_RECOVERED là phục hồi khả năng xác nhận.
Bộ nhận giả ghi 4 tin cho 6 mốc, gồm khởi tạo, bất định, lỗi công cụ, phục
hồi. Đổi mã nghiên cứu bị từ chối. Đổi nguồn mạng chưa thực nghiệm.

| Số dòng | Thời gian thực µs | CPU tiến trình µs | Đỉnh cấp phát Python byte |
|---:|---:|---:|---:|
| 2 | 1,782 | 1,771 | 533 |
| 10 | 6,720 | 6,771 | 2.263 |
| 100 | 62,546 | 62,500 | 21.541 |
| 1.000 | 623,659 | 625,000 | 216.679 |

Chỉ đo history_lines trên đầu vào đã có. Trung vị 7 lô, mỗi lô 300.000/n
lần gọi. Đỉnh tracemalloc đo riêng một lần. Không đo RSS, Nmap, timeout
hay thông lượng mạng. Không dùng bảng này thay phép đo lab B15.
