# Phiếu nghiệm thu giai đoạn 1 · KEVILO local

**Đã có bốn ảnh chuyển tiếp trên EC2, chờ nhóm xác nhận.** Phiếu này theo dõi [PR #76](https://github.com/LVTIT/PBL4-517/pull/76). Phần giai đoạn 1 giữ kết quả cục bộ. Cột minh chứng ở bảng dưới dẫn tới [buổi demo trên EC2 ngày 28/12/2026](../ec2-20261228/README.md).

## Phạm vi đã có tài liệu

[Biên bản đối chiếu](../../../docs/burp/audit.md) dẫn tới các hình về quyền đọc đơn, tìm kiếm, hiển thị đánh giá và giới hạn đăng nhập. [Tổng kết kiểm thử tự động trước đây](../pr56-integration-20261026/security-lifecycle.txt) ghi 7 phép kiểm đạt, 0 lỗi, 0 bỏ qua và 0 hủy. Đây là số liệu lịch sử của bộ kiểm thử, không dùng để xác nhận buổi demo Burp.

## Bốn mục chuyển sang giai đoạn 2

Ngày 28/12/2026, thành viên cung cấp ảnh Burp cho cả bốn mục. Mốc đối chiếu là `bf99eeb` theo [hồ sơ phát hành ngày 27/12](../issue-83-final/release.json). Ảnh chưa cho biết số phiên bản Burp hay xác nhận độc lập mã bản web trong ngày 28/12. Kết quả trước vá vẫn thuộc lab.

| Mục | Điều cần xác nhận từ nguồn đã được duyệt | Minh chứng bổ sung | Kết luận nhóm |
| --- | --- | --- | --- |
| Quyền sửa đơn | Quyền sửa được kiểm tra độc lập với quyền đọc. | [Sửa đơn trả 403](../ec2-20261228/A01/A01-04-patch-403.png). [KH2 xem lại đơn](../ec2-20261228/A01/A01-06-order-unchanged.png) vẫn thấy địa chỉ lúc tạo. [Chủ đơn sửa được](../ec2-20261228/A01/A01-09-owner-patch-200.png). | Chờ |
| Quyền hủy đơn | Xem lại trạng thái đơn và số lượng tồn sau khi yêu cầu bị từ chối. | [Hủy đơn trả 403](../ec2-20261228/A01/A01-05-cancel-403.png). Đơn KH2 vẫn chờ xử lý. [Kho còn 16](../ec2-20261228/A01/A01-07-stock-16.png) ở hai mốc sau đó, thiếu mốc sát trước khi từ chối. | Chờ |
| Tìm kiếm · UNION | So sánh kết quả với từ khóa hợp lệ. | [UNION trả danh sách rỗng](../ec2-20261228/A03/SQLi/A03-SQLi-04-union-0.png). [Mini 68 trả đúng sản phẩm](../ec2-20261228/A03/SQLi/A03-SQLi-05-normal-search.png). Cả hai đều có mã 200. | Chờ |
| Đánh giá đã lưu | Đối chiếu dữ liệu truyền qua HTTP với cách trình duyệt hiển thị cùng đánh giá. | [API trả 201](../ec2-20261228/A03/XSS/A03-XSS-03-post-201.png). [Giao diện hiển thị nguyên văn](../ec2-20261228/A03/XSS/A03-XSS-04-render-literal.png). [Console và DOM](../ec2-20261228/A03/XSS/A03-XSS-05-console-undefined.png) cho kết quả `undefined` và `null`. | Chờ |

## Cách ghi nhận

1. Với mỗi mục, ghi ngày quan sát, phiên bản Burp, mã commit của ứng dụng và nguồn minh chứng. Ghi rõ nếu không xác định được phiên bản. Không lấy mã commit của tài liệu thay cho phiên bản ứng dụng.
2. Chỉ dùng bản đã được thành viên kiểm tra và che thông tin riêng tư. Không đính kèm lịch sử Burp, dữ liệu phiên, thông tin xác thực, dữ liệu cá nhân hay nội dung trao đổi thô. Nếu ảnh chưa đủ chứng minh trạng thái dữ liệu, giữ kết luận ở mức quan sát được.
3. Nhóm xem [kịch bản trình bày](../../../docs/burp/presentation.md), đối chiếu từng mục và ghi rõ mục nào còn thiếu. Giữ nguyên ô chờ nếu chưa có người xác nhận.

## Biên bản nhóm

| Trường | Ghi nhận |
| --- | --- |
| Ngày và người đại diện xác nhận | Chưa có |
| Mã commit tài liệu đã xem | Chưa có |
| Kết luận và phạm vi được chấp nhận | Chưa có |
| Việc còn lại | Nhóm rà chéo phần local và bốn đối chứng EC2. [Ảnh A07-04](../ec2-20261228/A07/A07-04-ten-401.png) ghi riêng chuỗi mười phản hồi 401 rồi một phản hồi 429. |

Khi có xác nhận thực tế, cập nhật [checklist dự án](../../../wiki/CURRENT_STATUS.md) theo từng mục. Review và phê duyệt PR được ghi riêng trên GitHub.
