# KEVILO · Đo dịch vụ web trong 24 giờ trên EC2 riêng

Refs #86, liên quan #83, #35, #43. Gói dành cho Ubuntu Server 24.04 LTS
mới, độc lập với máy web. Chỉ dùng khi nhóm vẫn quản lý **52.221.157.206**.
Mỗi lượt gọi scanner hiện có cho TCP 443, bỏ banner, không gửi thông báo,
sau đó GET HTTPS `/api/health` có kiểm tra chứng chỉ, không theo redirect.
Không cần Docker, Node, database, GitHub token, bot hoặc file `.env` trên máy đo.
Không cài đồng thời timer mẫu `pbl517-monitor` cho bài đo này.

## 1. Chuẩn bị EC2 và gói cài

1. [Tạo EC2](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/EC2_GetStarted.html)
   tên `kevilo-web24`, region Singapore, Ubuntu Server 24.04 LTS.
   Chọn ARM64 cho dòng T4g hoặc x86_64 cho T3. [Hai lượt đầu trên ARM64](../../evidence/MON-01/web24/README.md)
   dùng gói `a9d7e716`. Không cài lại trên máy đang đo.
   Chọn máy nhỏ theo ngân sách, có đĩa EBS lưu qua reboot và đường ra Internet.
   Ghi mã máy, mạng, nguồn đo và giờ UTC trong hồ sơ riêng. Kiểm tra chi phí
   instance, đĩa và IPv4. Chỉ tắt máy sau khi đã sao lưu kết quả.
2. Dùng [Security Group riêng](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/security-group-rules-reference.html).
   Với SSH, chỉ cho TCP 22 từ IP quản trị hiện tại /32. Không mở inbound web,
   API hay DB trên máy đo. Cần truy cập kho Ubuntu khi cài và HTTPS tới website
   khi chạy. Không đổi Security Group, NACL hay dịch vụ của EC2 web.
3. Đối chiếu SHA của bản nhóm đã duyệt. Từ repo, có thể tạo lại gói bằng
   `python scanner/systemd/package_web24.py`. Lệnh chỉ đóng gói danh sách file
   cho phép tại Git HEAD và thêm `REVISION`, bỏ qua thay đổi chưa commit.
   Không trộn kết quả với bản Ninh đang sửa ở #85.

Trên PowerShell tại gốc repo, thay ba giá trị đầu bằng tên gói đã nhận, IP của
**EC2 mới** và đường dẫn khóa lưu ngoài repo. Không dùng IP web làm máy nhận.

```powershell
$goi = 'D:\PBL4-517\.local\deliverables\kevilo-web24-THAY_SHA.tar.gz'
$mayDo = 'THAY_IPV4_EC2_MOI'
$khoa = 'C:\duong-dan-rieng\may-do.pem'
Get-FileHash -Algorithm SHA256 -LiteralPath $goi
scp -i $khoa $goi "ubuntu@${mayDo}:~/web24.tar.gz"
ssh -i $khoa "ubuntu@$mayDo"
```

## 2. Cài và kiểm tra trên EC2 mới

Kiểm tra đúng máy, đồng hồ đã đồng bộ và SHA256 khớp với máy gửi trước khi cài.

```bash
timedatectl status
sha256sum ~/web24.tar.gz
tar -xzf ~/web24.tar.gz -C ~
cd ~/kevilo-web24
cat REVISION && echo
sudo bash scanner/systemd/install-web24.sh
systemctl is-enabled kevilo-web24.timer
systemctl list-timers kevilo-web24.timer --no-pager
```

Installer tạo tài khoản không đăng nhập, mã chỉ root được sửa tại
`/opt/kevilo-web24` và dữ liệu riêng tại `/var/lib/kevilo-web24`.
Nếu đã có cài đặt, script dừng để giữ hồ sơ cũ. Lượt đầu ở mốc 5 phút UTC
kế tiếp. Có thể đóng SSH và tắt laptop sau khi xác nhận lịch trên EC2.

Sau ít nhất hai mốc, kiểm tra journal và chạy lại nhóm lệnh sau bất kỳ lúc nào
để lấy báo cáo tạm thời. `summary` chỉ đọc dữ liệu, không tạo lượt đo.

```bash
cd /opt/kevilo-web24
sudo journalctl -u kevilo-web24.service --utc -n 40 --no-pager
sudo -u kevilo-web24 /usr/bin/python3 -B -m scanner.systemd.web24 summary
```

Kiểm tra `completed`, `tcp_443` và `https_health`. Nếu thiếu lượt, xem
`systemctl status kevilo-web24.timer`, journal, `timedatectl` và `df -h /var/lib`.
Mã scanner 1 làm service hiện failed cho lượt bất định. Mã 2 là lỗi đo.
Timer tiếp tục vào mốc sau. Không tự chạy service để lấp mốc trống.
Khi có lỗi chứng chỉ, đối chiếu đồng hồ và cấu hình HTTPS với người quản trị.
Không bỏ xác minh TLS. Dùng JSON và audit để kết luận, vì báo cáo HTML có
thể vẫn là lượt cũ khi chạy với `--no-alert` gặp lỗi.

## 3. Đối chứng reboot và lấy số liệu

Khi nhóm đồng ý, sau hai lượt hoàn tất hãy ghi giờ UTC, kết quả summary và
`systemctl is-enabled kevilo-web24.timer`. Chỉ trên **máy đo riêng**, thực hiện
`sudo systemctl reboot` giữa hai mốc. SSH lại, kiểm tra timer active và enabled,
chờ ít nhất một mốc nữa, đối chiếu journal với summary. Giữ nguyên mọi mốc thiếu.
Nếu chưa reboot, ghi “chưa kiểm chứng”. Không reboot EC2 web trong bài này.

Sau `end_utc` khoảng 7–10 phút, xác nhận có hai lượt bổ sung hoặc đã hết
khoảng chạy, rồi lưu báo cáo. Timer chỉ gọi phép đo trong 290 mốc đã định.
Sau đó service thoát trước mọi kết nối nhưng timer vẫn thức dậy đến khi bị tắt.

```bash
cd /opt/kevilo-web24
umask 077
sudo -u kevilo-web24 /usr/bin/python3 -B -m scanner.systemd.web24 summary > ~/web24-summary.json
cat ~/web24-summary.json
sudo systemctl disable --now kevilo-web24.timer
sudo tar -C /var/lib -czf - kevilo-web24 > ~/web24-private.tar.gz
tar -tzf ~/web24-private.tar.gz | head
```

Tải về từ PowerShell bằng các biến ở bước 1. Đổi tên file nếu đã có hồ sơ cũ.

```powershell
scp -i $khoa "ubuntu@${mayDo}:~/web24-summary.json" .local/deliverables/
scp -i $khoa "ubuntu@${mayDo}:~/web24-private.tar.gz" .local/deliverables/
```

Kiểm tra mở được bản sao trước khi thu hồi tài nguyên theo quy trình nhóm.
Tắt timer không dừng tính phí EC2. Lưu gói private ngoài Git. Chỉ chia sẻ bản
tổng hợp đã rà soát, che IP và thông tin riêng khi cần.

## 4. Đọc kết quả để viết báo cáo B12

| Trường | Cách đọc |
| --- | --- |
| `start_utc`, `end_utc`, `window_elapsed` | Cửa sổ [bắt đầu, kết thúc) theo UTC. Giờ Việt Nam cộng 7 giờ. Trước thời hạn chỉ báo cáo tạm thời. |
| `expected_24h`, `due`, `started`, `completed` | 288 mốc cách nhau 300 giây, số đến hạn, số đã bắt đầu, số hoàn tất kể cả lỗi có bản ghi. [Timer lịch UTC](https://manpages.ubuntu.com/manpages/noble/man5/systemd.timer.5.html) không chạy bù khi máy tắt. |
| `missing_slots`, `unfinished_slots` | Chỉ số tính từ 0. Thiếu bản ghi khác với đã bắt đầu nhưng đang chạy hoặc bị gián đoạn. Đối chiếu journal, không tự gán lỗi mạng. |
| `conclusive`, `uncertain`, `failed` | Số lượt hoàn tất tương ứng mã 0, 1, 2. FILTERED chưa xác nhận đóng. CLOSED vẫn là kết quả đo xác định. |
| `tcp_443`, `https_health` | Tách phép đo TCP và HTTPS kế tiếp. Chỉ tính health ok khi TLS hợp lệ, HTTP 200, status ok và database connected. Đây không phải kiểm thử SQLi, XSS, IDOR hay kết luận an toàn tổng thể. |
| `events`, `state_bytes`, `audit_bytes` | Đếm từng sự kiện, kể cả khởi tạo và bất định. NO_CHANGE không tạo sự kiện. Dung lượng tại thời điểm xuất, gồm audit xoay vòng và lượt bổ sung nếu có. |
| `observations_span_24h`, `extra_completed` | Hai mốc bổ sung sau cửa sổ giúp kiểm tra khoảng cách thực giữa lần đầu và lần cuối có kết quả TCP, không cộng vào 288. Đủ khoảng cách không chứng minh không có khoảng trống. |
| `first_observation_per_boot_utc_including_extra` | Lần đầu có kết quả TCP theo mỗi boot ID. Đối chiếu journal và thời điểm reboot để xác nhận khôi phục. |
| `alert_latency_seconds` | null nghĩa là chưa đo. Mã sự kiện và detected_at trong slot không chứng minh có người nhận tin. scanner_ms gồm xử lý Python và ghi báo cáo. |

Để bổ sung B11, cần thí nghiệm riêng có người xác nhận thời điểm thay đổi,
phát hiện, tạo sự kiện, gửi và nhận trên từng kênh cùng múi giờ. Tính độ trễ
phát hiện và độ trễ đến người nhận từ cùng thời điểm thay đổi. Không lấy 5 phút
hay thời gian chạy scanner thay cho độ trễ nhận tin. EC2 thứ hai là điểm đo
độc lập trong AWS, chưa đáp ứng tiêu chí máy ngoài AWS của #35.
