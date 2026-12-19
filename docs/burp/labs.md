# Bốn nhóm lỗi web và cách phòng thủ

Tài liệu giải thích các cơ chế bảo vệ của KEVILO local. [Biên bản đối chiếu](audit.md) liệt kê nguồn và phần minh chứng còn thiếu cho từng kết luận.

## A01 · Quyền đọc, sửa và hủy đơn hàng

**Nguyên nhân.** Đăng nhập xác định người dùng nhưng chưa chứng minh người đó có quyền trên một đơn cụ thể. Nếu backend chỉ dựa vào mã đơn, việc ẩn nút trên giao diện không ngăn được truy cập ngoài quyền.

**Cách vá.** [Dịch vụ đơn hàng](../../website/backend/src/services/order-service.ts) ràng buộc đơn với danh tính đã xác thực đối với khách hàng thông thường. Quyền quản trị được xét riêng. Với thao tác ghi, điều kiện quyền sở hữu và trạng thái hợp lệ phải được kiểm tra ngay khi cập nhật dữ liệu.

**Kết luận cần bảo vệ.** Chủ đơn vẫn dùng được chức năng hợp lệ. Khi từ chối thay đổi, thông tin đơn và tồn kho phải được giữ nguyên. Minh chứng quyền đọc không thay thế minh chứng quyền sửa hay hủy.

## A03 · SQL Injection trong tìm kiếm

**Nguyên nhân.** Ghép trực tiếp văn bản tìm kiếm vào câu truy vấn làm mất ranh giới giữa dữ liệu và cú pháp SQL.

**Cách vá.** [Dịch vụ sản phẩm](../../website/backend/src/services/product-service.ts) dùng bộ lọc Prisma `contains` để xử lý từ khóa như dữ liệu. Nếu cần SQL trực tiếp, dùng truy vấn tham số hóa và giữ cấu trúc câu lệnh cố định.

**Kết luận cần bảo vệ.** Kết quả phải đúng với điều kiện tìm kiếm và chức năng tìm kiếm hợp lệ vẫn hoạt động. Việc khôi phục ảnh sản phẩm trong PR #81 là sửa hiển thị, tách biệt với biện pháp phòng SQL Injection.

## A03 · Stored XSS trong đánh giá

**Nguyên nhân.** Đánh giá lưu trong cơ sở dữ liệu vẫn là nội dung do người dùng cung cấp. Nếu giao diện diễn giải nội dung đó như HTML, trình duyệt có thể coi dữ liệu là mã.

**Cách vá.** [Trang chi tiết sản phẩm](../../website/frontend/src/pages/ProductDetailPage.tsx) hiển thị bình luận bằng cơ chế kết xuất văn bản của React. Không đưa nội dung chưa tin cậy vào vùng kết xuất HTML trực tiếp.

**Kết luận cần bảo vệ.** Nội dung vẫn đọc được sau khi tải lại và trình duyệt xử lý nó như văn bản. Burp cho thấy dữ liệu đi qua ứng dụng. Bằng chứng về cách hiển thị và thực thi thuộc về trình duyệt.

## A07 · Giới hạn đăng nhập

**Nguyên nhân.** Việc từ chối từng lần xác thực sai không giới hạn tần suất thử và chi phí xử lý tích lũy.

**Cách vá.** [Tuyến xác thực](../../website/backend/src/routes/auth-routes.ts) đặt `loginLimiter` trước bước truy cập phiên và kiểm tra thông tin đăng nhập. Cấu hình hiện tại giới hạn 10 lần trong 15 phút theo IP và bỏ qua các lần thành công khi tính bộ đếm.

**Kết luận cần bảo vệ.** Phân biệt từ chối do xác thực sai với từ chối do vượt giới hạn. Bộ đếm trong bộ nhớ của một tiến trình không bảo đảm các máy chủ khác dùng chung trạng thái.
