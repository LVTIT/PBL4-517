# Phiếu nghiệm thu giai đoạn 1 · KEVILO local

**Chờ minh chứng và xác nhận của nhóm.** Phiếu này dùng để ghi kết quả thực tế cho [PR #76](https://github.com/LVTIT/PBL4-517/pull/76). Nhóm chưa cung cấp thêm bản chụp hoặc biên bản ngoài kho mã nguồn. Bảng dưới đây mô tả tiêu chí đối chiếu, chưa ghi nhận kết quả mới.

## Phạm vi đã có tài liệu

[Biên bản đối chiếu](../../../docs/burp/audit.md) dẫn tới các hình về quyền đọc đơn, tìm kiếm, hiển thị đánh giá và giới hạn đăng nhập. [Tổng kết kiểm thử tự động trước đây](../pr56-integration-20261026/security-lifecycle.txt) ghi 7 phép kiểm đạt, 0 lỗi, 0 bỏ qua và 0 hủy. Đây là số liệu lịch sử của bộ kiểm thử, không dùng để xác nhận buổi demo Burp.

## Bốn mục chuyển sang giai đoạn 2

Nhóm hoãn thu thập bốn minh chứng dưới đây đến đợt demo bản triển khai. Mỗi mục vẫn đang chờ. Ghi kết quả triển khai riêng với kết quả local. Chỉ trình bày chức năng và biện pháp bảo vệ trên website công khai. Các đối chứng cần môi trường lab phải được giữ riêng.

| Mục | Điều cần xác nhận từ nguồn đã được duyệt | Minh chứng bổ sung | Kết luận nhóm |
| --- | --- | --- | --- |
| Quyền sửa đơn | Quyền sửa được kiểm tra độc lập với quyền đọc. Sau khi bị từ chối, dữ liệu đơn vẫn nguyên vẹn. | Chờ ảnh Burp sau vá và đối chứng trạng thái đơn | Chờ |
| Quyền hủy đơn | Việc từ chối hủy không làm đổi trạng thái đơn hoặc tồn kho. | Chờ ảnh Burp sau vá và đối chứng trạng thái đơn, kho | Chờ |
| Tìm kiếm · UNION | Kết quả phù hợp với phạm vi tìm kiếm. Đối chứng tìm kiếm hợp lệ vẫn hoạt động. | Chờ minh chứng Burp riêng cho biến thể này | Chờ |
| Đánh giá đã lưu | Phân biệt dữ liệu được truyền với cách trình duyệt hiển thị cùng đánh giá dưới dạng văn bản. | Chờ minh chứng Burp tương ứng với đối chứng trình duyệt | Chờ |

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
| Việc còn lại | Xác nhận của nhóm cho phần local. Bốn minh chứng chuyển sang giai đoạn 2. |

Khi có xác nhận thực tế, cập nhật [checklist dự án](../../../wiki/CURRENT_STATUS.md) theo từng mục. Review và phê duyệt PR được ghi riêng trên GitHub.
