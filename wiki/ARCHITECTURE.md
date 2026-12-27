# Architecture

## Website local — Issue #8

**Status: Implemented trong source; trạng thái kiểm thử/DoD xem [CURRENT_STATUS.md](CURRENT_STATUS.md).**

```mermaid
flowchart LR
    Browser[Browser] --> Vite[Vite dev server :5173]
    Vite --> React[React SPA]
    Vite -->|"/api/ proxy"| Express[Express 127.0.0.1:3000]
    Express --> Prisma[Prisma 7 + pg adapter]
    Prisma --> DB[PostgreSQL 16]
    Express --> Session[connect-pg-simple]
    Session --> DB
```

Frontend gọi `/api/...` bằng relative URL. Express tách routes, controllers, services, middleware và database client; `server.ts` chỉ khởi động/dừng server. PostgreSQL chứa user, product và session. Danh sách sản phẩm đi qua Prisma; giá dùng Decimal. Session cookie HttpOnly trỏ tới session phía server; login/logout kiểm tra CSRF token. Hợp đồng API và cách chạy ở [website/README.md](../website/README.md).

## Website production trên EC2

**Status: Implemented; service lifecycle and reboot/autostart verified in Issue #15 (2026-10-02).** Nginx phục vụ frontend và HTTPS/API với chứng chỉ IP, PostgreSQL và Express chỉ loopback. Backend chạy bằng systemd, active/enabled; stop/start/restart, journal và tự khởi động sau một lần reboot đã kiểm chứng. [Service evidence và giới hạn](../evidence/LINUX-02/README.md), [cấu hình/bàn giao](../docs/aws/linux-service-review.md). CI/review của PR được theo dõi riêng với kết quả vận hành.

```mermaid
flowchart LR
    Browser[Browser HTTPS] --> Nginx[Nginx]
    subgraph EC2[EC2 - Ubuntu Server 24.04 LTS]
        Nginx -->|"/ + static files"| React[React frontend/dist]
        Nginx -->|"/api/ giữ nguyên prefix"| Express[Express 127.0.0.1:3000]
        Systemd[systemd] -. quản lý process Node .-> Express
        Express --> Prisma[Prisma 7]
        Prisma --> DB[PostgreSQL 16 loopback]
        Express -->|session store| DB
    end
```

Nginx phục vụ static frontend và reverse proxy API; SPA fallback chỉ áp dụng cho frontend. Backend chạy JavaScript đã compile bằng Node, không dùng `tsx` trong production. Database và backend bind loopback; frontend không cần thay URL API. Cookie Secure yêu cầu HTTPS; `trust proxy` phải khớp proxy thật sự kiểm soát. Chi tiết cấu hình triển khai thuộc các issue EC2/Linux tiếp theo.

## KEVILO trên AWS ngày 23/12/2026 (Refs #33, #34, #86)

EC2 web chạy Nginx → Express trên loopback → PostgreSQL trên loopback.
EC2 giám sát riêng lấy mẫu HTTPS từ bên ngoài máy web nhưng vẫn trong AWS.
Một timer độc lập đọc kết quả Web24 và ghi tiến độ Telegram vào thư mục riêng.
[Cấu hình và phiên bản đã kiểm tra](../evidence/TEST-02/issue-86/README.md).
[Phương án ALB công khai](../docs/aws/alb-design.md) vẫn ở mức đề xuất.

## Kiểm chứng ngày 27/12/2026 · Refs #83, #34

EC2 web đã chuyển từ `601c237` sang `bf99eeb`. Laptop ngoài AWS nhận đúng
bản qua HTTPS và đối chiếu mã yêu cầu 401 với sự kiện A09 trên máy chủ.
Phép đo 24 giờ trước đây dùng Web24 `a9d7e71` trên EC2 đo riêng.

Trong [bài thử nội bộ đã kết thúc](../evidence/TEST-02/issue-83-final/README.md),
EC2 web gửi yêu cầu ẩn danh tới ALB qua HTTP 80 trong VPC. ALB phủ hai AZ
1a và 1c, chuyển tiếp HTTPS 443 tới một Nginx ở 1c. Đã kiểm tra sức khỏe đích,
mã bản chạy và dữ liệu tĩnh. ALB, listener, nhóm đích và nhóm bảo mật thử
đã được xóa. Luồng công khai vẫn đi trực tiếp tới Nginx.

## AWS network — control plane verified 2026-11-03 (Refs #33)

EC2 `i-0ccfb2772f854e78b` was Stopped in the initial snapshot; the user later
started it and AWS Console confirmed **Running** for the 16:56 UTC live window.
EIP `52.221.157.206` maps to primary ENI/private IPv4 `172.31.11.224` in the
default VPC `172.31.0.0/16`, subnet `172.31.0.0/20` (`ap-southeast-1c`). The
subnet implicitly uses the main route table with an active IGW default route;
the IGW is attached to the same VPC, proving public IPv4 routing. The attached
SG allows SSH from `171.225.185.44/32`, web 80/443 public and no public
3000/5432/8080. The default NACL allows all IPv4 in both directions; SG supplies
the service restriction. No IPv6 configuration/rules were observed. After the
user's manual SSH-source edit, the reloaded SG and workstation public IP match
at the follow-up observation; the original source warning is resolved. Later
external probes establish admin-source 22/80/443 connectivity, HTTP 308 and
verified HTTPS/health 200; 3000/5432/8080 time out 2/2 (not proven CLOSED).
Non-admin SSH negative control and host bindings remain unverified. Public
release metadata is unavailable, so deployed SHA/profile are not established.
[Live evidence and limits](../evidence/AWS-04/live-20261103/README.md).

[Actual resource diagram, SG/NACL comparison and boundaries](../docs/aws/network-control-plane.md),
[current evidence and future live test plan](../evidence/AWS-04/README.md).
Agent made no AWS changes; the user's SSH-source edit and EC2 start are separately recorded.
ALB remains outside this implemented path and belongs to the planned expansion below.

## PBL4 tổng thể

**Status: Planned.** Sơ đồ dưới đây biểu diễn phạm vi mạng và trách nhiệm, không coi VPC/Security Group/NACL là các server nối tiếp.

```mermaid
flowchart TB
    Internet[Internet / Browser] --> AWS[AWS]
    AWS --> Network[VPC / subnet / Security Group / Network ACL]
    Network --> ALB[Application Load Balancer - giai đoạn mở rộng]
    ALB --> EC2[EC2 Ubuntu]
    EC2 --> Nginx[Nginx]
    Nginx --> Website[React / Express / Prisma / PostgreSQL]
    Scanner[External Scanner] -->|scan host / ports được phép| Network
    Scanner --> Alerts[Telegram / Discord alert]
```

Đường công khai hiện vào Nginx trực tiếp trên EC2. Sơ đồ trên mô tả phương án bổ sung ALB vào đường này. Cấu hình SG/NACL, subnet, TLS và chuỗi trust proxy phải được xác minh khi triển khai. Scanner chạy từ bên ngoài và không cần truy cập database website.

Scanner sử dụng Nmap TCP Connect cho phép đo và lưu baseline JSON tại máy quét.
CLI, Telegram `/scan` và timer gọi cùng luồng đo, so sánh và gửi cảnh báo. Xem
[scanner README](../scanner/README.md) để cài đặt và kiểm tra kết quả local.

Thiết kế chi tiết cho ALB nằm ở [docs/aws/alb-design.md](../docs/aws/alb-design.md)
(Issue #34, **Proposed**): ALB cần tối thiểu hai subnet khác Availability Zone,
phương án công khai chọn Nginx cổng 80 làm đích thay vì backend loopback 3000, chứng chỉ ACM
cần tên miền nên không dùng lại được cert cấp cho IP, và `X-Forwarded-Proto`
phải được chuyển tiếp đúng nếu không cookie `Secure` sẽ làm hỏng đăng nhập.
Thử nghiệm nội bộ ngày 27/12 sử dụng Nginx cổng 443 làm đích và không thay đổi phương án công khai.

Tài liệu này lưu kiến trúc lâu dài; chưa thay thế checklist/evidence của [Issue #11 — Architecture v0.1](https://github.com/LVTIT/PBL4-517/issues/11). Các bước EC2, deploy, Linux service, kiểm thử và tài liệu triển khai nằm ở Issues [#12](https://github.com/LVTIT/PBL4-517/issues/12)–[#17](https://github.com/LVTIT/PBL4-517/issues/17); kiểm tra từng issue trước khi triển khai.

## One-EC2 demo profile — 2026-10-26

The user selected the existing EC2/Nginx HTTPS origin for both secure and
intentionally vulnerable synthetic-data phases. FE/BE artifacts stay identical
between phases; only acknowledged lab flags change and the backend restarts.
A separate synthetic `kevilo_lab` database on that EC2 avoids overwriting existing
data. Windows Python/browser runs outside AWS. No second EC2 or public backend/DB
port is required. [Decision](DECISIONS.md), [runbook](../scripts/attacker/README.md).
Implementation and actual AWS acceptance remain distinct in CURRENT_STATUS.
