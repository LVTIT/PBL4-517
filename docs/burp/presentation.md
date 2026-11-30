# Kịch bản trình diễn KEVILO bằng Burp Suite Community

**Thời lượng 10 phút.** Chiếu cửa sổ Burp và trình duyệt KEVILO cạnh nhau. Mở sẵn [bốn bài lab và ma trận kết quả](labs.md) cùng [biên bản hồi quy](audit.md) để chuyển nhanh sang bằng chứng trước và sau phòng vệ.

## Trước khi trình chiếu

- Khởi động KEVILO secure theo [hướng dẫn chuẩn bị](README.md). Dùng dữ liệu giả và một cửa sổ trình duyệt riêng. Mở sẵn trang danh mục, một đơn của tài khoản demo và một sản phẩm có review fixture.
- Trong Burp, dùng **Proxy → HTTP history** để xem traffic local. Thực hiện trước một lượt xem danh mục. Kiểm tra History có dòng `GET /api/products` trả 200.
- Khi chiếu phiên đăng nhập, thu gọn request body và headers chứa thông tin phiên. Chỉ chiếu method, path, status và nội dung đã kiểm tra.

## Thứ tự trên màn hình

| Thời gian | Chiếu gì | Nói gì |
| --- | --- | --- |
| 0–2 phút | Mở **Sản phẩm** trong trình duyệt của Burp, chọn `GET /api/products` trong **HTTP history**, rồi gửi lại bằng **Repeater** | Request mang method và đường dẫn. Response mang status và JSON. Chỉ tên một sản phẩm xuất hiện trong cả JSON lẫn trang. |
| 2–4 phút | Mở đơn của tài khoản demo. Trong History, chọn GET chi tiết đơn và chỉ status 200. Mở dòng đối chiếu IDOR trong ma trận | Chủ đơn đọc được đơn của mình. Kết quả hồi quy ghi nhận 403 khi tài khoản khác yêu cầu đơn ở chế độ secure. Chỉ điều kiện chủ sở hữu trong `getOrderById`. |
| 4–6 phút | Tìm tên một sản phẩm có thật và một tên hư cấu. Gửi hai response từ History sang **Comparer → Words**. Chiếu dòng SQL Injection trong ma trận | Hai response có thể đều là 200 dù số sản phẩm khác nhau. So sánh trường `data` trong JSON và chỉ bộ lọc `contains` trong `listProducts`. |
| 6–8 phút | Tải lại trang có review fixture. Chỉ comment trong response JSON của GET chi tiết sản phẩm, rồi mở **Elements** để xem comment là text trong chế độ secure | Review đã được đọc lại từ dữ liệu lưu. Khi giải thích kết quả vulnerable, dùng bằng chứng Chromium trong biên bản. Chỉ hai cách hiển thị comment trong `ProductDetailPage`. |
| 8–10 phút | Đăng nhập một lần bằng tài khoản giả. Trong History, chiếu status của login và request đọc phiên. Mở dòng Authentication trong ma trận | 401 là từ chối xác thực và 429 là giới hạn request. Chỉ vị trí của `loginLimiter` trước bước kiểm tra mật khẩu. |

## Ghi nhận sau buổi demo

Ghi ngày, commit, phiên bản Burp và kết quả mỗi lượt. Chụp ảnh **HTTP history**, **Repeater**, **Comparer** và **Elements** sau khi kiểm tra vùng chụp. Đánh dấu mỗi kết quả là quan sát trực tiếp hoặc hồi quy đã ghi trước buổi trình chiếu. Nhờ người review xác nhận phần nào đã được nhóm giải thích trên lớp.

Nếu phần giám sát TCP được hỏi riêng, mở [bằng chứng Nmap và cảnh báo Discord/Telegram](../../evidence/MON-01/website-demo-20261128/README.md).
