# OWASP-05 — A09:2021 Security Logging and Monitoring Failures

**Tình huống**. Người dùng nhập sai mật khẩu. Website trả `401`, còn người quản trị cần một sự kiện có thể tra cứu để biết khi nào xảy ra và đối chiếu với yêu cầu HTTP. Khi bộ giới hạn đăng nhập bắt đầu trả `429`, backend ghi thêm một cảnh báo mức `warn`. [OWASP A09:2021](https://top10.owasp.org/2021/A09_2021-Security_Logging_and_Monitoring_Failures/)

## Phạm vi thực nghiệm

Hai lượt kiểm tra dùng cùng frontend KEVILO và PostgreSQL 16 trên máy Windows. API và trình duyệt dùng địa chỉ loopback, các cờ lab đều tắt. Bản trước sửa được build từ `673255b1bb00e7e580a2fe1d76d4733e5c150939`. Bản sau sửa là mã A09 trên nhánh `feature/44-a09-security-logging`, cùng commit nền. Tài khoản khách hàng đến từ seed của cơ sở dữ liệu thử nghiệm riêng. Bản demo ghi nhận đúng thời điểm của từng sự kiện theo UTC.

## Kết quả trước và sau

| Ca thử | Kết quả quan sát | Bằng chứng |
| --- | --- | --- |
| Trước cải tiến, nhập sai mật khẩu một lần | UI báo sai thông tin. API trả `401 INVALID_CREDENTIALS`. Tiến trình backend không có sự kiện `auth.login_*` trong lượt thử. | [Ảnh trước](01-before-login.png) · [Kết quả trước](01-before-login.txt) |
| Sau cải tiến, lặp lại lần nhập sai | UI và `401` giữ nguyên. Backend ghi `auth.login_failed` mức `info`. `X-Request-Id` của phản hồi trùng với `requestId` trong log. | [Ảnh sau](02-after-login.png) · [Kết quả và dòng JSON](02-after-login.txt) |
| Kiểm tra đăng nhập hợp lệ | API trả `200`, `/api/auth/me` xác nhận phiên. Số sự kiện lỗi không tăng. | [Kiểm tra đối chứng](02-after-login.txt) |
| Chạm giới hạn đăng nhập hiện có | Backend trả `429 TOO_MANY_ATTEMPTS`, ghi `auth.login_rate_limited` mức `warn`. Yêu cầu bị chặn tiếp theo vẫn trả `429` và không thêm một cảnh báo. | [Ảnh bị giới hạn](03-rate-limit.png) · [Kết quả và dòng JSON](03-rate-limit.txt) |
| Kiểm thử tự động | Kiểm tra bản ghi thực tế khớp mã yêu cầu, dữ liệu nhạy cảm vắng mặt và kiểm tra hồi quy tích hợp. | [Kết quả kiểm thử](04-local-checks.txt) |

Trong ca `429`, các yêu cầu dùng để lấp phần còn lại của ngưỡng đều là POST loopback trống, nhận `403` vì thiếu CSRF. Bộ giới hạn đếm các yêu cầu này vì nó chạy trước CSRF. Chúng không tạo log `auth.login_failed`. Mỗi bản ghi JSON chỉ có `timestamp`, `level`, `event`, `requestId`, `status` và `sourceIp`.

Hai ảnh `401` giống nhau vì thông báo người dùng nhận được giữ nguyên. Khi trình bày phần khác biệt, đặt hai tệp kết quả `.txt` cạnh nhau để thấy header và bản ghi JSON mới.

## Cách demo lại

1. Chạy PostgreSQL, backend và frontend bằng [hướng dẫn website trên Windows](../../website/README.md#local-nhanh-tren-windows). Dùng cấu hình secure baseline và tài khoản demo đã seed.
2. Mở `http://127.0.0.1:5173/login`, để DevTools ở thẻ **Network**, nhập email demo và một mật khẩu sai dài tối thiểu 8 ký tự. Chọn request `login`. Chụp trang báo lỗi `401` và header phản hồi `X-Request-Id`. Chỉ chụp header này nếu cần đối chiếu, vì Network còn hiển thị cookie và token của phiên.
3. Mở terminal backend. Tìm `auth.login_failed` và đối chiếu `requestId` với header. Sau đó đăng nhập đúng để kiểm tra luồng sử dụng bình thường vẫn hoạt động. Có thể dùng [ảnh đối chứng trước sửa](01-before-login.png) khi trình bày, với [kết quả trước sửa](01-before-login.txt) để giải thích phần thiếu nằm ở log.
4. Để trình bày phần cảnh báo ngưỡng, mở [kết quả `429`](03-rate-limit.txt) và chỉ vào `level: warn`. Có thể chạy lại bài kiểm thử riêng dùng bộ giới hạn trên loopback và xác minh cảnh báo chỉ xuất hiện ở lần vượt ngưỡng đầu của ca thử.

```powershell
cd website/backend
npm.cmd run build
node --test tests/login-audit.test.mjs
```

## Cách giải thích

Kiểm thử riêng dùng ứng dụng Express tối giản để kiểm tra nội dung log và số lần cảnh báo. Trong bộ kiểm thử tích hợp, [ca xác thực qua API thật](../../website/backend/tests/api.integration.test.mjs) kiểm tra định dạng mã yêu cầu trên kết quả 200, 401 và 403, đồng thời đối chiếu hai mã khác nhau cho hai lần xác thực thất bại. Kết quả CI theo từng phiên bản được ghi ở [PR #82](https://github.com/LVTIT/PBL4-517/pull/82).

- **A07** kiểm soát số lần thử đăng nhập và trả `429` khi vượt ngưỡng.
- **A09** ghi lại lần đăng nhập lỗi `401` và lần bắt đầu bị giới hạn `429` để người quản trị tra cứu. Mã yêu cầu do backend tạo nối bản ghi nội bộ với phản hồi trên trình duyệt.
- **Scanner** của đồ án theo dõi cổng TCP. Bài A09 theo dõi sự kiện bên trong website. Nơi quan sát của demo này là terminal backend, với hai mức `info` và `warn`.

Phạm vi nghiệm thu trong thư mục này là đăng nhập local, log tiến trình và cảnh báo mức `warn` của backend. Việc đưa log lên hệ giám sát tập trung, gửi cảnh báo ứng dụng ra Telegram/Discord và kiểm chứng trên EC2 là các bước vận hành riêng.
