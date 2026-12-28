# Hồ sơ nghiệm thu của Thương và phần phối hợp

Ngày 23/12/2026. Refs #86. Các đường dẫn chỉ tới bản gốc của từng lần thử.
Không chuyển kết quả local sang AWS hay ghi nhận thay người trình bày.

**Bổ sung ngày 28/12/2026.** [Bộ 25 ảnh sau vá trên EC2](ec2-20261228/README.md)
ghi nhận năm ca thuộc A01, A03, A07 và A09. [Phiếu giai đoạn 2](burp-local/README.md)
đã có bốn ảnh Burp chuyển tiếp. Hai phản hồi 401 và 429 khớp với nhật ký qua
mã yêu cầu. [Ảnh A07-04](ec2-20261228/A07/A07-04-ten-401.png) ghi mười lượt trả 401,
sau đó lượt thứ 11 trả 429 lúc 16:17:08. [Nhật ký cùng giây](ec2-20261228/A07/A07-journal-161708.png)
thuộc lượt riêng, chỉ đối chiếu được thời gian và trạng thái.
Xem Phụ lục I của [báo cáo tổng hợp](../../Bao-cao_PBL4.pdf) khi trình bày.

**Bổ sung ngày 27/12** — [Bản phát hành bf99eeb, A09, ALB và ba tin thử](issue-83-final/README.md)
cập nhật kết quả cho #34, #44 và #83. Bảng bên dưới giữ nguyên mốc 23/12.
Bài thử mới chỉ dùng Telegram. Phần thực hành hai kênh #36 và xác nhận
của thành viên vẫn cần được xét riêng.

## Danh mục 13 issue

| Issue | Phần có bằng chứng | Phần còn cần kiểm chứng |
|---|---|---|
| #17 | [Mục lục triển khai và ảnh](../W02/README.md) | Ảnh lịch sử khác đợt tháng 12, cần người duyệt |
| #33 | [Kiểm kê mạng](../AWS-04/README.md) và [đối chiếu hiện tại](issue-86/README.md) | Chưa có cặp đối chứng SSH hợp lệ từ hai nguồn cho web |
| #34 | [Thiết kế ALB](../../docs/aws/alb-design.md), [kiến trúc](../../wiki/ARCHITECTURE.md) | Cả nhóm trình bày, chưa tạo ALB tính phí |
| #86 | [AWS, log, máy đo](issue-86/README.md), [thử nghiệm có nhãn và hiệu năng](issue-86/lab.md), [B16](issue-86/web-release.md), [reboot](issue-86/reboot.md) | Đủ thời gian, B11 thực địa, xác nhận phần sau ghép |
| #36 | [Máy đo và Telegram](../MON-01/web24/README.md) | Chưa có cặp thay đổi và phục hồi xác nhận trên cả Telegram và Discord |
| #41 | [SG và listener cuối cửa sổ kiểm tra](issue-86/README.md) | Không có đợt lab A05 được nghiệm thu. Thư mục OWASP-05 hiện chứa A09, không dùng thay A05 |
| #42 | [Nhật ký đã lọc](../LINUX-03/README.md) | SSH hợp lệ trên máy đo, còn thiếu SSH của web |
| #44 | Ma trận bên dưới và [17/17 kết quả trên mã web đã triển khai](issue-86/web-release.md) | Cần đối chiếu các hàng còn khác phiên bản trong lab tách biệt. Không dùng dữ liệu người dùng |
| #45 | Liên kết minh chứng, phiên bản và giới hạn trong ma trận | Bổ sung kết quả thật còn thiếu, thành viên khác duyệt |
| #18 | Luồng triển khai #17 và câu hỏi dưới đây | Thực hành đổi vai W1–W2 |
| #39 | Đối chiếu mạng và thiết kế ALB | Demo W3 và hỏi chéo |
| #46 | Nhật ký và ma trận W4 | Demo, chốt việc tồn và kế hoạch W5 |
| #88 | Kịch bản ôn tập dưới đây | Ba người tự trình bày, phản biện và xác nhận chéo |

## Ma trận kiểm tra #44 và #45

Các hàng local dùng [ma trận ngày 25/10](local-20261025/README.md) trên Windows,
Node 24.15.0, PostgreSQL 16.15, mã tích hợp eb4d9fe và [xác nhận PR #56](pr56-integration-20261026/README.md).
Các hàng tháng 12 dùng [hồ sơ theo từng SHA](issue-86/README.md).

| Yêu cầu | Điều kiện và quan sát trước | Biện pháp và kiểm tra lại | Phạm vi |
|---|---|---|---|
| A01 | Hai người dùng giả, truy cập đơn chéo trả 200 | Xác minh chủ đơn, trả 403 và giữ dữ liệu | Đạt local. [Mã web 601c237](issue-86/web-release.md) đạt lại trên DB thử, chưa dùng hai tài khoản trên EC2 |
| A03 SQL | Dữ liệu mẫu bị trả sai phạm vi | Xử lý như chuỗi tìm kiếm, không trả dữ liệu ngoài dự kiến | Đạt local |
| A03 XSS | Dấu kiểm thử được thực thi khi hiển thị đánh giá | Hiển thị dạng văn bản, không thực thi | Đạt local |
| A07 | Đăng nhập sai không bị giới hạn trong lab | Bật giới hạn, lượt 11 và 12 trả 429 | Đạt local |
| A09 | [Log ứng dụng](../OWASP-05/README.md) | Phân biệt lỗi và vượt ngưỡng | Hồ sơ local riêng, không gán cho web 601c237 |
| A05, mạng | Ảnh cũ và SG hiện tại không phải cặp trước và sau thay đổi | SG không cho vào 3000/5432/8080, hai listener nội bộ chỉ trên loopback | [Lab loopback](issue-86/lab.md) đối chiếu dịch vụ và chính sách. Chưa có cặp kiểm tra SG thật trước và sau |
| Baseline | [Kiểm thử #85](../MON-01/issue-85/README.md) có dữ liệu lọc và mất xác nhận | [Phát lại 10 nhãn](issue-86/offline.json) | Mô phỏng. Giữ riêng A4 chuyển dữ liệu cũ, A8 che dữ liệu trong banner để Ninh rà tiếp |
| Telegram, Discord | Tin khởi tạo Telegram và thử kênh giả | [Mẫu Telegram riêng](issue-86/B11.md) mất 1,701 giây từ gửi tới xác nhận API | Chưa có độ trễ sự cố, chưa cấu hình Discord |
| Web và reboot | [Lần reboot 02/10](../LINUX-02/README.md) | Health, TLS, systemd được kiểm tra lại 23/12 | [Máy đo tự nối tiếp](issue-86/reboot.md) giữa lượt 182 và 183. Không reboot web trong đợt này |
| Lỗi còn mở | [#61](../BUG-61/), [#63](../BUG-63/), [#65](../BUG-65/) | Đối chiếu kho và mã lỗi, kiểm tra lại riêng | Không xác nhận các lỗi đã sửa từ kết quả health |

## Trình bày và phản biện

1. Thương vẽ máy đo riêng → HTTPS → Nginx → Express → PostgreSQL. Đặt subnet, NACL và SG đúng vị trí. Chỉ vào bảng AWS để giải thích vì sao dịch vụ nội bộ hoạt động dù nguồn ngoài không kết nối được. Đối chiếu GET với journal, không chiếu log thô.
2. So sánh phương án ALB ở hai vùng sẵn sàng, chuyển HTTP sang HTTPS, kết thúc TLS ở ALB, chuyển yêu cầu tới Nginx qua SG dành cho ALB, kiểm tra sức khỏe /api/health. Một backend vẫn là điểm lỗi chung. Đọc dự toán và giả định ở mục 7 của thiết kế trước khi quyết định chi phí. Giữ nguyên kiến trúc hiện hành.
3. Ninh hỏi Thương vì sao hai lần đo cách năm giây không đủ kết luận liên tục và vì sao API nhận tin chưa cho biết người dùng đã đọc. Thương hỏi Toàn cách phân biệt quyền sở hữu đơn với CSRF và vì sao health 200 không kiểm chứng đăng nhập. Toàn hỏi Ninh khi nào giữ xác nhận cũ và cách đối chiếu sự kiện khi ghi audit thất bại.
4. Mỗi người tự thao tác một phần ngoài phần chính, ghi ngày, câu trả lời và người xác nhận. Khi không có Internet, mở bản Word, JSON và ảnh đã duyệt. Không dùng dữ liệu mô phỏng làm số đo thật.

**Chuyển tiếp W5.** Thương tổng hợp B12 sau 00:30 ngày 24/12, đối chiếu với
Ninh phần thời gian nhận tin và dữ liệu có nhãn. Toàn rà phiên bản ứng dụng
và ghép mục 3.3 đúng phạm vi. Cả nhóm chốt giới hạn lab, kiểm tra ẩn dữ liệu
và ghi nhận người nghiệm thu trước khi đóng issue.
