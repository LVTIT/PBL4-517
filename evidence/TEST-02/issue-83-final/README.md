# KEVILO trên AWS ngày 27/12/2026

Refs #83. Related to #34, #36, #44, #87, #88.

**Đối chiếu ngày 28/12.** [Bộ ảnh sau vá trên EC2](../ec2-20261228/README.md) bổ sung bốn ảnh Burp, kết quả trên trình duyệt và hai cặp phản hồi 401, 429 khớp với nhật ký. Các giới hạn trong bảng dưới ghi theo thời điểm 27/12.

**Kết quả chính.** EC2 web đã chạy [bf99eeb](https://github.com/LVTIT/PBL4-517/commit/bf99eeb4cac296f9b6c41f81016778ba4a1f8d04). Một phản hồi 401 qua HTTPS công khai có cùng mã yêu cầu với sự kiện đăng nhập thất bại trong nhật ký máy chủ. ALB nội bộ xử lý bốn yêu cầu và trải qua ba trạng thái kiểm tra trước khi được dọn. Tuyến phục vụ công khai vẫn đi thẳng tới Nginx. Phần Telegram đối chiếu ba tin phát lại bằng dữ liệu thử.

Các giờ trong bài theo giờ Việt Nam (UTC+7). Tệp trích từ máy chủ giữ UTC. Chỉ số thời gian giữa hai máy không được dùng để suy ra độ trễ. Đọc [nhật ký trước đợt này](../handoff.md) và [bảng đối chiếu ngày 26/12](../issue-87/round3/README.md) theo đúng mốc ghi nhận.

## 1. Đường kiểm chứng cho người phản biện

| Câu hỏi | Phép kiểm và kết quả | Nguồn | Giới hạn |
|---|---|---|---|
| Web nào đã chạy? | Đối chiếu bản dựng 36 tệp giao diện, 38 tệp backend. Sau phát hành, API trả đúng SHA sạch và bó JavaScript khớp bản dựng độc lập. | [Phiếu phát hành](release.json), [HTTPS](public.txt), [sau dọn](after-cleanup.txt) | Phiên bản của web và của máy đo được quản lý riêng. |
| A09 có thật trên EC2? | Ghép `X-Request-Id` với đúng một dòng `auth.login_failed` trong journal, HTTP 401. | [Phía khách](public.txt), [phía máy chủ](login.json) | Chưa thử vượt ngưỡng 429 trên dịch vụ công khai. |
| ALB có chuyển tiếp? | DNS cho hai IPv4 trong VPC. HTTP 80 đến ALB rồi HTTPS 443 đến một đích. Cả bốn GET trả 200. | [SSM](alb.txt), [EC2 Console](target.json), [CloudTrail](cloudtrail.csv) | Thử nội bộ, một máy đích, chưa đo chuyển dự phòng. |
| Làm sao biết 403 thực sự giữ nguyên dữ liệu? | Kiểm tra lại PostgreSQL sau từng lần sửa và hủy bị từ chối. Sau đó chủ đơn sửa và hủy thành công. Tồn kho 18 → 17 → 18. | [Kết quả Windows](order-test.txt), [mã kiểm thử](../../../website/backend/tests/api.integration.test.mjs) | Cơ sở dữ liệu dùng thử, tách khỏi người dùng thật. |
| Phần nào có đối chứng OWASP? | Đối chiếu mã an toàn trên EC2 với [job tích hợp](https://github.com/LVTIT/PBL4-517/actions/runs/51917380806/job/160516334988) cùng SHA. | [Trích CI](ci.txt), [kiểm kê phụ thuộc](audit.json) | Đối chứng trước và sau bằng dữ liệu giả thuộc CI. Chỉ bật cấu hình an toàn trên web. |
| Có nhận ba tin đúng sự kiện? | So năm mốc đầu vào với ba lần API ghi nhận và ba mục Received trên Telegram Desktop. | [Mốc](events.jsonl), [API](telegram.jsonl), [máy nhận](desktop.jsonl) | Phát lại từ laptop. Không đo độ trễ tự động, không gửi Discord. |

## 2. Phát hành có kiểm tra và đường quay lui

- **22:35–22:42.** EC2 web chạy Ubuntu 24.04.5, Node 24.21.0 và PostgreSQL 16.16. Bản trước là `601c237`. Ổ gốc còn 115 MiB. Sau khi được duyệt, nhóm dọn cache APT và nén ba bản sao cũ. Từng kho nén qua kiểm tra gzip và so sánh nội dung trước khi bỏ bản chưa nén. Giữ bản quay lui, cấu hình, nhật ký và dữ liệu. Lần đọc lúc 23:00 còn 779 MiB trên 6.870 MiB. Cần kiểm tra chỗ trống trước lần dựng tiếp theo.
- **22:41:44–22:42:18.** Dựng trong thư mục riêng từ SHA sạch đã qua [6/6 job](https://github.com/LVTIT/PBL4-517/actions/runs/51917380806). Cài theo lockfile, dựng hai thành phần và kiểm tra từng danh mục phát hành bằng `verify-local.mjs`. Kiểm thử cấu hình, phân loại lỗi dữ liệu và nhật ký đăng nhập đạt 29/29. Cùng ba tệp kiểm thử đạt 29/29 ở Windows (Node 24.11.0). Mã SHA-256 của hai tệp release.json trong [phiếu](release.json) thuộc bản dựng trên Linux.
- **22:43:03–22:43:32.** Cùng máy EC2, tiến trình riêng chỉ nghe trên loopback, PostgreSQL 16 tạm, dữ liệu giả, `NODE_ENV=test`, `APP_PROFILE=production`, các cờ demo tắt. Kiểm tra phiên bản rồi chạy ba tệp api.integration, data-errors.integration và login-audit. Node ghi 40 đạt, gồm hai mục cha, đã lọc ca tên “rejects SQL injection”. Tệp login-audit có trong bộ 29. Không cộng hai tổng thành số ca độc lập. Đã dừng cụm dữ liệu tạm.
- **22:44:05–22:44:08.** Bốn migration không thay đổi so với bản cũ. Xác minh lại 74 tệp, kiểm tra Nginx, giữ cấu hình quyền 0600, đổi thư mục phát hành bằng thao tác hoán đổi nguyên tử và khởi động lại dịch vụ backend. Không migrate hay seed trên dữ liệu thật. Dịch vụ active, health, phiên bản, trang chủ và danh mục đạt. Giữ riêng bản trước để đổi lại khi cần. Không phải kích hoạt quay lui nên chưa xác nhận phục hồi thực tế.
- **22:44:50–22:44:51.** Laptop độc lập qua HTTPS, TLS 1.3 với xác minh chứng chỉ. Hai đường đơn hàng trả 401 cho khách, đăng xuất thiếu CSRF trả 403, đăng xuất có token trả 200 và xóa cookie. Một danh tính tổng hợp cho 401. Journal của dịch vụ ghi `203385ec-79f2-407c-9e7c-a2ab651d23c3` lúc 15:44:51.612 UTC. Đã loại IP nguồn khỏi bản trích. Mã này chỉ liên kết yêu cầu với nhật ký, không phải mã sự kiện cảnh báo.
- **22:49:05–22:49:10.** Trên EC2, kiểm tra 38 tệp backend trước khi dùng bản sao riêng với cơ sở dữ liệu tạm. Hai sản phẩm mẫu cho số kết quả 1, 2, 0 khi tìm “O'Brien”, “KEVILO”, “Absent83”. API trả nguyên văn đánh giá mẫu có thẻ định dạng vô hại và chỉ hai trường tác giả id, name. Không có trường `labUnsafeReviewHtml`. Để kết luận về cách hiển thị, dùng đối chứng trình duyệt trong CI.
- **23:15:40–23:15:55.** Dựng môi trường Windows cô lập, PostgreSQL 16.15, bốn migration, dữ liệu mẫu. Bản chạy `bf99eeb`, [kiểm thử c5c0053](https://github.com/LVTIT/PBL4-517/commit/c5c00530f02695a4ec246e7ae152d4a3cc4123a7) có thêm đối chiếu bảy trường trong cùng truy vấn. Tệp api.integration có 28 mục đạt theo Node, gồm một mục cha, sau lọc theo tên như trên. Dừng máy chủ và bỏ cơ sở dữ liệu tạm. Xem cách chạy bộ tích hợp trên dữ liệu thử trong [website/README](../../../website/README.md).

## 3. ALB tạm ở Singapore

```text
Đường đang dùng       Laptop → Internet → EIP → Nginx HTTPS 443 → Express → PostgreSQL
Đường kiểm tra        EC2 web → HTTP 80 → ALB nội bộ (1a và 1c)
                                       → HTTPS 443 → Nginx trên chính EC2 web (1c)
```

Nhóm đã duyệt mức tối đa 1 USD và một giờ. Không mua tên miền, thay DNS, đổi nhóm bảo mật của web hay chuyển người dùng qua ALB. Nhóm bảo mật thử chỉ cho IPv4 riêng của máy web /32 đi vào cổng 80 và chỉ cho kết nối ra cổng 443 tới đúng máy đó. Không gửi cookie hoặc dữ liệu đăng nhập qua listener HTTP. [AWS mô tả cách kết nối HTTPS đến đích](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-target-groups.html). TLS của đích trong thử nghiệm này không xác minh danh tính như trình duyệt ở tuyến công khai.

| Giờ | Hành động hoặc quan sát | Ý nghĩa |
|---|---|---|
| 22:52:17–22:55:19 | Tạo SG, TG, đăng ký đích, tạo ALB và listener. | Hai subnet khác AZ, một EC2 đích. |
| 23:00:17 | Kiểm tra health, version, trang chủ và JS. | Đúng bản, database connected, JS 322.795 byte khớp SHA-256. |
| 23:01:02 | Đã thấy Healthy với mã kỳ vọng 200. | Kiểm tra HTTPS /api/health mỗi 15 giây, timeout 5 giây, hai ngưỡng đều bằng 2. |
| 23:01:27 → 23:02:11 | Đổi mã chấp nhận thành 204. Console báo Unhealthy và ghi nhận mã thực 200. | Mô phỏng sai cấu hình. Không dừng ứng dụng hay thay đổi kết quả của endpoint. |
| 23:07:44 → 23:08:16 | Khôi phục mã 200. Sau khi làm mới, đích Healthy. | Mốc ghi nhận trên màn hình, không dùng để tính chính xác độ trễ chuyển trạng thái. |
| 23:08:46–23:09:42 | Xóa ALB cùng listener, TG rồi SG. | Console còn 0 ALB, 0 TG, đúng 3 SG ban đầu. |
| 23:10:18–23:10:19 | Năm GET từ laptop tới web công khai trả 200. | Health, SHA, trang chủ, JS và danh mục được đối chiếu sau dọn. |

Hai lệnh tạo và xóa ALB cách nhau **807 giây**. Toàn bộ khoảng tạo và xóa SG là 1.045 giây. Đây là thời gian theo CloudTrail, không phải số tiền trên hóa đơn. Một đích không chứng minh dự phòng hoặc khả năng chia tải. Theo [quy tắc health check của AWS](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html), nếu toàn bộ đích cùng không đạt thì ALB vẫn có thể chuyển tiếp. Không dùng trạng thái Unhealthy để khẳng định khách bị gián đoạn.

## 4. Năm mốc và ba tin Telegram

Trên EC2 web, một tiến trình thử sở hữu hai socket vòng lặp. Nó đọc trạng thái lắng nghe bằng `SO_ACCEPTCONN`. Nhãn closed ở hai lượt đầu là socket đã gắn địa chỉ nhưng chưa lắng nghe. Đây là dữ liệu đầu vào cho hàm so sánh của scanner tại bf99eeb. Không có phép dò từ Internet. Mốc so sánh tạm tách khỏi lịch sử Web24. Trình thử ghi năm cặp intent/committed và tắt gửi trực tiếp khi gọi hàm. Tệp events.jsonl là bản chép các trường chọn lọc, không phải audit thô.

| Lượt | Tập đang nghe | Kết quả | Telegram khi phát lại |
|---|---|---|---|
| 0 | 47587 | INITIAL_SCAN | 268 |
| 1 | 47587 | NO_CHANGE | Không gửi |
| 2 | 47545, 47587 | NEW_PORT_DETECTED | 269 |
| 3 | 47545, 47587 | NO_CHANGE | Không gửi |
| 4 | 47587 | PORT_CLOSED | 270 |

Sau khi dừng thử nghiệm, laptop phát lại đúng ba sự kiện có mã. Bot API xác nhận từ 22:47:37 tới 22:47:39. Telegram Desktop hiển thị Received lúc 10:47 PM ở cả ba mục. Đã đối chiếu mã và nội dung từng mục. Thời gian trên giao diện chỉ có độ phân giải phút. Đây không phải lần đo thời gian gửi tự động.

Đối chiếu [Web24 24 giờ](../issue-86/README.md), [HTTPS 200 → 503 → 200](../issue-87/round2/README.md) và [thay đổi SG từ ngoài AWS](../issue-87/round3/README.md). Ba thí nghiệm có các nguồn khác nhau. Chưa có một lần chung xác nhận cổng mới từ bên ngoài và nhận ở cả hai kênh theo #36. Đợt này chỉ dùng Telegram theo phê duyệt.

## 5. Kiểm tra ngoại tuyến và giới hạn hồ sơ

Từ thư mục gốc của kho mã, chạy `python -B evidence/TEST-02/issue-83-final/verify.py` với Python 3.11 trở lên. Chương trình đọc tệp tại chỗ, so mốc thời gian, SHA được lưu, mã yêu cầu, thứ tự sự kiện và ba mã tin. Việc khớp giữa bản ghi không xác thực độc lập nguồn gốc của chúng và không kiểm tra lại dịch vụ đang chạy.

- `release.json`, `login.json`, `events.jsonl`, `alb.txt`, `target.json`, `cloudtrail.csv` và `desktop.jsonl` là các bản trích, chép lại hoặc tóm tắt từ giao diện và đầu ra đã xem. Có thể tra ngược theo Command ID trên Systems Manager, Event ID trên CloudTrail và mã sự kiện trong nhóm. SG, TG và ALB là bí danh cho ba tên trong target.json. Thứ tự thao tác chung giây không thể suy ra chính xác hơn từ bảng.
- `public.txt`, `after-cleanup.txt`, `telegram.jsonl` do máy khách ghi, không lưu thông tin xác thực. `ci.txt`, `order-test.txt` và `audit.json` là đầu ra đã lọc. npm audit ngày 27/12 ghi 0 cảnh báo đã biết ở cả hai bộ phụ thuộc. [Phạm vi kiểm tra npm](https://docs.npmjs.com/cli/v11/commands/npm-audit/) không bao gồm mọi loại lỗi ứng dụng.
- [Bốn mục Burp](../burp-local/README.md) có thêm đối chứng tích hợp và CI về quyền sửa, hủy, tìm kiếm và hiển thị. Nếu cần ảnh Burp riêng, vẫn phải đối chiếu ảnh tương ứng. Không dùng các tệp này thay xác nhận demo, hiểu bài hay phê duyệt của thành viên.
