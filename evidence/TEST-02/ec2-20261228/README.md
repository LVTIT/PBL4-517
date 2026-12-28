# KEVILO trên EC2 · Kiểm chứng sau vá ngày 28/12/2026

Refs #83. Related to #44, #45, #87.

API trên EC2 từ chối cả ba thao tác trên đơn của khách khác và vẫn cho chủ đơn thao tác. Hai mẫu tìm kiếm trả danh sách rỗng, còn từ khóa hợp lệ trả đúng sản phẩm. Trình duyệt hiển thị đánh giá thử dưới dạng văn bản. Sau mười lần đăng nhập trả 401, lần thứ 11 trong ảnh trả 429. Hai phản hồi 401 và 429 ở các lượt trước có mã khớp với nhật ký máy chủ.

Buổi demo cung cấp **đủ bốn ảnh Burp chuyển tiếp** từ [phiếu giai đoạn 1](../burp-local/README.md) cho sửa đơn, hủy đơn, tìm kiếm UNION và gửi đánh giá. [Ảnh A07-04](A07/A07-04-ten-401.png) bổ sung chuỗi đăng nhập đầy đủ trong lượt 16:16–16:17.

## Phạm vi và nguồn

- Thành viên thực hiện demo trên KEVILO qua HTTPS với tài khoản và dữ liệu thử. Hồ sơ gồm 25 ảnh đã che, lấy từ Burp, trình duyệt và nhật ký EC2. Không xác định được số phiên bản Burp từ ảnh. Thời gian dưới đây theo giờ Việt Nam (UTC+7), trừ các mốc ghi rõ UTC.
- Mốc đối chiếu là [`bf99eeb`](https://github.com/LVTIT/PBL4-517/commit/bf99eeb4cac296f9b6c41f81016778ba4a1f8d04) theo thông tin buổi demo và [hồ sơ phát hành ngày 27/12](../issue-83-final/README.md). [Phiếu phát hành](../issue-83-final/release.json) ghi 74/74 tệp khớp, các cờ demo tắt. Bộ ảnh ngày 28/12 không kèm phản hồi phiên bản độc lập. Nhánh tài liệu xuất phát từ [`main` tại `25ea94c`](https://github.com/LVTIT/PBL4-517/commit/25ea94c745f0516c32a03346e1d978c425048a5a). Hai mốc có cùng mã trong `website/backend/src` và `website/frontend/src`.
- Các hình trước vá thuộc [báo cáo lab](../../../TrucquanCacloi.docx) và [hồ sơ A09 cục bộ](../../OWASP-05/README.md). Đối chứng tự động xem [CI và các ca dùng cơ sở dữ liệu tạm ngày 27/12](../issue-83-final/README.md). Phần dưới chỉ kết luận cho những hành vi nhìn thấy trong bản chụp sau vá trên EC2.

## 1. A01 · Quyền trên đơn hàng

[Đơn của KH2 khi tạo](A01/A01-KH2-create-201.png) nhận **201**, mã bắt đầu bằng `12ba61df`, trạng thái `PENDING`, một bàn phím Mini 68, tổng 790.000 đồng. Đơn đối chứng của KH1 bắt đầu bằng `d37791c3`. Mỗi liên kết trong bảng mở ảnh của đúng thao tác.

| Thao tác của KH1 | Đơn KH2 | Đơn KH1 |
|---|---|---|
| Xem chi tiết | [403 FORBIDDEN](A01/A01-03-get-403.png) | [200, đúng đơn của KH1](A01/A01-08-owner-get-200.png) |
| Sửa địa chỉ | [403 FORBIDDEN](A01/A01-04-patch-403.png) | [200, địa chỉ thử đã đổi](A01/A01-09-owner-patch-200.png) |
| Hủy đơn | [403 FORBIDDEN](A01/A01-05-cancel-403.png) | [200, trạng thái CANCELLED](A01/A01-10-owner-cancel-200.png) |

[KH2 xem lại lịch sử](A01/A01-06-order-unchanged.png) vẫn thấy đơn chờ xử lý, địa chỉ thử ban đầu, số lượng và tổng tiền như lúc tạo. Cả ba phản hồi từ chối đều ghi `FORBIDDEN`. [Dịch vụ đơn hàng](../../../website/backend/src/services/order-service.ts) kiểm tra chủ đơn khi truy vấn dữ liệu của khách.

[Tại 14:52:44](A01/A01-07-stock-16.png) và [tại 15:21:34](A03/SQLi/A03-SQLi-05-normal-search.png), Mini 68 đều còn 16 sản phẩm. Cả hai mốc đều sau lần từ chối hủy lúc 14:27:57. Chưa có cặp số đo kho sát trước và sau thao tác đó. Dãy 18 → 17 → 18 thuộc [kiểm thử Windows riêng](../issue-83-final/order-test.txt).

## 2. A03 · Hai cách kiểm tra dữ liệu đầu vào

| Ca | Phản hồi và đối chứng | Cách đọc |
|---|---|---|
| SQL Injection | [Mẫu điều kiện luôn đúng](A03/SQLi/A03-SQLi-03-tautology-0.png) và [mẫu UNION](A03/SQLi/A03-SQLi-04-union-0.png) đều trả **200** với `data: []`. [Từ khóa Mini 68](A03/SQLi/A03-SQLi-05-normal-search.png) trả **200** và hiện Bàn phím cơ Mini 68. | Cần xem cả tập kết quả. [Dịch vụ sản phẩm](../../../website/backend/src/services/product-service.ts) truyền từ khóa vào bộ lọc Prisma. |
| Stored XSS | [Phản hồi 201](A03/XSS/A03-XSS-03-post-201.png) chứa nội dung vừa gửi. [Trang sản phẩm](A03/XSS/A03-XSS-04-render-literal.png) hiện nguyên văn đánh giá. [Console và DOM](A03/XSS/A03-XSS-05-console-undefined.png) cho `undefined` với biến đánh dấu và `null` khi tìm phần tử ảnh tương ứng. | 201 xác nhận thao tác tạo. Trình duyệt cho thấy [giao diện](../../../website/frontend/src/pages/ProductDetailPage.tsx) hiển thị văn bản và chưa ghi nhận mã chạy trong mẫu này. |

## 3. A07 và A09 · Đăng nhập và nhật ký

[Đăng nhập hợp lệ](A07/A07-03-control-login-200.png) trả **200** trước khi bị giới hạn. [Đối chứng phiên](A09/A09-05-valid-login.png) cho thấy `/api/auth/me` trả **200** với người dùng KH1. Đây là hai quan sát riêng.

### Lượt 16:16–16:17 · Xác định thứ tự phản hồi

Trong [lịch sử A07-04](A07/A07-04-ten-401.png), cột URL đang được sắp xếp. Đọc theo cột giờ của riêng các dòng `POST /api/auth/login`. Từ 16:16:47 đến 16:17:06 có **10 phản hồi 401**. Lúc **16:17:08**, dòng đăng nhập thứ 11 trả **429**. Các dòng GET lấy CSRF không tính vào 11 lượt. Kết quả phù hợp với [cấu hình](../../../website/backend/src/routes/auth-routes.ts) giới hạn 10 lần trong 15 phút và bỏ qua đăng nhập thành công.

[Nhật ký bổ sung](A07/A07-journal-161708.png) ghi `auth.login_rate_limited` mức `warn`, mã 429 lúc 09:17:08 UTC, cùng giây với 16:17:08 tại Việt Nam. Ảnh lịch sử không hiện mã yêu cầu nên chỉ đối chiếu được theo giờ và trạng thái. Không ghép dòng này với phản hồi chi tiết ở lượt 15:28.

### Các lượt trước · Tra cứu theo mã yêu cầu

Đối chiếu `X-Request-Id` trong phản hồi với `requestId` trong nhật ký. Các mốc ở bảng dùng UTC ngày 28/12/2026. Hai hàng là hai yêu cầu khác nhau.

| Phản hồi | Thời điểm nhật ký và mức | Sự kiện | Mã khớp ở hai phía |
|---|---|---|---|
| [401 INVALID_CREDENTIALS](A09/A09-03-burp-401.png) | 06:53:09.986 · info | [auth.login_failed, dòng thứ hai](A09/A09-04-journal-match.png) | `72bcd9f9-b954-43f7-a212-83e5592944d5` |
| [429 TOO_MANY_ATTEMPTS](A07/A07-05-429.png) | 08:28:20.788 · warn | [auth.login_rate_limited](A07/A07-06-journal-429.png) | `9a36f4d0-bbb0-498d-9ffe-a173ad5fa481` |

- [Lịch sử lúc 15:27–15:28](A07/A07-history-partial.png) chỉ hiện 8 dòng đăng nhập trả 401 và 2 dòng trả 429. Dữ liệu này được lưu riêng với lượt 16:16–16:17.
- **Thời gian chờ.** [Giao diện](A07/A07-07-login-ui-429.png) thông báo 15 phút. Phản hồi 429 được đối chiếu ghi `Retry-After` là 538 giây. Giao diện nêu độ dài cửa sổ giới hạn. Header cho biết thời gian chờ của yêu cầu cụ thể.
- **Truy vết.** [Middleware nhật ký](../../../website/backend/src/middleware/login-audit.ts) ghi cảnh báo khi bộ đếm vừa vượt ngưỡng. Hai cặp trên chứng minh có thể tra đúng sự kiện trên EC2. Phạm vi này không bao gồm chuyển cảnh báo tới Telegram hoặc Discord.

## Kiểm tra bộ ảnh

Đã che trực tiếp trên điểm ảnh các thông tin phiên, giá trị xác thực, thông tin liên hệ, mã tài khoản, địa chỉ IP và định danh phiên quản trị. Giữ mã đơn thử và mã yêu cầu để đối chiếu. Các ảnh giữ kích thước của bản nguồn đã nhận. Không lưu tệp dự án Burp, nhật ký thô hay ảnh chưa che trong thư mục này.

Trong Git Bash tại thư mục này, chạy `sha256sum -c SHA256SUMS` để đối chiếu 25 tệp với [danh sách SHA-256](SHA256SUMS). Phép kiểm chỉ xác nhận nội dung tệp so với danh sách đã lưu. Việc rà chéo và nghiệm thu của nhóm được theo dõi riêng tại [#83](https://github.com/LVTIT/PBL4-517/issues/83).
