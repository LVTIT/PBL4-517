# B16 — Đối chiếu đúng mã web đang triển khai

Refs #86. Related to #44, #45, #87. Thời gian ngày 23/12/2026, UTC+7.
Kiểm tra hai lớp riêng để tránh suy diễn từ máy phát triển sang AWS.

## Phiên ẩn danh trên EC2

Mã web tại thời điểm kiểm tra là 601c2374d3b2ca4b88e00cd33fcd925ee3fde5da
theo [biên bản máy chủ](README.md). Kiểm tra sau khi tắt chế độ demo.
Dùng kết nối HTTPS có xác minh TLS trên máy phát triển, không dùng tài khoản
hoặc đơn của người khác. Cookie và token chỉ tồn tại trong bộ nhớ phiên thử.

| Thời điểm | Bước | Kỳ vọng và quan sát |
|---|---|---|
| 15:09:44 | Khởi tạo CSRF cho một phiên mới | HTTP 200, Cache-Control no-store, token dài 64 ký tự. Cookie có Secure, HttpOnly, SameSite=Lax, Path=/api |
| 15:09:44–45 | Kiểm tra người dùng hiện tại bằng cookie này | HTTP 200, không có người đăng nhập |
| 15:09:45 | Đăng xuất phiên vừa tạo với token hợp lệ | HTTP 200, cookie được xóa, user vẫn null |

Kết quả xác nhận phát hành cookie và đường đi hợp lệ. Chưa kết luận việc
từ chối token sai, quyền sửa đơn và giới hạn xác thực trên máy công khai.

## Build lại trên Windows và kiểm tra riêng

Xuất riêng website/backend từ Git bằng git archive ở đúng SHA trên.
Tệp package-lock.json sau cài giữ Git blob fbe74533c9a5653d5026efbdc61ad38a8804b5ad.
Không dùng tệp môi trường từ repo. Node 24.11.0, npm 11.6.1, PostgreSQL
16.15 mới, chỉ loopback, dữ liệu seed thử, NODE_ENV=test, cờ demo tắt.
Web EC2 dùng Linux, Node 24.21.0, Nginx và HTTPS. Cùng mã không đồng nghĩa
cùng hệ điều hành, dữ liệu, cấu hình hoặc tệp nhị phân.

| Thời điểm | Thực hiện | Kết quả |
|---|---|---|
| 15:10:49 | npm ci từ lockfile | Cài thành công |
| 15:10:55 | npm run build | Sinh Prisma Client và biên dịch TypeScript thành công |
| 15:11:00–02 | npm run prisma:migrate và npm run prisma:seed | Áp dụng migration, tạo mẫu trên cụm riêng |
| 15:11:05–08 | node dist/server.js, health, node --test --test-reporter=tap tests/api.integration.test.mjs | [16 kiểm thử con và 1 nhóm cha](integration.txt) đạt, 0 lỗi, 0 bỏ qua, 2.760,647 ms |
| 15:11:08 | Kết thúc dịch vụ cục bộ và PostgreSQL tạm | pg_ctl xác nhận server stopped |

Hai lần chuẩn bị trước không vào được bộ test do initdb trên Windows không
đọc mật khẩu từ dấu gạch ngang và tiến trình con giữ ống đầu ra. Đã chuyển
sang tệp khởi tạo riêng dùng một lần và tách luồng đầu ra của pg_ctl. Các
lượt này không được tính là ca kiểm thử. Không lưu thông tin đăng nhập.

Tệp kiểm thử có SHA-256
`fdaf4257751f2f6583018e62135e53017f16aa05af0f6cb4fc9b2f06bbef6318`.
[Đối chiếu mã kiểm thử](https://github.com/LVTIT/PBL4-517/blob/601c2374d3b2ca4b88e00cd33fcd925ee3fde5da/website/backend/tests/api.integration.test.mjs).

- Phiên và CSRF. Thiếu token trả 403 CSRF_INVALID. Đăng nhập đúng đổi
  phiên. Phiên cũ mất hiệu lực khi đăng xuất. Client khác phục hồi được
  phiên hợp lệ theo điều kiện của bộ kiểm thử.
- Quyền đơn hàng. Hai tài khoản thử tách biệt. Chủ đơn đọc và cập nhật
  thành công. Tài khoản còn lại nhận 403 khi đọc, sửa và hủy đơn đó.
- Bộ giới hạn. Lúc 15:11:29, nạp **riêng middleware giới hạn** đã biên dịch
  từ auth-routes.js vào route thử trên loopback với hàm trả mã cố định.
  Hai phản hồi 204 không bị tính, tiếp theo 10 phản hồi 400 rồi 2 phản hồi
  429. Hàm trả mã chỉ được gọi 12 lần. Không gọi đường đăng nhập hay gửi
  thông tin xác thực. Phép thử này nằm ngoài 17 kết quả trên, không kiểm
  chứng thời điểm đặt lại sau 15 phút, proxy hoặc ngưỡng trên AWS.

So với main 31909ae, bản triển khai chưa có phần auditLogin mới và cách
kiểm soát APP_PROFILE trong lib/config.ts đã khác. Không dùng kết quả CI
của 31909ae thay cho hồ sơ 601c237. Kết luận OWASP trong Word phải nêu rõ
các kiểm thử có dữ liệu mẫu chỉ diễn ra cục bộ.
