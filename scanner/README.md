# External Security Scanner & Anomaly Detector — Issue #10 (SCAN-02)

**Đợt 2 · B12, Refs #86.** [Gói đo KEVILO trong 24 giờ trên EC2 riêng](systemd/WEB24.md)
chỉ theo dõi TCP 443 và HTTPS `/api/health`, tắt banner và gửi tin tích hợp.
Dịch vụ Telegram tùy chọn ở mục 5 của hướng dẫn đọc các mốc đã lưu để báo
lỗi và phục hồi. Không dùng xếp hạng A/A+ để
kết luận bảo mật website. Hướng dẫn bên dưới dành cho scanner tổng quát.

Chương trình phân tích bề mặt tấn công bên ngoài (Attack Surface Management) và giám sát thay đổi cổng theo nhóm **OWASP Top 10 - A05: Security Misconfiguration**:
- **Quét TCP bằng Nmap:** Đo danh sách cổng của một IPv4 bằng TCP Connect. Tên miền được phân giải IPv4 tập trung, kiểm tra allowlist và ghi danh tính `host@ip` vào khóa baseline.
- **Thu thập Banner giao thức (Deep Banner Grabbing):** Thăm dò chi tiết phiên bản HTTP (`Server`, `X-Powered-By`), SSH handshake, PostgreSQL SSLRequest, MySQL packet, Redis PING.
- **Mức tham khảo theo cổng:** Bảng tra cứu ưu tiên kiểm tra (`CRITICAL/HIGH/MEDIUM/LOW/INFO`) theo nhóm cổng. Không có CVSS, Risk score hay xếp hạng tổng hợp A+/F; không kết luận an toàn hay lỗ hổng.
- **Phát hiện thay đổi theo Baseline (Diffing Engine):** Tách trạng thái quan sát gần nhất (`open/closed/filtered/not_measured`) khỏi xác nhận gần nhất từng cổng, chỉ báo thay đổi đã xác nhận so với mốc.
- **Lưu trữ bền:** State ghi atomic + fsync, giữ `.bak` để phục hồi, khóa một tiến trình ghi; audit JSON-lines intent → committed/failed/partial, xoay vòng 1 MiB + 2 bản sao.
- **Hệ thống cảnh báo kép (Dual Alerts) với nút bấm tương tác:**
  - **Discord Webhook:** Rich Embed trực quan kèm Action Row Link Buttons dẫn tới cẩm nang khắc phục AWS Security Group & tài liệu chuẩn OWASP A05.
  - **Telegram Group Bot:** Thông báo định dạng Markdown an toàn kèm Inline Keyboard nút bấm tương tác nhanh.
- **Telegram ChatOps Bot hai chiều:** Module `alerts/bot_listener.py` chạy nền tiếp nhận lệnh điều khiển từ xa (`/scan`, `/status`, `/report`, `/ping`, `/help`), gửi kèm bàn phím nút bấm và gửi trực tiếp file báo cáo HTML/Markdown vào chat.
- **Xuất báo cáo kép (Dual Reporting):**
  - **HTML (`latest.html`):** Tóm tắt thay đổi ở đầu trang, bảng kết quả TCP và hướng dẫn kiểm tra hiển thị trực tiếp. Có bản in A4 và lưu tối đa 10 snapshot.
  - **Markdown Report (`latest.md`):** Tự động sinh báo cáo chuẩn Markdown phục vụ việc sao chép vào báo cáo đề tài/đồ án.
- **Phụ thuộc runtime:** Nmap CLI và Python. Các module Python dùng thư viện chuẩn.

---

## 1. Mối liên hệ giữa Scanner và OWASP Top 10 - A05 (Security Misconfiguration)

Tại sao một công cụ Network/Port Scanner lại thuộc danh mục **OWASP Top 10 - A05**?

Theo tài liệu chuẩn [OWASP Top 10:2021 - A05: Security Misconfiguration](https://owasp.org/Top10/A05_2021-Security_Misconfiguration/):
1. **Mở cổng và dịch vụ không cần thiết:** OWASP A05 chỉ rõ lỗi cấu hình bảo mật xảy ra khi hệ thống để lộ các cổng/dịch vụ không cần thiết ra ngoài Internet (ví dụ: mở cổng cơ sở dữ liệu `5432/PostgreSQL`, `3306/MySQL`, `6379/Redis` hoặc cổng ứng dụng thô `3000/NodeJS`, `8080/Tomcat` thay vì chỉ mở `80/443` qua Reverse Proxy / Cloudflare).
2. **Cấu hình tường lửa / Cloud Security Group lỏng lẻo:** Việc gán nhầm luật Inbound `0.0.0.0/0` trong AWS EC2 Security Group cho các cổng nội bộ là ví dụ điển hình nhất của A05 trên hạ tầng Cloud.
3. **Tiết lộ thông tin phiên bản (Banner Leaking / Information Disclosure):** Việc để lộ phiên bản phần mềm chi tiết qua HTTP headers hoặc SSH banners giúp tin tặc tra cứu mã khai thác (CVE/Exploit) tương ứng, vi phạm nguyên tắc làm cứng hệ thống (Hardening) của A05.

Do đó, **External Scanner** đóng vai trò là công cụ kiểm toán tự động (Automated Audit Tool) nhằm phát hiện sớm các vi phạm thuộc nhóm lỗi **OWASP A05**.

---

## 2. Cấu hình Cảnh báo (Alerts & Tokens)

Tạo file `.env` ở thư mục gốc của dự án (đã có mẫu hướng dẫn tại [`.env.example`](../.env.example)):

```ini
# Cấu hình Discord & Telegram (Issue #10)
DISCORD_WEBHOOK_URL="https://discordapp.com/api/webhooks/your_id/your_token"
TELEGRAM_BOT_TOKEN="1234567890:ABCdefGhIJKlmNoPQRsTUVwxyZ"
TELEGRAM_CHAT_ID="-1001234567890"
```

Kiểm tra kết nối và bắn thử tin nhắn kiểm thử:
```bash
python alerts/notifier.py
```

---

## 3. Hướng dẫn Sử dụng Scanner

### Cài Nmap

- **Windows:** dùng [trình cài Nmap chính thức](https://nmap.org/download.html). Scanner tìm Nmap trên `PATH` rồi trong thư mục cài chuẩn của Windows. Với đường dẫn khác, đặt `SCANNER_NMAP_PATH` trong `.env` theo `.env.example`.
- **Ubuntu:** `sudo apt-get install nmap`. Kiểm tra bản cài bằng `nmap --version`.

Scanner đọc [XML của Nmap](https://nmap.org/book/output-formats-xml-output.html) và ghi `scanner: "nmap"` trong audit của lượt đo thành công. Mỗi lần chạy Nmap có hạn 30 giây. `--timeout` đặt ngưỡng RTT của Nmap trong khoảng 0,1–30 giây (mặc định 1 giây) và timeout đọc banner. Kết quả thiếu định danh cổng được ghi `filtered` (chưa xác định).

### 3.1. Quét cơ bản & Khởi tạo Baseline:
```bash
# Quét danh sách port phổ biến (22, 80, 443, 3000, 5432, 8080)
python scanner/scan.py 127.0.0.1

# Chỉ định cổng cụ thể
python scanner/scan.py 127.0.0.1 --ports 22,80,443,3000,5432,6379

# Reset mốc Baseline ban đầu cho mục tiêu (sao lưu bản cũ vào .reset.bak/.bak)
python scanner/scan.py 127.0.0.1 --reset-baseline

# Phục hồi state đã hỏng từ <state>.bak sau khi kiểm tra toàn vẹn; bản hiện tại được giữ ở .before-restore.bak
python scanner/scan.py 127.0.0.1 --state-file .local/runtime/scanner.state.json --restore-backup
```

### 3.2. Quét mục tiêu Cloud / AWS EC2:
```bash
python scanner/scan.py <EC2_PUBLIC_IP> --ports 22,80,443,3000,5432,8080
```

### 3.3. Chế độ Giám sát liên tục (Watch Mode / Daemon):
Tự động quét lặp lại định kỳ mỗi `N` giây. Khi phát hiện thay đổi trạng thái cổng (mở thêm hoặc đóng lại), cảnh báo sẽ được kích hoạt tức thì:
```bash
python scanner/scan.py 127.0.0.1 --watch 30
```

### 3.4. Chế độ Im lặng (Local Validation không bắn Bot):
```bash
python scanner/scan.py 127.0.0.1 --no-alert --state-file .local/runtime/local-check.state.json
```

`--no-alert` vẫn cập nhật baseline và báo cáo. Dùng file state riêng cho lần thử
để giữ mốc so sánh của lịch giám sát.

### 3.5. Demo với website KEVILO local

Mở PostgreSQL và Express theo [hướng dẫn chạy website](../website/README.md#local-nhanh-tren-windows).
Chờ API `http://127.0.0.1:3000/api/health` báo kết nối database. Để Vite dừng
trong lần quét đầu. Mở PowerShell ở gốc repo và dùng thư mục mới cho mỗi lượt demo.

```powershell
$demo = '.local/reports/website-demo-' + (Get-Date -Format 'yyyyMMdd-HHmmss')
$env:PBL517_REPORTS_DIR = $demo
python scanner/scan.py 127.0.0.1 --ports 3000,5173,55432 --state-file "$demo/baseline.json" --no-banner --no-alert
```

Lần đầu, `3000/tcp` (Express) và `55432/tcp` (PostgreSQL) được ghi vào mốc.
Bật Vite, chờ `http://127.0.0.1:5173` tải được rồi chạy lại **cùng lệnh với cùng file mốc**.
Scanner ghi mới mở `5173/tcp`. Quét thêm một lần để thấy `NO_CHANGE`.
Dừng Vite bằng Ctrl+C ở terminal frontend rồi quét để xác nhận đóng `5173/tcp`.
Bật Vite và quét lại để xác nhận mở thêm lần nữa.

Để gửi tin thật, chạy từ **lần đầu** với thư mục mốc mới, bỏ `--no-alert` và
dùng kênh thử đã cấu hình. Xem HTML trong thư mục demo. Khi thử bằng bot local
đã cấu hình đích `127.0.0.1`, dùng `/scan 3000,5173,55432` rồi `/report`.
[Bằng chứng demo](../evidence/MON-01/website-demo-20261128/README.md).

---

## 4. Telegram ChatOps Bot tương tác hai chiều

### Bot của nhóm trên EC2 Scanner

Chỉ tài khoản có trong danh sách được phép mới gọi được lệnh trong nhóm đã cấu hình.
Gửi lệnh nguyên văn hoặc chọn lệnh kèm tên bot trong menu nhóm.

| Lệnh | Kết quả |
| --- | --- |
| `/status` | Lần đo định kỳ gần nhất của 6 cổng TCP và HTTPS. Mỗi phần có giờ đo riêng. |
| `/report` | Tệp `KEVILO-TCP-HTTPS.html` gồm bảng 6 cổng gần nhất và tối đa 288 mẫu HTTPS. |
| `/scan` | Đo ngay TCP 22, 80, 443, 3000, 5432 và 8080 trên KEVILO. Kèm mẫu HTTPS định kỳ gần nhất. |
| `/health` | Gọi HTTPS `/api/health` ngay. |
| `/ping`, `/help` | Xác nhận bot đang trả lời hoặc xem hướng dẫn. |

Bot nhận `/scan` không tham số. Hai lượt theo yêu cầu cách nhau ít nhất 30 giây trong nhóm.
Chỉ lượt tự động mới cập nhật mốc so sánh và gửi cảnh báo thay đổi cổng.
Vì vậy `/report` ngay sau `/scan` có thể hiển thị giờ đo TCP sớm hơn.
`FILTERED` nghĩa là chưa xác định được cổng mở hay đóng.
Xem [cách vận hành trên EC2](systemd/README.md#kevilo-telegram-on-ec2-scanner).

### Listener dùng cho cấu hình chung

Phần dưới mô tả `alerts/bot_listener.py`. Không chạy thêm listener này bằng token của bot EC2.

Hệ thống cung cấp một Bot Listener chạy ngầm qua giao thức Long Polling của Telegram Bot API. Người quản trị có thể tra cứu và kích hoạt quét trực tiếp từ nhóm chat:

Khởi động Bot Listener:
```bash
python alerts/bot_listener.py
```

ChatOps yêu cầu **đồng thời** đúng `TELEGRAM_CHAT_ID` và ID người gửi nằm trong
`TELEGRAM_ALLOWED_USER_IDS` (danh sách số phân cách bằng dấu phẩy). Mặc định danh
sách người gửi rỗng nên bot từ chối khởi động; tin nhắn/callback thiếu sender, sai
chat hoặc sai người dùng không được thực thi hay phản hồi. Các alert tự động của
scanner không phụ thuộc danh sách người dùng ChatOps.

Đặt `SCANNER_TARGET` làm IPv4 mặc định và liệt kê từng IPv4 được phép trong
`SCANNER_ALLOWED_TARGETS` (mặc định chỉ `127.0.0.1`). Lệnh từ xa không nhận hostname
hoặc CIDR và giới hạn 32 port/lần; CLI scanner vẫn hỗ trợ hostname theo phạm vi
được người vận hành cho phép. Nút quét dùng target mặc định này, không tự quét
loopback của VM thay cho EC2. `/scan` bỏ qua banner để giữ thời gian xử lý hữu hạn.

Nếu dùng cùng VM với timer, cấu hình `SCANNER_STATE_FILE` trỏ tới state của timer;
`/scan` và `/status` cùng dùng file đó và quyền runtime phải đọc/ghi được thư mục.
Xem tên biến tại [`.env.example`](../.env.example); giữ cấu hình thật ngoài Git.

Các lệnh tương tác hỗ trợ:
- `/scan [target] [ports]`: Quét IPv4 trong allowlist (mặc định: `SCANNER_TARGET`); `/scan 80,443` chọn port trên target mặc định.
- `/status`: Chỉ liệt kê cổng có quan sát OPEN ở lượt mới nhất trong nhóm đang mở. FILTERED, stale, không đo và số cảnh báo chờ được ghi riêng. Listener giữ khóa trước khi giao `/scan` cho một luồng nền, tiếp tục nhận lệnh và từ chối yêu cầu quét khi bận (kể cả nút bấm).
- `/report`: Gửi `latest.html` và `latest.md` dưới dạng tài liệu Telegram. Nút **Báo cáo** hiện phản hồi khi bắt đầu gửi. Nếu một file thất bại, bot nêu tên file đã gửi và tên file chưa gửi được.
- `/ping`: Kiểm tra độ trễ và tình trạng sẵn sàng của ChatOps Bot.
- `/help` (hoặc `/menu`, `/start`): Xem hướng dẫn sử dụng, giới hạn an toàn và danh sách lệnh.

Bot cũng đăng ký menu lệnh với Telegram, gửi bàn phím nút bấm cho các hành động thường dùng
(quét lại, quét web/DB, baseline, báo cáo, ping, trợ giúp) và dùng đúng một hàng đợi
lệnh cho cả tin nhắn lẫn callback. Mọi lệnh và callback đều kiểm tra đồng thời chat và người gửi.
`/scan` chỉ chạy một lượt tại một thời điểm (yêu cầu đồng thời bị từ chối), mặc định giới hạn
3 lượt/60 giây cho mỗi cặp `(chat, user)`; đổi bằng `CHATOPS_SCAN_LIMIT` và
`CHATOPS_SCAN_WINDOW_SECONDS` (phải là số nguyên dương). Token/webhook được che `[redacted]`
trong log, phản hồi lỗi, audit, báo cáo và state.
Trên Discord, hai nút tài liệu là link button; webhook tự thêm `with_components=true`
(giữ nguyên `thread_id` và chờ server xác nhận) vì incoming webhook mặc định bỏ qua
`components`. ChatOps không suy ra cổng timeout/filtered là đã đóng và không tự đổi
AWS Security Group.

---

## 5. Báo cáo & Bằng chứng Kiểm định (Reports & Evidence)

Hệ thống tự động đồng bộ hóa hai dạng báo cáo tại thư mục báo cáo (mặc định `.local/reports/scanner/`, đổi bằng `PBL517_REPORTS_DIR`):
1. **`latest.html`:** Báo cáo tự chứa, xem được khi offline. Đầu trang nêu thay đổi và số cổng theo từng kết quả TCP. Bảng phân biệt kết quả kết nối lần này với thay đổi so với mốc đã lưu; cổng `filtered` hiển thị kèm lần xác nhận gần nhất và cổng `not_measured` ghi rõ "Không đo" thay vì suy ra đóng/mở. Trên màn hình rộng, **Việc cần kiểm tra** và **Mã sự kiện** (khi có) nằm cạnh bảng. Trên điện thoại, các phần xếp dọc. **Chi tiết cổng mở** hiển thị mức tham khảo theo cổng, hướng dẫn và banner nếu đã thu thập. Dùng **In / Lưu PDF** để in A4.
2. **`latest.md`:** Cùng trạng thái, thời điểm và mã sự kiện ở dạng văn bản để trích vào báo cáo đồ án.
3. **Lưu trữ Snapshot:** Mỗi khi có sự kiện `NEW_PORT_DETECTED` hoặc `PORT_CLOSED`, hệ thống lưu `audit_<UTC>_<event>_<monotonic_ns>.html`, giữ tối đa 10 bản mới nhất; bản cũ bị xóa và tên chúng nằm trong `pruned_snapshots` của audit. Không có hạn theo thời gian ngoài giới hạn 10 bản. Audit `committed` ghi `snapshot_path` để truy vết.

Mục **Mã sự kiện** trong HTML dùng để đối chiếu tin Discord, Telegram và trường
`events` của audit. Một lượt có thể ghi cả cổng mới và cổng vừa đóng.
Audit dạng JSON-lines ghi `intent` (`SCAN_PENDING`, có `scan_id`) trước khi đo và `committed`
(có `scan_id`, `events`, `event_ids`, `snapshot_path`) sau khi state/report lưu xong; lỗi ghi
`failed`/`SCAN_FAILED` hoặc mã DNS/allowlist. Nếu đã thay state nhưng bước sau lỗi,
scanner thử ghi `partial` kèm sự kiện. Khi audit không ghi được, kiểm tra `last_scan_id`
và `last_events` trong state trước khi chạy lại.

Khi một lần quét thất bại (Nmap, DNS, state/lock hoặc lỗi cấu hình) và không bật `--no-alert`,
scanner ghi đè `latest.html`/`latest.md` bằng **trang lỗi** (`generate_error_report`). Trang này
nêu lý do, việc cần kiểm tra và những gì nó **không** kết luận, để người xem không đọc nhầm
báo cáo cũ hoặc tưởng lần quét vừa rồi đã thành công.

Báo cáo quét thành công cũng không tự nhận "an toàn": nếu có cổng `timeout/filtered`, banner
trạng thái chuyển sang cảnh báo chưa đầy đủ; nếu không thấy cổng mở, báo cáo vẫn ghi rõ đó chỉ
là phạm vi quét cổng, không phải kiểm thử toàn diện ứng dụng, TLS hay phân quyền.

Toàn bộ bộ bằng chứng thực nghiệm đạt chuẩn kiểm thử cho Issue #10 được lưu trữ tại [`evidence/SCAN-01/`](../evidence/SCAN-01/).

---

## 6. Bảng tra cứu mức tham khảo theo cổng (không phải CVSS)

| Cổng | Dịch vụ (gợi ý theo cổng) | Mức tham khảo | Ghi chú kiểm tra |
| :---: | :--- | :---: | :--- |
| **5432, 3306, 6379, 27017** | Cơ sở dữ liệu | CRITICAL | Đối chiếu quyền truy cập dữ liệu và giới hạn nguồn kết nối. |
| **3000, 8000, 8080** | Backend/Reverse proxy | HIGH | Kiểm tra dịch vụ nội bộ và cấu hình reverse proxy. |
| **21, 23** | Truyền tệp/Telnet | HIGH | Xác minh giao thức và yêu cầu mã hóa (Telnet không mã hóa). |
| **22, 3389** | Quản trị từ xa | MEDIUM | Kiểm tra giới hạn nguồn truy cập quản trị. |
| **80, 443** | Web công khai | INFO | Đối chiếu chính sách web, chuyển hướng HTTPS và chứng chỉ riêng. |
| Cổng khác | Chưa rõ | LOW | Đối chiếu tiến trình bằng `netstat -tlpn` hoặc `ss -tlpn` trên máy chủ. |

Đây là bảng tra cứu của nhóm để xếp thứ tự kiểm tra, không có công thức CVSS,
không cộng điểm tổng hợp và không kết luận lỗ hổng hay mức an toàn. Cùng một tập
cổng mở có thể có chính sách khác nhau giữa các môi trường; kết quả TCP chỉ xác
nhận khả năng kết nối tại thời điểm đo. Banner là bằng chứng tham khảo, không xác
nhận quyền truy cập.

---

## 7. Các Sự kiện Cảnh báo (Event Types)

| Sự kiện | Điều kiện kích hoạt | Hành động của Hệ thống |
| :--- | :--- | :--- |
| **`INITIAL_SCAN`** | Lần đầu quét một host (hoặc dùng `--reset-baseline`) | Ghi nhận mốc Baseline. Gửi thông báo khởi tạo thành công tới Discord & Telegram. |
| **`NEW_PORT_DETECTED`** | Phát hiện cổng mới mở thêm ($P_{\text{mới}} = P_{\text{hiện tại}} \setminus P_{\text{baseline}}$) | Cập nhật Baseline. Gửi cảnh báo có mức tham khảo theo cổng và nút hướng dẫn kiểm tra; không có điểm CVSS/tổng hợp. |
| **`PORT_CLOSED`** | Kết nối TCP tới cổng bị từ chối rõ ràng | Cập nhật Baseline và cảnh báo đóng cổng; không suy ra các cổng còn lại hay ứng dụng đã an toàn. |
| **`NO_CHANGE`** | Trạng thái cổng không đổi so với Baseline | Cập nhật thời gian quét. **Im lặng hoàn toàn** (tránh gây phiền nhiễu cho nhóm chat). |
| **`SCAN_UNCERTAIN`** | Có cổng timeout/filtered hoặc danh sách cổng chưa xác định thay đổi | Gửi cảnh báo "kết quả chưa đầy đủ"; không coi các cổng đó là đã đóng. |
| **`SCAN_RECOVERED`** | Toàn bộ cổng chưa xác định trong `unresolved_ports` đã được đo lại OPEN/CLOSED và không còn cổng bất định | Bỏ qua cổng trong một lượt không chứng minh phục hồi. |
| **`PORT_CONFIRMATION_STALE`** | Cổng từng xác nhận `OPEN`, nay `FILTERED`/timeout ≥3 lượt liên tiếp hoặc ≥24 giờ kể từ lần xác nhận | Cảnh báo một lần theo chuyển trạng thái stale; không kết luận cổng đang mở hay đã đóng. |



## Reliability and local verification — Refs #35, #43, #44

`open` means a TCP connection succeeded; `closed` means an explicit refusal.
`filtered`/timeout is uncertain and never confirms a closed port. Previously open
ports remain in the baseline until a confirmed refusal. `SCAN_UNCERTAIN` and
`SCAN_RECOVERED` describe monitoring uncertainty/recovery, not vulnerability fixes.
A new host with only uncertain results does not establish an empty baseline.

State writes use an atomic replace and a single-writer OS lock. Malformed state
fails visibly; preserve the damaged file and restore a known-good backup rather
than resetting the baseline automatically. The state record includes a durable
alert outbox: failed channels retry after 10 seconds with exponential backoff up
to 300 seconds; successful channels are removed. At most two due events are
attempted per scan and the queue is capped at 100. Due events are selected before
applying that limit, so backoff entries do not block later due events. If a change
would overflow the queue, delivery is retried against the old baseline first;
if space is still insufficient the scan fails without advancing that baseline.
The two-event budget includes these recovery attempts. Delivery is at-least-once: a crash after remote
acceptance but before local acknowledgement can duplicate a message. Missing
credentials mean that channel is not enabled. `--no-alert` never sends or enqueues
new alerts; it preserves existing pending events. No tokens enter the outbox.

Exit codes: 0 = conclusive observations with no pending delivery, 1 = uncertain
observations or pending delivery, 2 = Nmap, configuration, state, lock, DNS or audit failure.
JSON-lines audit is stored beside state as `<state-file>.audit.log`, rotated at
1 MiB with two backups. Audit write/rotation errors propagate as a failed scan;
outbox metadata/payload are validated before baseline changes. Legacy baseline
files without an outbox remain supported. Reports can use `PBL517_REPORTS_DIR`;
port reference levels are local lookup guidance, not a validated CVSS assessment
or proof of a CVE.

Name resolution happens once per scan through IPv4 `getaddrinfo`: no IPv4 answer is
`DNS_FAILED`, multiple A records are `TARGET_MULTIPLE_ADDRESSES`, and any resolved
address outside `SCANNER_ALLOWED_TARGETS` (or an out-of-scope literal) is
`TARGET_OUT_OF_SCOPE`. All fail closed with exit 2 and preserve the existing state.
Hostname baselines use `host@ipv4` (lowercase IDNA, ignoring the final DNS dot); when the resolved IPv4 changes the scan stops with
`TARGET_IDENTITY_CHANGED` until `--reset-baseline` retires the old identity key.
Reset retries due alerts with the original identity and refuses to retire a nonempty
queue. Retry reset after backoff with working channels; `--no-alert` cannot drain it.
ChatOps accepts only allowlisted IPv4 literals, never hostnames or CIDR.

Reports are written before the new state and before sending new alerts. A report
write failure preserves the baseline. These files are not one transaction: a state
failure can leave a candidate report without a `committed` audit row. After state
replacement, delivery or final audit I/O failures return 2 and attempt a `partial`
row. Check `last_scan_id`, `last_events`, and pending alerts before retrying;
an unavailable audit may leave only `intent`. A crash after delivery can duplicate
the same event on retry. Keep the state and audit together for reconciliation.

Per-port state keeps `last_observed_*` separate from `last_confirmed_*`. A port
confirmed OPEN that is then observed FILTERED becomes stale after
`SCANNER_STALE_UNCERTAIN_RUNS` (default 3) consecutive uncertain scans or
`SCANNER_STALE_HOURS` (default 24) since its confirmation; `PORT_CONFIRMATION_STALE`
alerts once on that transition and clears after confirmation. A port missing from
the measured list is recorded as `not_measured`, never inferred as closed.
`--restore-backup` restores the validated `<state>.bak` after copying the current file
to `.before-restore.bak`.

Run `python -m unittest discover -s scanner/tests -v` from the repository root after installing Nmap.
The suite runs Nmap against local TCP listeners and simulates alert delivery.
[Ubuntu VM scheduler template and acceptance steps](systemd/README.md).

## Mã nguồn tham khảo — Refs #35

| Nguồn | Phần áp dụng |
| --- | --- |
| [PortQatyran `5573869`](https://github.com/LaggerIsME/PortQatyran/blob/5573869/network_scanner/scripts/passive_mode.sh) | Quét Nmap định kỳ và phát hiện cổng mới qua baseline. PBL4-517 dùng TCP Connect, đọc XML và so sánh tập cổng bằng bộ quản lý baseline đã có. Bài kiểm thử bao gồm trường hợp cổng mới có số nhỏ nhất. |
| [NetAlert 2.0 `1ffa8fd`](https://github.com/NSM-Barii/NetAlert-2.0/blob/1ffa8fd/monitor.py#L350-L360) | Đối chiếu cách chuyển sự kiện thành thông báo Discord Webhook. Notifier hiện có nhận sự kiện TCP với IP, cổng, thời điểm và mã sự kiện. |
| [telegram-port-scanner-bot `bfe46bc`](https://github.com/yoneshmurugan/telegram-port-scanner-bot/blob/bfe46bc/script.py#L40-L76) | Đối chiếu cách đưa kết quả Nmap vào Telegram. ChatOps của PBL4-517 đọc cùng baseline và báo cáo qua `/status` và `/report`, đồng thời áp dụng danh sách IP được phép cho `/scan`. |
