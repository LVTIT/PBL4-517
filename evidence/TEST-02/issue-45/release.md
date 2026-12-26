# Bản web đang chạy trên EC2 và thời điểm build

Refs #45. Related to #86, #87. Giờ Việt Nam, UTC+7.
Ngày 23/12/2026 từ 15:49 đến 15:50, Thương đối chiếu qua AWS Session Manager
trên EC2 web đang phục vụ KEVILO. Chỉ đọc các trường cần thiết, không dựng
lại hoặc khởi động lại web. Phiên đã đóng.

## A10 · Phân biệt lúc build với lúc đưa bản web vào sử dụng

Đối chiếu tên thư mục làm việc trong nhật ký npm với thư mục dựng tạm
trong [quy trình kích hoạt bản web](../../UI-01/ec2-checkout-phone-20261019/activate.sh).
Cả ba lần thuộc cùng bản dựng ngày 19/10/2026. Thời điểm npm lấy theo
tên tệp nhật ký UTC, không phải lúc tiến trình biên dịch con bắt đầu.
Thời điểm ghi cuối lấy từ mtime của chính nhật ký, chỉ dùng làm mốc đối chiếu.

| Thành phần | Bắt đầu log npm | Ghi cuối | Tác vụ | Mã thoát |
|---|---|---|---|---:|
| Backend lần đầu | 16:27:50,165 | 16:28:07,222 | npm run build | 134 |
| Backend lần kế tiếp | 16:28:42,155 | 16:28:48,614 | npm run build | 0 |
| Frontend | 16:28:52,455 | 16:28:54,336 | npm run build | 0 |

Hai lần thành công dùng Node.js 24.21.0 và npm 11.19.0 trên Linux.
Mã 134 cho biết lần đầu thất bại. Không có đủ căn cứ từ mã này để xác định
nguyên nhân. Không lấy thời điểm sửa index.html làm thời điểm bắt đầu build.

[Deployment 7170372890](https://github.com/LVTIT/PBL4-517/deployments/activity_log?environments_filter=production)
ghi SHA `601c2374d3b2ca4b88e00cd33fcd925ee3fde5da`, tạo lúc 16:35:35,
in_progress lúc 16:35:53 và success lúc 16:39:03 ngày 19/10.
[Biên bản gốc](../../UI-01/ec2-checkout-phone-20261019/README.md)
ghi kích hoạt lúc **16:37:29**. Mốc này nằm trong khoảng triển khai.

## Đối chiếu nội dung lúc 15:50:18 ngày 23/12

1. Xác định thư mục ứng dụng từ WorkingDirectory của pbl4-backend.
   Kiểm tra SHA-256 của danh mục tệp lưu cùng hồ sơ phát hành.
   Giá trị `f3eedff0da4caaae54c367c75395af8af7c71f98c2d35d2a98ad872e24a5a2f3`
   trùng mã được cố định trong quy trình kích hoạt.
2. Đếm 70 dòng, gồm 34 mục thuộc website/backend/dist và 36 mục thuộc
   website/frontend/dist. Đối chiếu danh mục đó với tệp tại thư mục
   ứng dụng bằng `sha256sum --check --strict --status`, mã thoát 0.
3. Kết luận 70 mục có trong danh mục đều khớp tại thời điểm kiểm tra.
   Phép đối chiếu không kiểm tra tệp ngoài danh mục, trạng thái bộ nhớ,
   cấu hình riêng, dữ liệu, Nginx hoặc biến môi trường.

## B16 · Giới hạn khi ghép báo cáo

[Phiên ẩn danh trên EC2 và kiểm thử cục bộ cùng SHA](https://github.com/LVTIT/PBL4-517/blob/7e7d6c2fe568b6b5eb40156498b0fad8e6b3e33c/evidence/TEST-02/issue-86/web-release.md)
là hai nhóm bằng chứng. Không gán phần auditLogin được bổ sung ở
6a2e4af cho bản 601c237. Cũng không có căn cứ dùng SHA trên máy web
để định danh hai bản local ngày 21/12. Nếu không tìm được log liên kết
hai bản đó với Git, dùng kết quả có SHA rõ ràng trong [bảng kiểm](README.md)
và giữ số liệu ngày 21/12 ở phần lịch sử chưa xác minh.
