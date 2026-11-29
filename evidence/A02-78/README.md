# A02:2021 — Địa chỉ giao hàng qua HTTP và HTTPS

Ngày kiểm tra 29/11/2026. Refs #78, liên quan #14 và #44. Website được build từ `1444cb96e6956f893cc632021a28d57b2304cf1e`. Mã chạy demo và bài kiểm thử trình duyệt nằm cùng phiên bản với hồ sơ này.

## Kết quả đã quan sát

| Phép kiểm tra | Kết quả |
|---|---|
| Mẫu HTTP trong bộ nhớ | Trường `shippingAddress` chứa nguyên văn `123 Đường Demo`. Mẫu gồm một sản phẩm và thông tin người nhận giả. |
| TLS trong bộ nhớ | Hai đầu bắt tay TLS 1.3, xác thực tên `localhost`. Bản ghi ứng dụng dài 336 byte trong lượt kiểm tra. Địa chỉ không xuất hiện dạng UTF-8 trong bản ghi. Sau giải mã, yêu cầu khớp mẫu HTTP từng byte. |
| Đối chứng chứng chỉ | Cùng chứng chỉ nhưng xác thực tên `other.invalid` bị từ chối với `SSLCertVerificationError`. |
| Checkout trên bản build thật | Chromium xác thực chứng chỉ do CA riêng của lab cấp cho `localhost`. Kết nối TLS 1.3 đến Nginx. Từ danh mục đến màn hình xác nhận, toàn bộ tài nguyên và API quan sát được dùng cùng origin HTTPS. Trình duyệt không báo mixed content. |
| Đặt đơn với tư cách khách vãng lai | Yêu cầu đầu tiên gửi đơn là `POST /api/orders` qua HTTPS, không qua chuyển hướng. Express trả **201** cùng địa chỉ và số điện thoại giả đã nhập. Trang “Đặt hàng thành công!” hiển thị đúng địa chỉ. |
| Lưu đơn | Truy vấn bảng `Order` trên PostgreSQL thử nghiệm sau checkout tìm thấy đúng một đơn mang địa chỉ mẫu và số điện thoại `0000000000`. |

Lượt kiểm tra dùng Debian 13, Python 3.12, OpenSSL 3.5, Chromium 153, Nginx 1.26, Node.js 24 và PostgreSQL 16.16. Database được tạo mới, áp dụng bốn migration và seed danh mục. Backend dùng production profile, cookie Secure và tin cậy proxy loopback. CA chỉ được tin cậy trong môi trường trình duyệt thử nghiệm. Lượt này chạy trên máy local. [Biên bản checkout HTTPS trên EC2 trước đây](../WEB-04/09-cart-order.txt) ghi nhận lần triển khai khác.

## Chạy lại

**1. So sánh dữ liệu đường truyền.** Tại thư mục gốc:

```sh
python scripts/demo/cli.py a02
python -m unittest discover -s scripts/demo/tests -v
```

Mẫu HTTP được dựng từ dữ liệu giả, không gửi ra mạng. Với cùng dãy byte, [demo](../../scripts/demo/transport.py) đọc bản ghi mã hóa do TLS tạo trước khi giao cho đầu nhận. Bản ghi này minh họa dữ liệu giữa hai đầu TLS, không phải bản bắt gói từ EC2.

**2. Đối chứng trên website.** Chuẩn bị [bản build và PostgreSQL lab đã seed](../../website/README.md), đặt [Nginx trước frontend và API](../../docs/aws/ec2-deployment-review.md). Dùng cổng HTTPS loopback của lab, chứng chỉ khớp hostname và CA được trình duyệt thử nghiệm tin cậy. Đặt `TRUST_PROXY=loopback` cho backend phía sau Nginx. Bài kiểm thử tạo một đơn khách vãng lai và giảm tồn kho một bàn phím Mini 68 trong **database thử nghiệm** cho mỗi lượt.

Từ thư mục gốc, sau khi cài Chromium cho Playwright của frontend:

```sh
node website/frontend/tests/manual/checkout-https.mjs https://localhost:30784
```

Thay cổng bằng cổng HTTPS thực tế của lab. Có thể đặt `CHROMIUM_EXECUTABLE_PATH` nếu dùng Chromium có sẵn. [Bài kiểm thử](../../website/frontend/tests/manual/checkout-https.mjs) dùng giao diện thật, từ chọn sản phẩm đến xác nhận. Khi kiểm tra thủ công, so sánh địa chỉ và số điện thoại trên đơn mới với dữ liệu ở bảng trên. DevTools cho biết URL và trạng thái 201; phần Payload là dữ liệu ở phía trình duyệt.

## Đối chiếu mã nguồn

- [CartPage.tsx](../../website/frontend/src/pages/CartPage.tsx) tạo dữ liệu giao hàng và gọi `post('/orders', ...)`. [api.ts](../../website/frontend/src/services/api.ts) lấy CSRF token rồi gửi đến đường dẫn tương đối `/api/orders`. Từ trang HTTPS, cả hai yêu cầu dùng HTTPS ngay lần đầu.
- [Cấu hình Nginx](../../docs/aws/ec2-deployment-review.md) kết thúc TLS rồi chuyển tiếp nội bộ tới Express trên loopback. Chuyển hướng 308 phục vụ việc mở trang bằng HTTP; nếu gửi sẵn dữ liệu riêng qua HTTP thì dữ liệu đã đi qua mạng trước khi nhận phản hồi chuyển hướng.
- [OWASP A02:2021 – Cryptographic Failures](https://owasp.org/Top10/2021/A02_2021-Cryptographic_Failures/) xếp truyền dữ liệu nhạy cảm ở dạng rõ vào nhóm lỗi mật mã.
