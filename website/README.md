# Website KEVILO (PBL4-517)

Website thương mại điện tử phụ kiện bàn làm việc và không gian công nghệ **KEVILO** thuộc đồ án PBL4-517: trang chủ thương hiệu, danh mục sản phẩm, chi tiết sản phẩm, đánh giá, giỏ hàng (hỗ trợ cả khách vãng lai và thành viên), quản lý đơn hàng, đăng ký/đăng nhập, hồ sơ cá nhân và bảng điều khiển quản trị, kết nối Express và PostgreSQL thật qua Prisma.

## Requirements

- Git.
- **Node.js 24 LTS** và npm đi kèm. Kiểm tra bằng `node --version` và `npm --version`.
- **PostgreSQL 16** đang chạy, kèm công cụ `psql`; hoặc Docker để chạy PostgreSQL 16 theo lựa chọn bên dưới.
- Hai terminal để chạy backend và frontend.

Frontend dùng React, TypeScript, Vite và CSS thuần (tuân thủ design system KEVILO, font tự host Be Vietnam Pro, hỗ trợ WCAG 2.2 AA và Playwright/axe e2e tests). Backend dùng Express 5, TypeScript và Prisma ORM 7. Hai project có `package-lock.json` riêng; dùng `npm ci` để cài đúng phiên bản đã khóa.

Trên Windows PowerShell, nếu `npm` bị chặn bởi execution policy, dùng **`npm.cmd`** thay cho `npm` trong mọi lệnh bên dưới. Không cần đổi execution policy của máy.

<a id="local-nhanh-tren-windows"></a>

## Local nhanh trên Windows

Luồng này dùng launcher hiện có của Issue #68, với **một database dữ liệu giả
`kevilo_local_lab`** cho web và demo. Cần Git, Node.js 24/npm, Python 3 và Docker
Desktop đang chạy Linux containers. Từ gốc repository, khi backend/frontend đã
dừng, chuẩn bị một lần:

```powershell
.\dev setup
```

Lệnh cài dependency/build hai project, provision PostgreSQL 16 qua Compose,
migrate, seed khi User/Product đều trống, tạo/kiểm tra fixture local và cài
Chromium cho XSS. Secret database nằm trong `.local/private/database.env`;
backend dùng `website/backend/.env`. Không copy đè file env đang có. Nếu setup
từ chối database không thuộc launcher quản lý, giữ cấu hình/dữ liệu cũ và đọc
[quy tắc bảo toàn dữ liệu](../scripts/dev/README.md#database-và-bảo-toàn-dữ-liệu).
Tài khoản dễ nhớ chỉ dành cho database development loopback này.

Các lần thực hành sau, terminal A tại gốc repo tự khởi động database:

```powershell
docker compose --env-file .local/private/database.env up -d --wait db
```

Terminal B chạy API; sửa `website/backend/.env` theo
[Environment](#environment) và [hướng dẫn demo tay](../scripts/demo/MANUAL.md):

```powershell
cd website/backend
npm.cmd run dev
```

Terminal C mở từ gốc repo:

```powershell
cd website/frontend
npm.cmd run dev
```

Web: <http://127.0.0.1:5173>; health: <http://127.0.0.1:3000/api/health>.
Sau mỗi lần đổi `.env`, tự Ctrl+C ở B rồi chạy lại `npm.cmd run dev`.
Ở A, `.\demo idor` hỏi URL/order, hiện trace API và kết quả thực tế; launcher
demo không đổi cờ hay restart server. Hướng dẫn đủ từng bài, tài khoản, browser,
request và code phòng vệ ở [MANUAL.md](../scripts/demo/MANUAL.md).

Khi xong, Ctrl+C ở B/C và dừng DB từ A:

```powershell
docker compose --env-file .local/private/database.env stop db
```

Nếu muốn launcher quản lý web thay vì chạy từng terminal, dùng `.\dev up` và
`.\dev down` trong một lượt riêng. `up` ép secure bằng biến môi trường của
process con; không dùng luồng đó khi đang học chuyển cờ `.env` bằng tay.
Setup PostgreSQL thủ công vẫn được mô tả bên dưới cho luồng không dùng launcher;
các tài khoản/fixture `@local.test` của demo ngắn cần setup #68 ở trên.

## Project structure

```text
website/
├── README.md
├── frontend/
│   ├── src/
│   │   ├── components/   # Layout, Header, ProductCard, AuthProvider, Icon
│   │   ├── pages/        # Home, Products, ProductDetail, Cart, Orders, Login, Register, Profile, Admin, NotFound
│   │   ├── services/     # Gọi /api tương đối, session/CSRF, CartContext
│   │   └── types/        # Kiểu dữ liệu API
│   ├── vite.config.ts   # Proxy /api tới backend local
│   └── package-lock.json
└── backend/
    ├── .env.example
    ├── prisma.config.ts # URL database và seed cho Prisma 7
    ├── prisma/
    │   ├── schema.prisma
    │   ├── migrations/  # SQL migration được commit
    │   └── seed.ts
    ├── tests/           # Integration test API (node --test)
    ├── src/
    │   ├── routes/       # api-routes, auth-routes (prefix /api/)
    │   ├── controllers/  # auth, product, order
    │   ├── middleware/   # session, csrf, auth-guard, error-handler
    │   ├── services/     # auth, product, order
    │   ├── lib/          # config (env), database, errors
    │   ├── types/
    │   ├── app.ts
    │   └── server.ts     # Chỉ khởi động/dừng server, bind 127.0.0.1
    └── package-lock.json
```

## Clone repository

```sh
git clone https://github.com/LVTIT/PBL4-517.git
cd PBL4-517
```

Các lệnh dưới đây bắt đầu từ thư mục repository, trừ khi đã ghi thư mục khác.

## Setup database

Chọn **một** trong hai cách. Database ví dụ là `pbl517`, user là `pbl517_app`. Chuỗi `local_dev_password` chỉ là mật khẩu minh họa cho database local; thay bằng mật khẩu của bạn và dùng cùng giá trị trong `.env`.

### Cách A: PostgreSQL 16 đã cài trên máy

Khởi động dịch vụ PostgreSQL 16. Mở `psql` bằng tài khoản quản trị PostgreSQL:

Windows, với `psql` trong `PATH`:

```powershell
psql -h 127.0.0.1 -p 5432 -U postgres -d postgres
```

Nếu `psql` chưa ở `PATH`, có thể dùng đường dẫn mặc định:

```powershell
& "C:\Program Files\PostgreSQL\16\bin\psql.exe" -h 127.0.0.1 -p 5432 -U postgres -d postgres
```

Linux có cài PostgreSQL dưới dạng service:

```sh
sudo -u postgres psql
```

Chạy SQL sau trong `psql`, chỉ cần một lần:

```sql
CREATE USER pbl517_app WITH PASSWORD 'local_dev_password';
CREATE DATABASE pbl517 OWNER pbl517_app;
\q
```

User sở hữu database nên có quyền tạo các bảng migration; không cần cấp `SUPERUSER`. Các bước setup dùng `migrate deploy`, vì vậy không yêu cầu quyền tạo shadow database.

Kiểm tra kết nối từ TCP bằng lệnh sau và nhập mật khẩu vừa đặt:

```sh
psql -h 127.0.0.1 -p 5432 -U pbl517_app -d pbl517 -c "SELECT version();"
```

### Cách B: PostgreSQL 16 trong Docker

Khi Docker đang chạy, thực hiện một lệnh sau trên Windows PowerShell hoặc Linux:

```sh
docker run --name pbl517-postgres -e POSTGRES_USER=pbl517_app -e POSTGRES_PASSWORD=local_dev_password -e POSTGRES_DB=pbl517 -p 127.0.0.1:5432:5432 -v pbl517-postgres-data:/var/lib/postgresql/data -d postgres:16
```

Đợi database sẵn sàng:

```sh
docker exec pbl517-postgres pg_isready -U pbl517_app -d pbl517
```

Kết quả phải có `accepting connections`. Dữ liệu được giữ trong Docker volume. Lần sau dùng `docker start pbl517-postgres`; dừng bằng `docker stop pbl517-postgres`. Biến `POSTGRES_*` chỉ khởi tạo user/password/database khi volume còn trống. Đây là cấu hình development local, không phải mẫu phân quyền production.

Nếu máy đã có PostgreSQL chiếm port 5432, dùng cách A hoặc đổi phần publish thành `127.0.0.1:5433:5432` và đổi port trong `DATABASE_URL` thành `5433`.

## Environment

Đi vào backend:

```sh
cd website/backend
```

Tạo file `.env` từ file mẫu, **không commit `.env`**.

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Linux/macOS:

```sh
cp .env.example .env
```

Tạo session secret ngẫu nhiên bằng Node, rồi chép kết quả vào `SESSION_SECRET` trong `.env`:

```sh
node -e "console.log(require('node:crypto').randomBytes(48).toString('hex'))"
```

Ví dụ cấu hình (điền `SESSION_SECRET` bằng kết quả của lệnh trên; backend sẽ từ chối chạy nếu để trống):

```dotenv
DATABASE_URL=postgresql://pbl517_app:local_dev_password@127.0.0.1:5432/pbl517?schema=public
SESSION_SECRET=
PORT=3000
NODE_ENV=development
TRUST_PROXY=0
VULN_IDOR_ENABLED=false
VULN_SQLI_ENABLED=false
VULN_XSS_ENABLED=false
VULN_AUTH_ENABLED=false
```

| Biến | Ý nghĩa |
| --- | --- |
| `DATABASE_URL` | PostgreSQL connection URL của database vừa tạo. Nếu mật khẩu có ký tự đặc biệt như `@`, `:`, `/`, `%`, phải percent-encode phần mật khẩu trong URL. |
| `SESSION_SECRET` | Secret riêng cho mỗi môi trường, tối thiểu 32 ký tự ngẫu nhiên; giữ ổn định giữa các lần restart nếu muốn giữ session. |
| `PORT` | Backend local mặc định `3000`. Nếu đổi, cập nhật target trong `frontend/vite.config.ts` tương ứng. |
| `APP_PROFILE` | `production` mặc định; `lab` cần `LAB_DATA_ACK=synthetic-only`. |
| `NODE_ENV` | Dùng `development` để test HTTP local. `production` bật cookie Secure, cần HTTPS. |
| `TRUST_PROXY` | `0` khi không có reverse proxy; khi chạy sau Nginx cùng máy có thể cấu hình `loopback`. Chỉ tin proxy thật sự kiểm soát. |
| `VULN_IDOR_ENABLED` | Cờ lab OWASP A01, mặc định `false`. Chỉ bật ở lab được kiểm soát; xem [`evidence/OWASP-01/`](../evidence/OWASP-01/README.md). |
| `VULN_SQLI_ENABLED` | Cờ lab OWASP A03, mặc định `false`. Chỉ bật ở lab được kiểm soát; xem [`evidence/OWASP-02/`](../evidence/OWASP-02/README.md). |
| `VULN_XSS_ENABLED` | Cờ lab Stored XSS, mặc định `false`; chỉ dùng review giả trong lab được kiểm soát. Xem [`evidence/OWASP-03/`](../evidence/OWASP-03/README.md). |
| `VULN_AUTH_ENABLED` | Cờ lab bỏ login rate limiter, mặc định `false`; bcrypt, session và CSRF vẫn hoạt động. Xem [`evidence/OWASP-04/`](../evidence/OWASP-04/README.md). |

Backend **từ chối khởi động** nếu `APP_PROFILE=production` (mặc định) mà bất kỳ cờ `VULN_*_ENABLED` nào bằng `true`. Lab cần `APP_PROFILE=lab` và `LAB_DATA_ACK=synthetic-only`; EC2 vẫn giữ `NODE_ENV=production` cho Secure cookies. Xem runbook lab bên dưới.

Không đặt database URL, session secret hay mật khẩu vào biến `VITE_*`; các biến frontend có thể nằm trong bundle gửi đến trình duyệt.

## Backend setup

Trong `website/backend`, sau khi tạo `.env` và database:

```sh
npm ci
npm run prisma:generate
npm run prisma:migrate
npm run prisma:seed
npm run build
npm run dev
```

Giữ terminal này mở. Backend bind loopback `127.0.0.1`, chạy tại **http://127.0.0.1:3000**. `npm run dev` theo dõi TypeScript; thay đổi source sẽ restart server.

### Prisma

| Lệnh (trong `website/backend`) | Mục đích |
| --- | --- |
| `npm run prisma:generate` | Tạo Prisma Client từ schema. Chạy lại khi sửa schema hoặc sau khi cài dependency. |
| `npm run prisma:migrate` | Chạy `prisma migrate deploy`, áp dụng các migration đã commit; dùng khi clone mới và khi triển khai. |
| `npm run prisma:seed` | Chạy seed rõ ràng sau migration, tạo tài khoản và sáu sản phẩm demo. |
| `npm run catalog:import` | Nhập 10 sản phẩm catalog KEVILO demo (mặc định dry-run). Dùng `npm run catalog:import -- --apply` để ghi vào database mà không tạo trùng tài khoản hay đặt lại tồn kho. |
| `npm run prisma:migrate:dev -- --name describe_change` | Tạo migration mới khi phát triển schema. Cần quyền tạo shadow database hoặc cấu hình shadow database riêng. Commit SQL migration sinh ra. |

Prisma 7 lấy URL từ `prisma.config.ts`, dùng PostgreSQL driver adapter và client được generate; không dùng cấu hình URL theo tutorial Prisma 5/6. CLI và Client được khóa cùng phiên bản 7.x. Không cần `prisma db push` để chạy project. Đối chiếu [hướng dẫn chính thức Prisma ORM 7](https://www.prisma.io/docs/guides/upgrade-prisma-orm/v7) khi sửa cấu hình hoặc nâng cấp dependency.

Schema có `User`, `Product` và bảng lưu session. Email unique; password lưu dưới dạng hash. Giá sản phẩm dùng PostgreSQL `DECIMAL`, API gửi giá dạng chuỗi để tránh mất độ chính xác; frontend định dạng thành VND khi hiển thị.

Seed chỉ dành cho development/testing và bị chặn khi `NODE_ENV=production`. Chạy seed lại không cần xóa database: script upsert theo email/ID cố định, khôi phục mật khẩu/role tài khoản demo và dữ liệu sáu sản phẩm demo.

## Frontend setup và Run local

Mở **terminal thứ hai** từ thư mục repository:

```sh
cd website/frontend
npm ci
npm run build
npm run dev
```

Mở **http://127.0.0.1:5173**:

- `/`: trang chủ và liên kết đến sản phẩm/đăng nhập.
- `/products`: sản phẩm lấy từ PostgreSQL qua `GET /api/products` (hỗ trợ tìm kiếm `search` và lọc `category`).
- `/products/:id`: xem chi tiết sản phẩm, tồn kho và danh sách đánh giá từ khách hàng.
- `/cart`: giỏ hàng mua sắm, chọn số lượng và đặt hàng (`CartContext`).
- `/orders`: xem lịch sử đơn hàng đã đặt của tài khoản hiện tại.
- `/login`: đăng nhập thật bằng session cookie.
- `/register`: đăng ký tài khoản thành viên mới.
- `/profile`: quản lý họ tên và đổi mật khẩu an toàn.
- `/admin`: bảng điều khiển quản trị (thêm/xóa sản phẩm, duyệt và đổi trạng thái đơn hàng; chỉ tài khoản `ADMIN` mới truy cập được).

Giữ cả hai terminal chạy. Dùng cùng `http://127.0.0.1:5173` trong quá trình test vì `localhost` và `127.0.0.1` là hai cookie host khác nhau.

```text
Browser → Vite :5173
            ├── React frontend (SPA)
            └── /api/ → Express 127.0.0.1:3000 → Prisma → PostgreSQL
```

Frontend gọi đường dẫn tương đối `/api/...`; Vite proxy giữ cùng origin trong trình duyệt, nên không cần CORS. Khi triển khai Nginx sau này, frontend giữ nguyên cách gọi API.

## Test accounts

Sau khi seed:

```text
1. Khách hàng Demo (CUSTOMER):
   Email:    demo@example.com
   Password: DemoOnly517!

2. Quản trị viên Demo (ADMIN):
   Email:    admin@example.com
   Password: AdminOnly517!
```

Các tài khoản này có mật khẩu công khai, chỉ dùng development/testing với dữ liệu giả. Đây không phải thông tin đăng nhập thật của thành viên. Không dùng tài khoản hoặc mật khẩu demo trên môi trường public.

## API endpoints

| Method | Đường dẫn | Quyền hạn | Kết quả |
| --- | --- | --- | --- |
| `GET` | `/api/health` | Public | Trạng thái backend/database. |
| `GET` | `/api/products` | Public | Danh sách sản phẩm từ PostgreSQL (`?search=...&category=...`). |
| `GET` | `/api/products/:id` | Public | Chi tiết sản phẩm, trung bình đánh giá và danh sách reviews. |
| `GET` | `/api/products/:id/reviews` | Public | Danh sách đánh giá của sản phẩm. |
| `POST` | `/api/products/:id/reviews` | Đăng nhập | Gửi đánh giá 1–5 sao kèm nhận xét. |
| `POST` | `/api/products` | Admin | Thêm sản phẩm mới vào kho hàng. |
| `PUT` | `/api/products/:id` | Admin | Cập nhật thông tin/giá/kho sản phẩm. |
| `DELETE` | `/api/products/:id` | Admin | Xóa sản phẩm khỏi kho hàng. |
| `GET` | `/api/auth/csrf` | Public | CSRF token gắn với session hiện tại; đặt cookie khi cần. |
| `POST` | `/api/auth/register` | Public | Đăng ký tài khoản: `{ "name", "email", "password" }`. |
| `POST` | `/api/auth/login` | Public | Đăng nhập: `{ "email", "password" }`. |
| `GET` | `/api/auth/me` | Public | Thông tin user hiện tại (`null` nếu chưa đăng nhập). |
| `POST` | `/api/auth/logout` | Đăng nhập | Hủy session server-side, xóa cookie. |
| `PUT` | `/api/auth/profile` | Đăng nhập | Cập nhật thông tin họ tên của tài khoản. |
| `PUT` | `/api/auth/password` | Đăng nhập | Đổi mật khẩu tài khoản (yêu cầu mật khẩu cũ). |
| `GET` | `/api/orders` | Đăng nhập | Lịch sử các đơn hàng của user hiện tại. |
| `POST` | `/api/orders` | Public (Khách / User) | Tạo đơn hàng (tính tiền & trừ kho phía server; chặn Admin). |
| `GET` | `/api/orders/:id` | Chủ đơn / Admin | Chi tiết đơn hàng (bảo vệ chống **IDOR**). |
| `GET` | `/api/admin/orders` | Admin | Toàn bộ đơn hàng trong hệ thống (bao gồm đơn khách vãng lai). |
| `PATCH` | `/api/admin/orders/:id/status` | Admin | Cập nhật trạng thái đơn theo bảng chuyển trạng thái hợp lệ (xem bên dưới). |

Response thành công dùng `{ "data": ... }`; lỗi dùng `{ "error": { "code": "...", "message": "..." } }`. API không bao giờ trả password hash.

Product/order route IDs được kiểm tra UUID trước khi truy vấn (`400 INVALID_ID`).
Product update/delete thiếu bản ghi trả `404 NOT_FOUND`; xóa Product đang được
OrderItem tham chiếu trả `409 CONFLICT`. Unique conflict trả `409 CONFLICT`;
registration giữ email pre-check và xác nhận email bằng lần đọc mới sau P2002
để trả `409 EMAIL_EXISTS` khi race. `AppError` nghiệp vụ được giữ nguyên.
Các lỗi Prisma chưa có ngữ cảnh đủ chắc chắn, lỗi lạ và mất kết nối vẫn trả
`503 DATABASE_UNAVAILABLE`; không dùng driver message làm client message.

Sau backend build, `npm run test:data-errors` chạy unit tests của mapper, không
cần DB. `npm run test:integration` chạy regression nhật ký đăng nhập A09, API hiện có và regression #63 trên
PostgreSQL thật. Regression #63 cần database loopback có `test`, `lab` hoặc
`security` trong tên và seed canonical; nó tự mở API tạm, dùng fixture riêng,
kiểm tra registration race bằng DB lock và dọn fixture/process. Fault injection
chỉ tồn tại trong child process của test. Required CI `backend-integration`
chạy cả hai scripts. [Audit và giới hạn](../evidence/BUG-63/audit-20261103/README.md).

Admin chỉ được chuyển đơn theo bảng dưới; `CANCELLED` và `DELIVERED` là trạng thái cuối.
Backend kiểm tra độc lập với giao diện; tự chuyển sang cùng trạng thái cũng bị từ chối:

| Từ | Được phép sang |
| --- | --- |
| `PENDING` | `CONFIRMED`, `CANCELLED` |
| `CONFIRMED` | `SHIPPED`, `CANCELLED` |
| `SHIPPED` | `DELIVERED` |
| `DELIVERED` | — |
| `CANCELLED` | — |

Chuyển sang `CANCELLED` sẽ hoàn kho đúng một lần trong cùng transaction, giống luồng
khách tự hủy đơn. Mọi chuyển trạng thái khác trả `409 INVALID_STATUS_TRANSITION` và
không thay đổi Order, OrderItems hoặc Product. Đơn không tồn tại trả `404 NOT_FOUND`.

Checkout hiển thị ô **Số điện thoại người nhận (tùy chọn)** riêng với địa chỉ cho cả
khách đã đăng nhập và khách vãng lai. Với khách đã đăng nhập, `POST /api/orders`
nhận thêm `customerPhone` (chuỗi đã trim, 8–20 ký tự nếu cung cấp); bỏ qua trường
này khi để trống. Luồng khách vãng lai tiếp tục gửi `guestInfo.phone` như trước.
Số điện thoại được lưu vào `Order.customerPhone` và hiển thị trong xác nhận/chi tiết
đơn hàng. Không cần migration database cho thay đổi này. Khi triển khai, cần cập
nhật/build cả backend và frontend rồi restart backend; chỉ cập nhật UI là chưa đủ.

Lockfile cập nhật ngày 2026-10-19 chỉ vá dependency bắc cầu: backend dùng
`proxy-addr` 2.0.8, `ip-address` 10.7.4, `fast-uri` 3.1.8; frontend dùng
`source-map-js` 1.2.2. Giữ nguyên phiên bản dependency chính. Sau `npm ci`, build và
kiểm thử lại, `npm audit --audit-level=high` báo 0 vulnerabilities ở cả hai project
trong lần kiểm tra này.

### Session, password và CSRF

- Session được lưu trong PostgreSQL, cookie chỉ giữ session ID đã ký; không dùng MemoryStore làm nơi lưu session.
- Cookie `pbl517.sid` có `HttpOnly`, `SameSite=Lax`, path `/api`, thời hạn tám giờ; `Secure` bật trong `NODE_ENV=production`. Frontend không lưu password hay session token trong `localStorage`.
- Đăng nhập thành công tạo lại session ID để tránh session fixation. Refresh frontend gọi `/api/auth/me` để khôi phục trạng thái; logout hủy session phía server.
- Password được hash bằng bcrypt (cost 12) trước khi ghi vào database. Lỗi đăng nhập dùng thông báo chung cho email không tồn tại và password không đúng.
- Backend kiểm tra body/email/password, giới hạn body, áp dụng HTTP security headers và rate limit login. Lỗi được xử lý tập trung, không gửi stack trace về client.
- CSRF dùng **synchronizer token** trong session, không chỉ dựa vào `SameSite`. Frontend gọi `GET /api/auth/csrf`, giữ token trong memory rồi gửi `X-CSRF-Token` cho login/logout. Sau khi session được tạo lại, lấy token mới trước request thay đổi trạng thái tiếp theo. Gọi API bằng script cần giữ cookie và gửi token cùng session đó. Request thiếu hoặc sai token nhận `403`.

Cách lưu session/cấu hình cookie theo [Express session middleware](https://expressjs.com/en/resources/middleware/session/); lựa chọn CSRF theo [OWASP CSRF Prevention — Synchronizer Token Pattern](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html#synchronizer-token-pattern).

### Nhật ký đăng nhập (A09:2021)

`POST /api/auth/login` trả header `X-Request-Id` do backend tạo để đối chiếu với
log. Phản hồi `401` ghi `auth.login_failed` ở mức `info` vào stdout. Khi một yêu
cầu vượt ngưỡng của bộ giới hạn đăng nhập hiện có và nhận `429`, backend ghi
`auth.login_rate_limited` ở mức `warn` vào stderr. Các yêu cầu tiếp tục bị chặn
trong cùng đợt vượt ngưỡng không tạo cảnh báo lặp.

Mỗi dòng JSON gồm thời điểm, mức log, sự kiện, mã yêu cầu, HTTP status và IP nguồn
theo cấu hình `trust proxy` hiện có. Log giữ ở phía vận hành và không chứa email,
mật khẩu, cookie hay token. Khi chạy local, xem terminal backend. Trên hệ thống
dùng systemd, nhật ký tiến trình có thể đọc qua journal của backend. Tích hợp tiếp
nhận và cảnh báo tập trung là một bước vận hành riêng.
[Demo local và bằng chứng](../evidence/OWASP-05/README.md).

## Kiểm tra chức năng local

Sau khi chạy hai server, thực hiện:

1. Mở `/`, `/products`, `/login`; refresh trực tiếp `/products` và `/login` để kiểm tra SPA routing.
2. Trang sản phẩm phải hiển thị sáu sản phẩm seed, tên, mô tả, giá VND và tồn kho. Trong DevTools Network, kiểm tra request `/api/products` trả dữ liệu API.
3. Đăng nhập bằng tài khoản demo; header hiển thị user hiện tại. Refresh trang vẫn nhận diện user.
4. Đăng xuất; refresh vẫn ở trạng thái chưa đăng nhập. Nhập password sai phải thấy lỗi đăng nhập và không tạo phiên đăng nhập.
5. Kiểm tra DevTools Console không có lỗi nghiêm trọng. Khi tạm dừng backend rồi tải lại trang sản phẩm, phải hiển thị lỗi và cho thử lại; chạy backend lại để tiếp tục.
6. Để kiểm tra danh sách rỗng mà không xóa sản phẩm hiện có, tạo một database thử nghiệm riêng, đổi `DATABASE_URL` của backend sang database đó, chỉ migrate (chưa seed), rồi khởi động lại backend. `/products` phải hiển thị trạng thái rỗng. Sau khi test, khôi phục URL database ban đầu và restart backend. Dùng Network throttling trong DevTools để quan sát trạng thái loading.

Kiểm tra API read-only từ terminal thứ ba:

Windows PowerShell:

```powershell
Invoke-RestMethod http://127.0.0.1:3000/api/health
Invoke-RestMethod http://127.0.0.1:3000/api/products
```

Linux/macOS:

```sh
curl -i http://127.0.0.1:3000/api/health
curl -i http://127.0.0.1:3000/api/products
```

Để kiểm tra session bằng PowerShell, giữ cùng cookie jar trong `$webSession`:

```powershell
$csrf = Invoke-RestMethod http://127.0.0.1:3000/api/auth/csrf -SessionVariable webSession
$headers = @{ 'X-CSRF-Token' = $csrf.data.csrfToken }
$body = @{ email = 'demo@example.com'; password = 'DemoOnly517!' } | ConvertTo-Json
Invoke-RestMethod http://127.0.0.1:3000/api/auth/login -Method Post -WebSession $webSession -Headers $headers -ContentType 'application/json' -Body $body
Invoke-RestMethod http://127.0.0.1:3000/api/auth/me -WebSession $webSession
$csrf = Invoke-RestMethod http://127.0.0.1:3000/api/auth/csrf -WebSession $webSession
$headers = @{ 'X-CSRF-Token' = $csrf.data.csrfToken }
Invoke-RestMethod http://127.0.0.1:3000/api/auth/logout -Method Post -WebSession $webSession -Headers $headers
Invoke-RestMethod http://127.0.0.1:3000/api/auth/me -WebSession $webSession
```

Sau login, `/me` có user demo; sau logout, `/me` có `user: null`. Muốn thử password sai, lấy CSRF token lại cho cookie jar hiện tại rồi gửi login với password khác; server phải trả `401` và thông báo chung. Login thiếu token phải trả `403`. Sau quá nhiều lần thử, server có thể trả `429`; chờ hết cửa sổ rate limit trước khi thử tiếp.

### Integration test tự động

Giữ backend chạy, dùng database development đã migrate/seed. Mở terminal khác ở `website/backend`, với `.env` trỏ cùng database với backend đang chạy:

```sh
npm run test:integration
```

Trong ca quyền đơn hàng, bộ kiểm thử đọc lại đơn, dòng hàng và tồn kho trong cùng một truy vấn sau từng phản hồi. Hai thao tác bị từ chối phải giữ nguyên dữ liệu. Chủ đơn sửa thông tin giao hàng được, sau đó hủy đơn để hoàn đúng số lượng. Chỉ dùng cơ sở dữ liệu thử riêng.

Suite kiểm tra health, dữ liệu sản phẩm khớp SQL, validation/body limit, CSRF, đăng nhập đúng/sai, hash password, PostgreSQL session, cookie, session fixation và logout/replay. Test gọi backend ở `http://127.0.0.1:3000` mặc định; nếu server test dùng port khác, đặt `TEST_API_URL` theo URL đó (PowerShell: `$env:TEST_API_URL='http://127.0.0.1:3002'`; Linux: `TEST_API_URL=http://127.0.0.1:3002 npm run test:integration`). Không chạy suite trên production. Chạy lặp quá nhanh có thể chạm rate limit từ các login lỗi; chờ 15 phút hoặc restart backend local trước một lượt kiểm thử mới.

### E2E & Accessibility test tự động (Playwright + Axe)

Trong thư mục `website/frontend`:

```sh
npm run test:e2e
```

Suite kiểm thử Playwright và `@axe-core/playwright` chạy ở chế độ headless: 20 test ở hai cấu hình desktop 1440px và mobile 390px, tổng cộng 40 lượt chạy. Build frontend trước khi chạy vì suite dùng Vite preview. Phạm vi assertion hiện tại:
- Nhận diện thương hiệu KEVILO: title, meta description, wordmark & biểu tượng SVG, footer disclaimer, kiểm tra không xuất hiện chuỗi thương hiệu cũ.
- Responsive breakpoints: 320px, 390px, 768px, 1024px, 1440px không tràn ngang (`scrollWidth <= innerWidth`).
- Menu điều hướng mobile drawer: mở bằng nút, giữ focus khi Tab/Shift+Tab, đóng bằng Escape và trả focus về nút mở.
- Axe trên Home, Catalog, Cart trống, Login và Register: tag WCAG 2.0/2.1/2.2 A/AA, bật kiểm tra tương phản màu, yêu cầu không có violation. Đây không phải chứng nhận toàn bộ website đạt WCAG; các luồng còn lại và kiểm tra thủ công vẫn cần review.
- Lọc danh mục đồng bộ URL; hiển thị nhãn hết hàng.
- Thêm sản phẩm vào giỏ, giới hạn tồn kho, địa chỉ ban đầu để trống và thông báo cho khách vãng lai; reset hủy tìm kiếm đang debounce; catalog 2 cột và giỏ không tràn ngang ở 320/390px. Chưa bao phủ toàn bộ checkout thật, sort hay cô lập phiên qua login/logout.
- Khả năng phục hồi khi lỗi mạng/API 500 với panel lỗi và nút "Thử lại"; trang 404 chuẩn nhận diện KEVILO.

Các test catalog/cart dùng API mock. Kết quả API với PostgreSQL thật được kiểm tra riêng bằng backend integration suite; không chạy suite này trên production.

Catalog và chi tiết sản phẩm mặc định loại bỏ item có nhãn kiểm chứng triển khai. Query `includeVerification=true` trên hai API vẫn cho phép đọc item đó và chưa yêu cầu quyền admin; đây là bộ lọc hiển thị, không phải ranh giới phân quyền. Xác nhận đặt hàng lưu trong `sessionStorage` (`pbl517_last_order`) kèm chủ sở hữu và phiên bản định dạng. Chờ auth xác định xong trước khi đọc; bản cũ/khác chủ bị loại bỏ và login/register/logout xóa xác nhận cũ. Lỗi storage không làm đơn đã tạo bị báo thất bại. Có sao chép mã/in; chưa có gửi email. Các route quản trị, đơn hàng, hồ sơ và đăng ký được tải bằng `React.lazy`.

[Kết quả kiểm chứng 2026-10-03 và giới hạn](../evidence/UI-01/public-audit-20261003/commit-verification.md). Kiểm duyệt toàn bộ catalog và nghiệm thu bản EC2 vẫn **Planned** theo F14 trong [audit plan](../docs/ui/kevilo-public-audit-20261003.md). Vite dev/preview không tạo dữ liệu giả khi backend lỗi; fixtures chỉ nằm trong Playwright tests. Kiểm chứng API/PostgreSQL và checkout local thật xem [ma trận mới](../evidence/TEST-02/local-20261025/README.md).

## Build

Backend, trong `website/backend`:

```sh
npm ci
npm run build
npm start
```

Build generate Prisma Client rồi biên dịch TypeScript. `npm start` chạy **`node dist/server.js`**; production không dùng `tsx`, `ts-node` hay Vite. Dừng `npm run dev` trước khi chạy `npm start` nếu cùng port. Để kiểm tra bản build bằng HTTP local, giữ `NODE_ENV=development`.

Frontend, trong `website/frontend`:

```sh
npm ci
npm run build
```

Output là `frontend/dist/`, backend là `backend/dist/`. Không commit `dist/`, `node_modules/`, log hoặc `.env`.

Khi triển khai production ở issue sau: cài dependency/build trên môi trường Linux đích, chạy `npm run prisma:migrate` để áp dụng migration đã commit, phục vụ `frontend/dist/` bằng Nginx và chạy backend JavaScript bằng systemd. Nginx giữ nguyên `/api/` khi proxy, chỉ dùng SPA fallback cho frontend. Cần HTTPS cho cookie Secure và cấu hình `TRUST_PROXY` theo proxy thực tế; không dùng Vite dev server/preview để phục vụ production.

### Production start (EC2 Linux)

Origin hiện tại: **https://52.221.157.206/** trên EIP hiện có. Cấu hình TLS,
renewal và rollback canonical ở [EIP HTTPS runbook](../docs/aws/ec2-eip-https.md).
Lần sửa HTTPS 2026-11-03 không redeploy ứng dụng hoặc đổi database; các đoạn
triển khai có ngày bên dưới được giữ làm lịch sử.

Issue #14 deployment/configuration and temporary-process handoff are recorded in
[EC2 deployment](../docs/aws/ec2-deployment-review.md), with [verified evidence](../evidence/WEB-04/README.md).
Issue #15 now has an active/enabled systemd backend with verified stop/start/restart
and journal checks (2026-10-02). [Service operations and approved reboot verification](../docs/aws/linux-service-review.md),
[evidence](../evidence/LINUX-02/README.md). Automatic startup after one reboot and external HTTPS were verified.

EC2 hiện dùng service `pbl4-backend`. Backend bind `127.0.0.1`, Nginx reverse
proxy `/api/` và phục vụ `frontend/dist/`. Không chạy thêm `npm start` cạnh
service đang chiếm port 3000.

Khi cập nhật bản đã được duyệt: chốt exact tested SHA, build theo mục Build
ở worktree riêng trên Linux (cài cả devDependencies để compile), giữ `.env`
production riêng tư và secure baseline. Sao lưu app/database trước khi chạy
`npm run prisma:migrate`. Với catalog KEVILO, xem trước bằng
`npm run catalog:import`; chỉ dùng `npm run catalog:import -- --apply` khi
catalog của bản phát hành đã được duyệt. Không chạy development seed trên EC2.

Sau khi kiểm tra build và chuyển output/dependency tương ứng vào đường dẫn
service/Nginx đang dùng:

```sh
sudo systemctl restart pbl4-backend
systemctl is-active pbl4-backend
systemctl is-enabled pbl4-backend
curl --fail --silent --show-error https://52.221.157.206/api/health
```

Kiểm tra frontend/assets/API qua HTTPS, quyền đọc static files của Nginx,
loopback listeners và hash bản build. Giữ backup cho rollback, không reset
database. [Evidence lần triển khai KEVILO đầu tiên](../evidence/UI-01/ec2-20261003/README.md),
[cập nhật UI mobile tại `524c878`, kiểm tra public và rollback](../evidence/UI-01/ec2-ui-update-20261003/README.md).
Ô SĐT checkout tại `601c237` đã deploy ngày 2026-10-19 lên IP mới
`13.251.128.130`; [bằng chứng, giới hạn kiểm tra và rollback](../evidence/UI-01/ec2-checkout-phone-20261019/README.md).
Theo yêu cầu demo, lần triển khai này giữ nguyên cờ IDOR hiện có là `true`;
không coi đây là kiểm chứng Secure Baseline trên EC2.

## Troubleshooting

| Hiện tượng | Cách kiểm tra |
| --- | --- |
| Không tìm thấy `node`, `npm`, `psql` | Cài đúng phần mềm, kiểm tra `PATH`, mở lại terminal sau cài đặt. Windows có thể gọi trực tiếp `psql.exe` theo đường dẫn bên trên. |
| Database connection refused | Dịch vụ/container PostgreSQL phải chạy; đối chiếu host/port trong `DATABASE_URL`. |
| Password authentication failed | Đối chiếu user/password đã tạo; percent-encode ký tự đặc biệt trong password của URL. |
| Bảng chưa tồn tại | Tại backend chạy `npm run prisma:migrate`, rồi `npm run prisma:seed`. Kiểm tra đúng database trong `.env`. |
| Prisma Client chưa generate | Chạy `npm run prisma:generate` sau `npm ci` hoặc dùng `npm run build`. |
| `migrate dev` không tạo được shadow database | Clone mới dùng `npm run prisma:migrate`. Chỉ lúc phát triển migration mới mới cần quyền `CREATEDB` cho user dev hoặc shadow database riêng. |
| Port backend/Vite bị chiếm | Dừng process cũ hoặc đổi port và target proxy cho thống nhất. Mở đúng URL được Vite thông báo. |
| Products báo lỗi / proxy ECONNREFUSED | Giữ backend chạy ở terminal thứ nhất; kiểm tra `/api/health` và cấu hình Vite proxy. |
| Login thành công nhưng refresh mất user | Dùng cùng hostname; local HTTP phải để `NODE_ENV=development`. Kiểm tra cookie trong DevTools và session secret không đổi. |
| API trả `403` khi login/logout | Lấy token mới từ `/api/auth/csrf`, giữ cookie cùng session, gửi `X-CSRF-Token`. Refresh frontend để khởi tạo lại luồng này. |

## Notes

Kiểm chứng local ngày **2026-09-15** trên Windows, Node.js **24.21.0**, npm **11.6.1**, PostgreSQL **16.15** native và Chrome: `npm ci`/build cả hai project, Prisma generate/migrate/seed và API integration **10/10 PASS**. Một bản source sạch không mang theo dependency/client generate/build output cũng được chạy với database mới: empty state trước seed, sáu sản phẩm sau seed, Home/Login/Products và session/logout đều PASS. Chrome kiểm tra responsive 390px, SPA refresh, loading/error/retry và không ghi nhận lỗi console ngoài lỗi HTTP cố ý tạo để kiểm thử.

Đã kiểm thử session qua restart backend, cookie cũ sau logout, PostgreSQL outage trả `503` rồi phục hồi, rate limit `429`, CSRF thiếu/token cũ và cookie Secure sau proxy HTTPS. `npm audit` tại thời điểm kiểm tra: 0 vulnerabilities ở cả hai project. Đây là kết quả local; Docker/Linux/EC2/Nginx/systemd chưa được chạy kiểm thử trong Issue #8. Tiến độ publish/review được duy trì tại [wiki/CURRENT_STATUS.md](../wiki/CURRENT_STATUS.md).

Phạm vi website hiện tại: Home, Products, ProductDetail, Reviews, Cart, Orders (khách vãng lai + thành viên), Register/Login/Profile, Admin Panel, REST API, migration và seed local. Khởi đầu từ skeleton [Issue #8](https://github.com/LVTIT/PBL4-517/issues/8), mở rộng ở các commit sau để tạo bề mặt kiểm thử OWASP. EC2, Nginx/systemd, scanner/alerts và OWASP lab nằm ở các issue khác. Source giữ security baseline với bốn cờ lab `VULN_IDOR_ENABLED`, `VULN_SQLI_ENABLED`, `VULN_XSS_ENABLED` và `VULN_AUTH_ENABLED` mặc định `false`. `src/lib/config.ts` từ chối cờ lab trong `APP_PROFILE=production` mặc định, độc lập với NODE_ENV.

Backend pin các dependency bắc cầu trong `overrides`. `@prisma/config@7.10.0`
dùng `deepmerge-ts@8.0.2` và `effect@3.22.1`. `prisma@7.10.0` dùng
`mysql2@3.25.0`. Các bản pin xử lý advisory
[deepmerge-ts recursion](https://github.com/advisories/GHSA-ggr8-5vv4-36mx),
[Effect ReDoS](https://github.com/advisories/GHSA-7589-6fvf-x4pw),
[mysql2 auth downgrade](https://github.com/advisories/GHSA-3f6p-5ww8-9rcr),
[mysql2 decompression DoS](https://github.com/advisories/GHSA-rgwj-5xj2-c3m3)
và [mysql2 với chế độ NO_BACKSLASH_ESCAPES](https://github.com/advisories/GHSA-f763-mv98-7rv9).
Khi nâng Prisma, đối chiếu các phiên bản upstream rồi chạy lại `npm ci`, audit,
generate/build, migrate/seed và integration test.


## Local security lifecycle regression ? Refs #37, #38, #40, #44

Build/install both projects using the canonical sections above; migrate a dedicated
loopback PostgreSQL database with `test`, `security` or `lab` in its name. Set
`DATABASE_URL`, `SESSION_SECRET` and `NODE_ENV=development` in the current shell.
Do not copy credentials into a shared script. Install the Playwright browser once
from frontend with `npx playwright install chromium`.

From backend on PowerShell:

```powershell
$env:LOCAL_SECURITY_LAB='1'
npm run test:security
```

The suite launches fresh compiled APIs on temporary loopback ports, creates its own
synthetic users/product/orders, checks vulnerable and secure behavior, then cleans
up those fixtures and processes. It covers IDOR read/update/cancel and DB effects,
SQLi tautology/UNION with the existing #37 implementation, persisted review XSS in
Chromium, real browser checkout/phone persistence, proxy outage and bounded login
guessing. Vite supports `API_PROXY_TARGET` for a different loopback HTTP API port;
it never creates mock orders/catalog when that API is down.

`VULN_IDOR_ENABLED`, `VULN_SQLI_ENABLED`, `VULN_XSS_ENABLED` and
`VULN_AUTH_ENABLED` default false. Local lifecycle child processes explicitly use
`APP_PROFILE=lab`, `LAB_DATA_ACK=synthetic-only`; the suite also tests the default
production profile's rejection and lab Secure cookies behind a trusted HTTPS proxy.
The dedicated database name must contain a `lab` segment (e.g. `kevilo_lab_test`)
for the deployed-demo fixture lifecycle. The suite invokes the same portable HTTP
and Playwright probes used for remote demos, including reset of its own synthetic
order. It never targets AWS or sends chat messages.

[Local matrix and limits](../evidence/TEST-02/local-20261025/README.md).


## Controlled EC2 lab and release verification (Refs #44)

- `APP_PROFILE=production` is the default and refuses every enabled lab flag.
- `APP_PROFILE=lab` requires `LAB_DATA_ACK=synthetic-only`. On EC2 keep
  `NODE_ENV=production`, `TRUST_PROXY=loopback` and HTTPS; Secure cookies remain.
- Flags are read at process startup. Editing `.env` requires backend restart;
  systemd `Environment`/`EnvironmentFile` values override dotenv values. Check the
  actual service configuration privately; do not paste secret values into reports.
- `npm run build` stamps `dist/release.json` for each component with Git SHA,
  dirty state and file SHA-256 hashes. `/api/version` reads backend metadata once
  at process start. Frontend `/release.json` is a static build artifact. Dirty or
  missing metadata cannot pass the release verifier; build an exact clean reviewed
  commit before deploying. Build metadata does not attest an adversarial server.
- `npm run test:config` validates the profile matrix after building backend.
- Compiled `npm run lab:fixtures -- --output PRIVATE_PATH` creates two random-password
  customers, an admin, one product, a pending order and persisted harmless XSS review. It
  requires a separate database with a `lab` name segment, refuses an existing
  output file and never runs the development seed. `--reset-order PRIVATE_PATH`
  restores only its verified order/stock; the XSS review remains for retest.

The canonical deployed demo, Windows commands, private manifest handling,
mode switching, reset and final checks are in [scripts/attacker/README.md](../scripts/attacker/README.md).
Historical deployment paragraphs above do not identify the currently served build.
