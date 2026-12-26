# Đối chiếu lần ba · Security Group và đo nhiều máy

Refs #87, Related to #83, #85, #86. Ngày 26/12/2026, giờ Việt Nam (UTC+7). Tệp này ghi hai phép thử độc lập trên AWS, không thay thế hồ sơ đợt 2. Hồ sơ đợt 2 nằm tại [round2](../round2/README.md).

## 1. Chuỗi cho phép → chặn → phục hồi bằng Security Group

### Môi trường và phạm vi

- Region `ap-southeast-1`; EC2 thử `PBL4-517-Scanner` / `i-0e6343b1dba762f55`, Ubuntu ARM64, `t4g.small`.
- Security Group `sg-0f7ff3c4099863db0` / `PBL4-Scanner-SG`. Trước thử nghiệm chỉ có một luật vào: SSH TCP 22 từ `171.225.184.89/32` (`sgr-0f8b0289492341102`).
- Nguồn quét là laptop ngoài AWS, IPv4 công cộng `171.225.184.89`, dùng Nmap 7.92 và scanner tại commit `e5d66e3`.
- Dịch vụ thử là một HTTP server tạm trên EC2, chỉ mở TCP `18444`, chạy bằng unit tạm `pbl4-sg-chain-18444`. Không đổi website, Web24, dữ liệu hay cổng SSH.
- Luật thử chỉ cho `171.225.184.89/32` vào TCP `18444`. Sau khi luật bị thu hồi, ba lượt quan sát đều ghi `FILTERED`. Không có dữ liệu bắt gói để xác định nơi gói bị loại.
- Các bản trích console giữ nguyên mã tài nguyên và thời gian; mã tài khoản AWS đã được thay bằng `[account ID omitted]`.

### Kết quả

Bảng 1. Chuỗi SG thật trên cùng EC2 thử

| Giờ UTC+7 | Thao tác quản trị | Kết quả scanner | Sự kiện và mã | Hàng đợi cảnh báo |
| --- | --- | --- | --- | --- |
| 06:55:30 | Thêm luật vào TCP 18444 từ `171.225.184.89/32`, mã luật `sgr-0d70064047b78b186`. | Chưa quét. | — | — |
| 06:56:26–06:56:29 | Không đổi cấu hình. | `18444/tcp OPEN`. | `INITIAL_SCAN`, `2dbd172f7c1e47cdb082d77035cd748c`. | 0 sau lượt. |
| 06:56:56 | Thu hồi đúng luật `sgr-0d70064047b78b186`. | Chưa quét. | — | — |
| 06:57:06–06:57:09 | Không đổi cấu hình. | `18444/tcp FILTERED`. | `SCAN_UNCERTAIN`, `3646612204be4ec186be08cbc7cc3376`. | 0 sau lượt. |
| 06:57:15–06:57:17 | Không đổi cấu hình. | `18444/tcp FILTERED`. | `NO_CHANGE`, không sinh mã mới. | 0 sau lượt. |
| 06:57:17–06:57:20 | Không đổi cấu hình. | `18444/tcp FILTERED`, lần thứ ba liên tiếp. | `PORT_CONFIRMATION_STALE`, `4c5bbe39296e4acb9c5a25332435b443`. | 0 sau lượt. |
| 06:57:34–06:57:35 | Thêm lại luật TCP 18444 từ `171.225.184.89/32`, mã luật mới `sgr-0b46c6a6d4de44deb`. | Chưa quét. | — | — |
| 06:57:44–06:57:46 | Không đổi cấu hình. | `18444/tcp OPEN`, cổng được xác nhận lại. | `SCAN_RECOVERED`, `38faa18d602b425b8cc8f99c22f56adf`. | 0 sau lượt. |
| 07:02:51 | Dọn cấu hình: thu hồi cả luật thử của chuỗi và luật nguồn EC2 dùng cho phép đo nhiều máy. | — | — | — |
| 07:03:01–07:03:04 | Dừng unit tạm; cổng 18444 không còn lắng nghe. | Từ laptop: `22/open`, `18444/filtered`. | — | — |

Mỗi lượt dùng cùng một tệp state. [Audit](sg-chain/audit.jsonl) có năm cặp intent/committed và bốn mã sự kiện. Mỗi mã cùng giờ phát hiện UTC khớp một mục trong [bản chép Telegram Desktop](sg-chain/telegram.txt) của nhóm PBL4-517 Alerts. Các tin lần lượt ghi nhận lưu baseline, kết quả chưa đầy đủ, xác nhận cũ và giám sát phục hồi. Lượt NO_CHANGE không tạo mã mới. Hàng đợi sau mỗi lượt bằng 0, riêng dữ kiện này không chứng minh việc giao tin. Chưa có bằng chứng phía nhận trên Discord. Giờ hiển thị tới phút không dùng để đo độ trễ. Xem đợt 2 cho các khoảng tới giao diện.

### Bằng chứng AWS độc lập

CloudTrail Event history ghi đúng các thao tác quản trị trên cùng resource:

| Sự kiện | Giờ UTC+7 | Giờ UTC | Tài nguyên |
| --- | --- | --- | --- |
| `AuthorizeSecurityGroupIngress` | 06:55:30 | 2026-12-25T23:55:30Z | `sg-0f7ff3c4099863db0` |
| `RevokeSecurityGroupIngress` | 06:56:56 | 2026-12-25T23:56:56Z | `sg-0f7ff3c4099863db0` |
| `AuthorizeSecurityGroupIngress` | 06:57:35 | 2026-12-25T23:57:35Z | `sg-0f7ff3c4099863db0` |
| `AuthorizeSecurityGroupIngress` | 06:58:14 | 2026-12-25T23:58:14Z | `sg-0f7ff3c4099863db0` |
| `RevokeSecurityGroupIngress` | 07:02:51 | 2026-12-26T00:02:51Z | `sg-0f7ff3c4099863db0` |

Hai sự kiện `Authorize` đầu và giữa là luật thử của chuỗi; sự kiện `Authorize` 06:58:14 là luật nguồn bổ sung cho phép đo nhiều máy ở mục 2; sự kiện `Revoke` cuối là dọn cấu hình. Đây là bản trích văn bản từ CloudTrail, không phải API export. Tệp [cloudtrail-sg-events.txt](sg-chain/cloudtrail-sg-events.txt) giữ nội dung đã trích.

### Đọc đúng kết quả

- Chuỗi chứng minh **khả năng kết nối tại điểm quan sát đã đổi theo cấu hình SG** trên cùng EC2, không chỉ đổi mã HTTP.
- `FILTERED` không chứng minh cổng đã đóng, dịch vụ đã dừng hay máy đã an toàn. Scanner giữ mốc OPEN cũ và cảnh báo chưa đủ kết quả; sau đủ ba lượt mới đánh dấu xác nhận cũ.
- Việc quy trách nhiệm cho SG dựa trên hai nguồn: console/CloudTrail và thời điểm thu hồi luật. Kết quả TCP một mình không xác định nguyên nhân.
- Sau dọn cấu hình, SG trở về đúng một luật SSH ban đầu; SSH từ laptop vẫn mở, cổng thử 18444 bị lọc.

## 2. Đo quét qua mạng từ hai máy

### Thiết kế

- Hai máy quét: laptop Windows 11, AMD64, 16 CPU, 16.069 MiB, Python 3.12.10, Nmap 7.92; EC2 đo Ubuntu ARM64, 2 vCPU, 1.835 MiB, Python 3.12.3, Nmap 7.94.
- Hai đích thật: EC2 web `52.221.157.206` và EC2 đo `18.143.141.53`. Cùng bảy cổng: `22,80,443,3000,5432,8080,18444`.
- Mỗi lượt là một tiến trình scanner mới, state riêng, `--no-alert`, timeout 1 giây. Không dùng lại state giữa các job.
- Mỗi tổ hợp đích × mức đồng thời có 6 job trên mỗi máy. Mức 1 là tuần tự. Mức 4 giới hạn tối đa bốn tác vụ cùng lúc trên từng máy. Không quy đổi mức này thành số kết nối TCP đồng thời.
- Hai máy nhận cùng một mốc `start-at` cho mỗi tổ hợp. Đây là đo tải quét trên hai máy, không phải đo độ trễ giữa hai máy.

Bảng 2. Tổng hợp 48 job, 336 quan sát cổng

| Tổ hợp | Máy quét | Đích | Job hoàn tất | Thời gian tường (ms) | Job/giây | Trung vị job (ms) | OPEN / FILTERED |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| web-c1 | laptop | web EC2 | 6/6 | 4.159,109 | 1,443 | 683,388 | 12 / 30 |
| web-c1 | EC2 đo | web EC2 | 6/6 | 1.915,662 | 3,132 | 316,568 | 12 / 30 |
| web-c4 | laptop | web EC2 | 6/6 | 1.558,863 | 3,849 | 766,449 | 12 / 30 |
| web-c4 | EC2 đo | web EC2 | 6/6 | 873,999 | 6,865 | 521,481 | 12 / 30 |
| measurement-c1 | laptop | EC2 đo | 6/6 | 4.475,554 | 1,341 | 740,768 | 12 / 30 |
| measurement-c1 | EC2 đo | EC2 đo | 6/6 | 2.042,819 | 2,937 | 335,041 | 6 / 36 |
| measurement-c4 | laptop | EC2 đo | 6/6 | 1.607,229 | 3,733 | 792,249 | 12 / 30 |
| measurement-c4 | EC2 đo | EC2 đo | 6/6 | 858,188 | 6,991 | 516,767 | 6 / 36 |

Cả 48 tác vụ đều hoàn tất nhưng đều có mã thoát 1 và SCAN_UNCERTAIN. Tám nhóm đều dưới 300 giây. Trong 336 quan sát có 84 OPEN (25%) và 252 FILTERED (75%). Không suy ra số lần hết hạn chờ từ số quan sát FILTERED. Kết quả không cho biết nguyên nhân của từng trường hợp chưa xác định.

Bản ghi gốc lưu trường `summary.job_ms.median` bằng giá trị thứ ba trong sáu mẫu đã sắp xếp. Để khớp định nghĩa trung vị với cỡ mẫu chẵn, bảng trên và bảng 59a dùng trung bình của hai giá trị giữa trong `jobs[].total_ms`, làm tròn 0,001 ms (nửa đơn vị làm tròn lên). Giữ nguyên tệp gốc. Thời gian cả nhóm bằng thời điểm kết thúc cuối trừ thời điểm bắt đầu đầu tiên trên cùng một máy.

Thời gian cả nhóm ở mức 4 bằng 35,9–45,6% mức 1 theo bốn cặp đối chiếu. Trung vị một tác vụ cao hơn 6,95–64,73%. Mỗi tổ hợp chỉ đo một đợt. Không có số liệu để xác định tranh chấp CPU hay nguyên nhân chênh lệch.

### Bảng 59b · CPU và RAM trên EC2 đo ngày 26/12

[Bản trích EC2](multi-host/ec2-resources.txt) giữ giờ UTC từ journal của systemd và sysstat (sa26), đã bỏ tên máy, tên người dùng và tiền tố tiến trình. Bảng dưới đổi sang UTC+7. Đối chiếu với [24 tác vụ EC2](multi-host/measurement-ec2.jsonl) theo đồng hồ cùng máy.

| Nhóm | Phiên | Tác vụ đầu bắt đầu | Tác vụ cuối kết thúc | Phiên kết thúc | CPU cả phiên (giây) |
|---|---:|---:|---:|---:|---:|
| web-c1 | 634 | 07:00:13,349 | 07:00:15,265 | 07:00:15,324 | 1,408 |
| web-c4 | 635 | 07:00:37,790 | 07:00:38,664 | 07:00:38,723 | 1,483 |
| measurement-c1 | 636 | 07:00:59,649 | 07:01:01,692 | 07:01:01,754 | 1,910 |
| measurement-c4 | 637 | 07:01:24,410 | 07:01:25,269 | 07:01:25,328 | 1,416 |

Mỗi phiên chứa trọn sáu khoảng chạy và kết thúc sau tác vụ cuối khoảng 59–62 ms. Đây là đối chiếu theo thời gian. Nhật ký không có khóa nối mã tác vụ với phiên. Tổng 6,217 giây CPU gồm cả tiến trình phụ trong bốn phiên. Không cộng thêm số liệu của nhóm người dùng bao ngoài vì sẽ đếm trùng.

Từ 07:00 đến 07:10, sysstat ghi CPU toàn máy ở chế độ người dùng 0,67%, hệ thống 0,18%, chờ I/O 0,03%, steal 0,08% và nhàn rỗi 99,04%. Cửa sổ 600 giây chứa cả thời gian ngoài phép đo. RAM toàn máy tại 07:10 bằng 171.432 KiB / 1.024 ≈ 167,4 MiB (9,12%). Đây là một mẫu sau khi đo, không phải trung bình hay đỉnh RAM lúc chạy.

Trên laptop, hồ sơ chỉ có số CPU và tổng RAM. Không thấy bộ thu trong `logman query` lúc rà soát và không có quyền đọc thư mục PerfLogs. Không dùng số liệu đo lưu trữ đợt 2 thay cho tài nguyên của tác vụ đợt 3.

### Giới hạn

- Đợt này có hai máy đích và bảy cổng mỗi tác vụ. Chưa thực hiện đúng ba cấu hình 1 × 100, 10 × 10 và 100 × 1. Thử nghiệm chia 100 bản ghi ở đợt 2 chỉ đo lưu trữ.
- Số CPU và dung lượng RAM là thông tin phần cứng. Chưa có mức sử dụng CPU, RAM của các tác vụ, số kết nối đồng thời thực tế và số timeout. Không coi tỷ lệ hoàn tất 8/8 nhóm này là kết quả cho ba cấu hình thầy đề xuất.

- Chỉ một region, một VPC, hai máy quét và hai đích; không phải cụm quét phân tán nhiều region hay nhiều nhà cung cấp.
- Chỉ đo TCP Connect bằng Nmap và thời gian hoàn tất tiến trình; không đo băng thông, mất gói, độ trễ từng gói, số kết nối đồng thời tối đa hay tải ứng dụng.
- Laptop nằm ngoài AWS; EC2 đo nằm trong cùng VPC. Hai đường mạng có đặc tính khác nhau nên không so sánh trực tiếp như hai máy cùng điều kiện.
- Không có mốc `CLOSED`; `FILTERED` chỉ là chưa xác định. Không dùng kết quả này để kết luận dịch vụ đã dừng hay cổng đã đóng.
- Không đo độ lệch đồng hồ giữa hai máy trong đợt này. Mốc bắt đầu được lên lịch cùng epoch; không dùng hiệu thời gian giữa hai máy để tính độ trễ.

## 3. Kiểm chứng và tệp

Chạy kiểm tra chỉ đọc, không cần AWS, Nmap hay mạng:

```powershell
python -B evidence/TEST-02/issue-87/round3/verify.py
```

Kết quả `PASS` với năm cặp audit, bốn mục Telegram khớp và 48 tác vụ. Các tệp audit.jsonl và final-state.json là bản lưu của hai tệp trong thư mục state cục bộ, chỉ đổi tên và chuẩn hóa xuống dòng. Trình kiểm tra chỉ đối chiếu tính nhất quán, không xác thực nguồn gốc các bản trích.

| Tệp | Nội dung |
| --- | --- |
| [sg-chain/sg-baseline.txt](sg-chain/sg-baseline.txt) | Console trước khi thêm luật thử. |
| [sg-chain/sg-allow.txt](sg-chain/sg-allow.txt) | Console sau khi thêm luật, mã luật thử. |
| [sg-chain/sg-block.txt](sg-chain/sg-block.txt) | Console sau khi thu hồi luật. |
| [sg-chain/sg-restore.txt](sg-chain/sg-restore.txt) | Console sau khi thêm lại luật. |
| [sg-chain/sg-cleanup.txt](sg-chain/sg-cleanup.txt) | Console sau khi dọn cả hai luật thử. |
| [sg-chain/cloudtrail-sg-events.txt](sg-chain/cloudtrail-sg-events.txt) | Bản trích CloudTrail cho các thao tác SG. |
| [sg-chain/cleanup-probe.txt](sg-chain/cleanup-probe.txt) | Kiểm tra cuối: SSH mở, 18444 bị lọc, unit đã dừng. |
| [sg-chain/allow.stdout.txt](sg-chain/allow.stdout.txt) và các tệp `block-*.stdout.txt`, `recovered.stdout.txt` | Kết quả từng lượt scanner. |
| [sg-chain/runs.jsonl](sg-chain/runs.jsonl) | Mã thoát, thời gian, commit và tệp stdout của 5 lượt. |
| [sg-chain/audit.jsonl](sg-chain/audit.jsonl) | Chuỗi intent/committed, sự kiện, mã sự kiện, hàng đợi. |
| [sg-chain/final-state.json](sg-chain/final-state.json) | State cuối sau phục hồi. |
| [sg-chain/telegram.txt](sg-chain/telegram.txt) | Bốn tin đã đối chiếu mã và thời điểm, ẩn IP đích. |
| [sg-chain/run_sg_phase.py](sg-chain/run_sg_phase.py) | Lệnh chạy một pha; không chạy lại vì có gửi cảnh báo thật. |
| [multi-host/bench.py](multi-host/bench.py) | Bộ chạy một tổ hợp job, state riêng và `--no-alert`. |
| [multi-host/run_matrix.py](multi-host/run_matrix.py) | Chạy 4 tổ hợp trên hai máy và gộp kết quả. |
| [multi-host/records.jsonl](multi-host/records.jsonl) | 8 bản ghi tổng hợp, không ghi IPv4 đích. |
| [multi-host/matrix-transcript.txt](multi-host/matrix-transcript.txt) | Lệnh, stdout/stderr và mã thoát của từng máy. |
| [multi-host/windows-laptop.jsonl](multi-host/windows-laptop.jsonl), [multi-host/measurement-ec2.jsonl](multi-host/measurement-ec2.jsonl) | Bản ghi gốc của từng máy trước khi gộp. |
| [verify.py](verify.py) | Kiểm tra nhất quán toàn bộ hồ sơ. |

## 4. Việc không tuyên bố

- Không tuyên bố đã kiểm thử tải website thật, độ sẵn sàng của KEVILO hay phục hồi sau sự cố EC2.
- Không tuyên bố THỬ NGHIỆM SG đã chứng minh nguyên nhân sự cố production; đây là thử nghiệm có kiểm soát trên EC2 thử.
- Không tuyên bố đã đo thời điểm tin hiển thị trên Telegram Desktop trong đợt này.
- Không tuyên bố kết quả nhiều máy đại diện cho mọi region, mọi nhà cung cấp hay mọi cấu hình mạng.
