# Kịch bản 10 phút · Đối chiếu lab và bản KEVILO sau vá trên EC2

**Mở đầu.** “Nhóm dùng dữ liệu thử để kiểm tra năm tình huống. Ảnh trước vá đến từ môi trường lab. Ngày 28/12, nhóm kiểm tra lại trên EC2 và đối chiếu phản hồi với giao diện hoặc nhật ký máy chủ.”

Mở sẵn [Phụ lục I, trang 96–99](../../Bao-cao_PBL4.pdf), [bộ 25 ảnh đã che](../../evidence/TEST-02/ec2-20261228/README.md) và [bảng đối chiếu nguồn trước vá](audit.md). Dùng ảnh đã lưu khi thuyết trình. Các số hình dưới đây thuộc báo cáo tổng hợp.

| Thời gian | Nội dung trình bày | Điều cần nói rõ |
| --- | --- | --- |
| 0–1 phút | **Bảng 66** · Nêu bối cảnh, hai tài khoản thử và năm ca. | Mốc ứng dụng là `bf99eeb` theo hồ sơ ngày 27/12. Ảnh hôm sau không ghi riêng mã phiên bản. |
| 1–3 phút | **A01** · Chỉ mã 403 ở hình 27 và 28, sau đó mở [lịch sử đơn của KH2](../../evidence/TEST-02/ec2-20261228/A01/A01-06-order-unchanged.png). | Với đơn KH2, KH1 bị từ chối cả đọc, sửa và hủy. Trên đơn của mình, KH1 nhận 200 ở cả ba thao tác. Hai ảnh kho đều chụp sau khi bị từ chối. |
| 3–5 phút | **A03 · SQL Injection** · So sánh hình 29 với [tìm kiếm Mini 68](../../evidence/TEST-02/ec2-20261228/A03/SQLi/A03-SQLi-05-normal-search.png). | Cùng mã 200, hai mẫu thử cho danh sách rỗng và từ khóa hợp lệ cho đúng sản phẩm. |
| 5–7 phút | **A03 · Stored XSS** · Từ hình 30, mở [đánh giá](../../evidence/TEST-02/ec2-20261228/A03/XSS/A03-XSS-04-render-literal.png) và [Console](../../evidence/TEST-02/ec2-20261228/A03/XSS/A03-XSS-05-console-undefined.png). | Mã 201 xác nhận việc lưu. Trình duyệt hiển thị văn bản, biến đánh dấu là `undefined` và phần tử ảnh trả về `null`. |
| 7–9 phút | **A07 và A09** · Đọc hình 31 theo cột giờ, sau đó tra hai mã ở bảng 67. | Lượt 16:17 có mười phản hồi 401 rồi một 429, khớp giờ với nhật ký. Hai cặp có mã yêu cầu khớp lấy từ các lượt trước. |
| 9–10 phút | Trở lại bảng 66 và nêu giới hạn. | Các kết quả chỉ áp dụng cho mẫu đã quan sát. Nhật ký đăng nhập và cảnh báo giám sát hạ tầng có nguồn riêng. |

**Câu kết.** “Trong các ca đã thử trên EC2, chủ đơn vẫn thao tác được, tìm kiếm hợp lệ vẫn trả đúng sản phẩm và đánh giá hiển thị dưới dạng văn bản. Khi máy chủ giới hạn đăng nhập, nhóm tra được sự kiện tương ứng trong nhật ký.”

Khi có câu hỏi về mã nguồn, dùng [bản giải thích nguyên nhân và cách vá](labs.md).
