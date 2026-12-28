# Đọc luồng HTTP của KEVILO bằng Burp Suite Community

Sau bài này, bạn có thể chọn một thao tác trên KEVILO, tìm request tương ứng trong Burp, đọc kết quả và chỉ ra dòng xử lý quyết định kết quả đó. Dùng máy kiểm thử local với dữ liệu giả. Burp chạy độc lập với website.

Nếu chuẩn bị bảo vệ đồ án, mở [kịch bản trình diễn trên lớp](presentation.md). Khi đối chiếu kết quả, xem [nguồn minh chứng](audit.md) và dùng [phiếu nghiệm thu giai đoạn 1](../../evidence/TEST-02/burp-local/README.md) để ghi nhận kết luận của nhóm.

**Buổi demo sau vá trên EC2 ngày 28/12/2026** có [25 ảnh đã che theo từng ca](../../evidence/TEST-02/ec2-20261228/README.md). [Phụ lục I của báo cáo](../../Bao-cao_PBL4.pdf) tóm tắt kết quả và dẫn đến từng ảnh. Phần thực hành bên dưới vẫn dùng máy cục bộ.

## Chuẩn bị

[Tải bản Word hướng dẫn thực hành](Huong-dan-Burp-Suite-KEVILO.docx). Bản Word có sáu hình thao tác với danh mục. [Ảnh phạm vi local](screenshots/07-target-scope.png) minh họa riêng mục **Target → Scope** cho KEVILO trên máy cá nhân.

1. Chuẩn bị môi trường theo [Local nhanh trên Windows](../../website/README.md#local-nhanh-tren-windows). Với buổi quan sát secure, từ gốc repo chạy `.\dev up`. Launcher quản lý API và frontend, ép cả bốn cờ lab về false trong process con. Dùng riêng phiên launcher này, tránh chạy thêm một API hoặc Vite bằng tay.
2. Mở **Burp Suite Community Edition**. Chọn **Temporary project in memory → Next → Use Burp defaults → Start Burp**. Nếu máy chưa có Burp, dùng bộ cài Community của PortSwigger. [Hướng dẫn cài đặt](https://portswigger.net/burp/documentation/desktop/getting-started/download-and-install)
3. Tại **Proxy → Intercept**, giữ **Intercept off**, rồi bấm **Open browser**. Nhập `http://127.0.0.1:5173/products` trong trình duyệt vừa mở. Cổng **5173** là website KEVILO. Cổng **8080** là listener của Burp trong ảnh. Intercept off cho request đi ngay và vẫn ghi lịch sử.

![Tab Proxy với Intercept off ở bên trái và Open browser ở bên phải](screenshots/01-proxy-open-browser.jpg)

Các ảnh Burp trong bài chụp trên **Community Edition v2026.11.3** với hai request danh mục KEVILO local, sử dụng dữ liệu mẫu.

```mermaid
sequenceDiagram
    participant C as Chromium của Burp
    participant P as Burp Proxy
    participant V as Vite (5173)
    participant A as Express API
    participant D as PostgreSQL
    C->>P: GET /api/products
    P->>V: Chuyển request
    V->>A: Proxy đường dẫn /api/
    A->>D: Prisma đọc danh mục
    D-->>A: Các sản phẩm
    A-->>V: HTTP 200 + JSON
    V-->>P: Chuyển response
    P-->>C: React nhận JSON và hiện thẻ sản phẩm
```

![Ảnh chụp danh mục KEVILO từ Chromium trên máy local](catalogue-local.png)

Ảnh chụp lúc kiểm tra secure trên máy local. Khi tải trang, Chromium nhận HTTP 200 cho danh mục gồm 11 sản phẩm. Ảnh minh họa đầu trình duyệt của sơ đồ.

## Đọc request và response trong HTTP history

Bấm **Proxy → HTTP history**. Tìm dòng có **Host** là `127.0.0.1:5173`, **Method** là `GET`, **URL** là `/api/products` và **Status code** là `200`. Bấm vào dòng đó. Khung **Request** ở dưới bên trái hiển thị nội dung gửi đi. Khung **Response** ở bên phải hiển thị nội dung server trả về. Cuộn qua các headers để tìm tên sản phẩm trong trường `data`. Đường dẫn `/products` là trang HTML. Đường dẫn `/api/products` trả JSON cho trang.

![HTTP history hiển thị hai GET local và hai khung Request và Response](screenshots/02-http-history.jpg)

## Gửi lại request bằng Repeater

1. Nhấp chuột phải lên dòng `GET /api/products` và chọn **Send to Repeater** (hoặc nhấn **Ctrl+R** khi đã chọn dòng).
2. Chuyển sang tab **Repeater**. Đọc **Target** ở góc trên bên phải và xác nhận là `http://127.0.0.1:5173`.
3. Giữ nguyên request, bấm **Send**. Tìm `HTTP/1.1 200 OK` và tên một sản phẩm trong khung Response. Repeater gửi request riêng, nên kết quả mới xuất hiện trong Burp.

![Menu chuột phải có Send to Repeater và Send to Comparer response](screenshots/03-history-menu.jpg)

![Repeater trả HTTP 200 và JSON danh mục sau khi bấm Send](screenshots/04-repeater.jpg)

## So sánh hai response bằng Comparer

1. Trong trình duyệt, giữ một lượt xem danh mục và tìm thêm từ khóa `khong-co-san-pham-517`. Nếu ô tìm kiếm chưa tạo request, mở trực tiếp `http://127.0.0.1:5173/api/products?search=khong-co-san-pham-517` trong trình duyệt Burp.
2. Quay lại **HTTP history**. Với từng dòng, nhấp chuột phải và chọn **Send to Comparer (response)** như trong ảnh menu phía trên. Một dòng là danh mục đầy đủ và dòng kia có tham số `search`.
3. Mở **Comparer**, chọn một response ở **Select item 1**, response còn lại ở **Select item 2**, rồi bấm **Words** ở góc dưới bên phải. Hai bên đều trả `200 OK`. Ở cuối response, tìm `"data":[]` của lượt không có kết quả và danh sách sản phẩm của lượt còn lại.

![Comparer có hai response đã chọn và nút Words](screenshots/05-comparer-select.jpg)

![Kết quả Words: danh sách rỗng bên trái và danh sách có sản phẩm bên phải](screenshots/06-comparer-result.jpg)

## Cả ba thành viên tự kiểm tra

Mỗi người làm một lượt từ đầu. Kết thúc lượt khi tự tìm được `GET /api/products` trong History, gửi lại thành công ở Repeater và giải thích vì sao hai response trong Comparer cùng trả 200 dù dữ liệu khác nhau. Sau đó, dùng [bốn bài đọc HTTP và mã nguồn](labs.md) để tập giải thích các kết quả phòng vệ. Khi chụp thêm ảnh, dùng vùng path/status hoặc dữ liệu công khai của danh mục. Đóng project tạm và chạy `.\dev down` khi nhóm kết thúc buổi tập.

Nếu History trống, kiểm tra lại listener, mở trang bằng **Open browser**, tắt bộ lọc và tải lại. Nếu request đứng chờ, xem tab Intercept. Nếu trang mở được nhưng API lỗi, kiểm tra health theo README website và đối chiếu status API trước khi kết luận về lab.

Community hỗ trợ quan sát, phát lại và so sánh HTTP thủ công. Quét web tự động bằng Burp Scanner là tính năng Professional. Việc vá lỗi diễn ra ở source backend/frontend. Với A05, kết nối TCP, baseline và cảnh báo Discord/Telegram, tiếp tục dùng [External Scanner](../../scanner/README.md). Listener của Burp cũng dùng một cổng TCP, nên đóng Burp trước bài đo baseline nếu hai bài dùng cùng cổng.
