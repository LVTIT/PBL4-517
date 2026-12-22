# Decision log

Chỉ ghi **Accepted** khi có yêu cầu/xác nhận hoặc quyết định đã được chấp nhận trong task; **Proposed** dành cho đề xuất chưa chốt. Khi thay đổi quyết định, thêm entry mới, đánh dấu entry cũ **Superseded** và dẫn tới entry thay thế; không xóa lý do/lịch sử cũ. Trạng thái triển khai/kiểm thử được duy trì riêng tại [CURRENT_STATUS.md](CURRENT_STATUS.md).

## 2026-12-23 — Đối chiếu state và lỗi muộn (Refs #85, PR #91)

**Accepted for implementation.** Thay một phần A4–A8 bên dưới sau rà soát:
chỉ phục hồi sau khi xác nhận lại các cổng bất định, chuẩn hóa tên đích,
không loại danh tính còn tin chờ. Ghi báo cáo trước mốc mới. Nếu state đã
thay nhưng bước sau lỗi, thử ghi `partial` và đối chiếu theo mã lượt trong state.
Không giả định giao dịch nguyên tử qua nhiều tệp và kênh ngoài. Listener nhận
lệnh trong khi một lượt chạy nền, từ chối quét khi bận.

## 2026-12-23 — Scanner fail-closed, lịch sử cổng và cảnh báo at-least-once (Refs #85)

**Status: Superseded in part** bởi quyết định đối chiếu state và lỗi muộn ở trên; kết quả CI và
review được theo dõi riêng ngoài quyết định này.

- **A2:** Bỏ hoàn toàn xếp hạng tổng hợp A+/A/A-/B/D/F, `max_cvss` và “Risk score
  x/10”. Báo cáo và cảnh báo chỉ nêu thay đổi so với baseline, số cổng
  open/closed/filtered/không đo và mức tham khảo theo cổng như thứ tự tra cứu,
  không phải CVSS hay kết luận lỗ hổng.
- **A4:** Mỗi cổng lưu quan sát gần nhất và lần xác nhận gần nhất. `FILTERED`
  không hiển thị là đang mở; cổng vắng mặt ghi `not_measured`. Cổng từng xác
  nhận OPEN nay `FILTERED` ≥3 lượt liên tiếp hoặc ≥24 giờ chuyển `stale` và phát
  `PORT_CONFIRMATION_STALE` một lần theo chuyển trạng thái; xác nhận lại xóa cờ.
- **A5:** Phân giải IPv4 tập trung; DNS rỗng/lỗi → `DNS_FAILED`, nhiều A →
  `TARGET_MULTIPLE_ADDRESSES`, ngoài `SCANNER_ALLOWED_TARGETS` →
  `TARGET_OUT_OF_SCOPE`, đổi IPv4 của cùng hostname →
  `TARGET_IDENTITY_CHANGED`. Tất cả fail-closed, giữ baseline; khóa `host@ipv4`
  và cần `--reset-baseline` để chấp nhận danh tính mới. ChatOps chỉ nhận IPv4
  literal trong allowlist.
- **A6/B14:** State ghi atomic có `fsync`, giữ `.bak`, từ chối state hỏng rõ ràng,
  khóa single-writer, `--restore-backup` tạo `.before-restore.bak`. Audit
  JSON-lines theo `scan_id` và pha `intent`/`committed`/`failed`. Giữ 10 snapshot
  mới nhất, ghi `snapshot_path` và `pruned_snapshots` vào audit.
- **A7:** Hàng đợi cảnh báo là **at-least-once**, không tuyên bố exactly-once;
  theo dõi từng kênh, backoff, giới hạn hàng đợi 100 và không nâng baseline khi
  không đủ chỗ; mỗi sự kiện mang `event_id`. Gửi lại sau timeout/dừng đột ngột
  có thể trùng ở kênh đã nhận nhưng chưa lưu xác nhận.
- **A8:** ChatOps yêu cầu đồng thời đúng chat và người gửi, callback dùng chung
  biên kiểm tra, quét tối đa 32 cổng, rate limit mặc định 3 lượt/60 giây mỗi
  `(chat,user)`, chỉ một lượt quét đồng thời; token/webhook được che bằng
  `[redacted]` trong log, lỗi, audit, báo cáo, state và phản hồi.

**Reason:** Yêu cầu của thầy và Issue #85 về dữ liệu không đầy đủ, phục hồi sau
sự cố, nguy cơ trùng cảnh báo và bảo vệ ChatOps.

**Consequences:** Kỳ vọng kiểm thử cũ được cập nhật theo hợp đồng mới; thêm 28 ca
trong `scanner/tests/test_issue85.py`. Không thay đổi gói đo 24 giờ `a9d7e716`
của #86 và không đổi stack. [Scanner](../scanner/README.md) và
[minh chứng](../evidence/MON-01/issue-85/README.md).

## 2026-11-27 — Nmap cho phép đo TCP (Refs #35, Related to #36 và #43)

**Status: Accepted.** Người dùng duyệt dùng Nmap và bỏ bộ quét TCP tự viết.

CLI, timer và lệnh Telegram `/scan` gọi cùng một scanner. Scanner chạy Nmap
TCP Connect cho một IPv4 và danh sách cổng cấu hình, rồi đọc XML bằng thư viện
chuẩn Python. Cổng thiếu kết quả xác định vẫn thuộc nhóm chưa xác định. Lỗi
thực thi hoặc XML không hợp lệ giữ baseline và xuất trạng thái lỗi.

Cách đo mới thay quyết định ở prototype Issue #9 về việc dùng trực tiếp
`socket.create_connection` để quét danh sách cổng. Giữ định dạng state JSON và
luồng cảnh báo đã kiểm thử. Nmap là phụ thuộc runtime trên máy quét. Xem
[cài đặt, nguồn tham khảo và kiểm thử](../scanner/README.md).

## 2026-11-27 — Dùng chung sự kiện giữa báo cáo và cảnh báo (Refs #35)

**Status: Accepted.** Người dùng duyệt bố cục báo cáo đơn giản, kết quả theo
cổng và phản hồi khi gửi báo cáo qua Telegram.

Mỗi thay đổi đã xác nhận có mã và danh sách cổng do phép so baseline tạo ra.
Audit và báo cáo nhận cùng dữ liệu mà notifier dùng. Audit giữ trường sự kiện
chính để tương thích với luồng hiện có và thêm `events` cho toàn bộ thay đổi trong
lượt đo. Logic so baseline đọc trực tiếp các trạng thái cổng, vì một cổng thiếu
kết quả chưa chứng minh cổng đã đóng. HTML nhúng CSS cục bộ để mở offline và in A4.

## 2026-11-10 — Demo probe layout: shared core + one module per vulnerability (Refs #68)

**Status: Accepted** — user approved this layout for the local demo, the EC2 lab demo
and the code walkthrough during review.

**Decision:** Keep `scripts/attacker/demo.py` as the CLI/dispatcher. Move shared
HTTP, login/CSRF/cookie, trace, fixture and redaction helpers into
`scripts/attacker/core.py`, and put each probe in
`scripts/attacker/probes/{idor,sqli,auth,release}.py`. Stored XSS stays in
`scripts/attacker/xss.mjs` because it needs Chromium. `scripts/demo/cli.py`
remains the short-command UX and delegates rendering to
`scripts/demo/report.py`. Each probe owns its `evidence`
(`observed`, `controls`, `limits`); the dispatcher/report layer does not infer
exploit content. `exploit_*.py` remain 5-line compatibility wrappers for existing
CI/evidence references but are not the canonical entrypoint. The positional
`phase` syntax and environment-derived phase inference are removed;
`--expect` is only an optional PASS/FAIL assertion.

**Reason:** A single large `demo.py` made it hard to open the exact scenario
during review and increased the cost of adding evidence, EC2 checks and future
scenarios. Copy-per-vulnerability scripts would duplicate login/CSRF/trace/report
logic. The core + probes layout keeps short commands, avoids duplication and
gives each vulnerability a single explainable file.

**Consequences:** A new probe implements one `run(...)` returning
`(result, evidence)`. Evidence stays bounded and synthetic-only; non-loopback
targets redact `observed` unless `--show-evidence` is explicitly allowed. Reports
are JSON plus Markdown under `.local/reports/security`. CI checks `demo.py` and
`probes/`. This does not change endpoints, payloads, PASS/FAIL semantics, lab
flags or the secure baseline.

## 2026-10-26 — One EC2 synthetic-data demo profile (Refs #44)

**Status: Accepted for implementation** — user explicitly requested completing the
one-EC2 lab plan. Deployment and human PR review remain separate gates.

Use one EC2/Nginx HTTPS origin for full KEVILO FE/BE. `NODE_ENV=production`
controls runtime/Secure cookies; `APP_PROFILE=production|lab` controls lab eligibility.
Default production profile rejects every enabled vulnerability flag in every Node
runtime. Explicit lab profile requires `LAB_DATA_ACK=synthetic-only`; fixture tools
also require a dedicated database with a `lab` name segment. No real customer data
or shared production database. Existing application defenses remain when all flags
are false; changing flags requires backend restart and is not hot reload.

During vulnerable phases restrict ingress to the authorized group/scanner source
IPs, retain loopback API/database, use bounded scenarios and finish all flags false.
Profile selection alone provides no network isolation. Same EC2 does not require a
second instance. Windows Python can be the external scanner/attacker; Ubuntu EC2
fulfills server/Linux practice. External-VM reboot acceptance in #35 is still a
separate backlog criterion and is not silently marked complete.

Preserve the same synthetic fixtures for before/after; restore only the verified
fixture order when a mutation requires PENDING state. Keep the stored XSS review
for retest. Build-time FE/BE revision metadata and frontend artifact hashes support
manual deployment verification; they are provenance, not cryptographic attestation
against a compromised server. No automatic CD or internet-facing mode switch.

**Supersedes:** the NODE_ENV-based flag restriction in the 2026-10-25 decision.
All other isolation, synthetic data, default defenses and evidence rules remain.
[Canonical demo commands](../scripts/attacker/README.md).

## 2026-10-25 ? Local security lifecycle isolation

**Status: Superseded in part** by the 2026-10-26 demo profile decision above. Historical local-first implementation follows.

Retain the existing stack and reuse SQLi implementation `59b75f3`. All four lab
flags default false; any enabled lab flag prevents production startup. Local
lifecycle tests use loopback APIs, a disposable PostgreSQL database and synthetic
data, with a harmless browser marker for XSS. Existing EC2 demo evidence remains
historical; do not deploy this revision against production with lab flags true.
Scanner timeouts remain uncertain, separate from confirmed closed ports; scores
based on port rules are heuristics and do not establish a vulnerability/CVSS finding.

**Related:** [local matrix](../evidence/TEST-02/local-20261025/README.md),
[website commands](../website/README.md), [monitoring](../scanner/README.md).

## 2026-10-02 — Thương hiệu KEVILO và Kiến trúc Nâng cấp UI/UX Premium

**Status: Accepted** — theo yêu cầu và phê duyệt trực tiếp của người dùng tại [Issue #51](https://github.com/LVTIT/PBL4-517/issues/51).

**Decision:**
1. Đổi tên thương mại giao diện website thành **KEVILO**, tagline *"Nâng chuẩn góc làm việc."*, định vị cửa hàng phụ kiện công nghệ cho góc làm việc. Giữ nguyên mã đề tài `PBL4-517`, khóa giỏ hàng `pbl517_cart_*`, cookie `pbl517.sid` và cơ sở dữ liệu hiện có.
2. Thiết kế giao diện theo phong cách công nghệ cao cấp (Graphite `#111827`, Nền `#F6F7F9`, Card trắng `#FFFFFF`, Accent Cobalt `#1D4ED8`, Border `#DCE1E8`). Typography dùng font **Be Vietnam Pro** (OFL 1.1) tự host đầy đủ các tệp WOFF2. Giữ nguyên ràng buộc công nghệ React + TypeScript + Vite + CSS thuần, không thêm thư viện runtime CSS/animation.
3. Bộ ảnh studio gồm 10 sản phẩm AI và 1 ảnh hero góc làm việc xuất định dạng WebP tối ưu (≤66KB, đạt chỉ tiêu dung lượng ≤180KB và ≤350KB). Mở rộng schema Prisma với trường nullable `imageKey` và script nạp catalog độc lập `npm run catalog:import` (mặc định dry-run) bảo toàn số lượng tồn kho và không tạo trùng tài khoản.
4. Đáp ứng tiêu chuẩn trợ năng **WCAG 2.2 AA** (vùng tương tác chuẩn 44×44px, độ tương phản ≥ 4.5:1, hỗ trợ phím/Escape/aria-live) và bổ sung bộ kiểm thử tự động Playwright + axe-core trong `devDependencies` bao phủ toàn diện 28 kịch bản responsive, catalog, cart, resilience.

**Reason:** Nâng tầm thẩm mỹ và trải nghiệm người dùng phục vụ báo cáo và bảo vệ đề tài PBL4-517, đồng thời đảm bảo chất lượng kỹ thuật, tính chịu lỗi và tính bảo mật theo chuẩn mực nghiêm ngặt của repository.

**Consequences:** Frontend có bộ token hoàn chỉnh, tài liệu rõ ràng, sẵn sàng triển khai môi trường production sau khi hoàn thành quy trình review và phê duyệt.

## 2026-09-27 — IP HTTPS for the initial EC2 deployment

**Status: Accepted** — human explicitly approved the Issue #14 checkpoints A/B proposal.

**Decision:** With no domain supplied, terminate HTTPS on Nginx using a publicly
trusted Let's Encrypt IP certificate, Certbot webroot validation, automatic
renewal and a deploy hook that validates Nginx before reload. Keep production
Secure cookies, loopback-only Express/PostgreSQL and VULN_IDOR_ENABLED=false.

**Reason:** Production session/CSRF behavior requires HTTPS; public HTTP cannot
verify authentication without weakening the accepted baseline.

**Consequences:** IP certificates are short-lived; renewal must remain enabled
and tested. If EC2 public IP changes, certificate and site configuration need
review. Certbot's renewal timer is explicitly within #14; persistent application
service remains #15. No domain purchase, Elastic IP or new AWS network policy.
Human separately approved minimal synthetic product/order verification data;
development seed and public demo credentials remain prohibited.

**Related:** [deployment/handoff](../docs/aws/ec2-deployment-review.md),
[verified results and limitations](../evidence/WEB-04/README.md).

## 2026-09-22 — CI bắt buộc và human-reviewed delivery

**Status: Accepted** — yêu cầu trực tiếp của người dùng, [Issue #28](https://github.com/LVTIT/PBL4-517/issues/28).

**Decision:** Năm job CI độc lập chạy trên PR vào main và push main: repository policy, backend build, frontend TypeScript/build, integration với PostgreSQL 16 thật và Secure Baseline, Python syntax. Node 24, npm lockfiles và stack giữ nguyên; npm audit HIGH/CRITICAL chặn merge theo policy. Mọi task qua feature branch và PR, thành viên khác review, Team Leader/Owner final merge; Agent không merge/approve hoặc dùng PR merge thay evidence để đóng Issue.

**Reason:** Tách code tồn tại, kiểm chứng tự động và human review; phòng commit secret/artifact và bảo vệ baseline trước triển khai #14.

**Consequences:** Repository settings/protection cần human review trước áp dụng, CI YAML không tự enforce merge restriction. CD chưa triển khai; sau manual deployment #14 có evidence mới thiết kế automation dùng production approval và exact tested SHA/artifact. Không tạo deployment command bằng suy đoán. Hướng dẫn canonical ở [CI/CD](../docs/devops/ci-cd.md), [branch protection proposal](../docs/devops/github-branch-protection.md); kết quả chạy thật ở [evidence](../evidence/DEVOPS-01/README.md).

## 2026-09-21 — Region cho AWS-02

**Status: Accepted**

**Decision:** Dùng Singapore (`ap-southeast-1`) cho EC2 của project trong Issue #6, theo xác nhận trực tiếp của người dùng.

**Reason:** Người dùng đã chọn Region này khi thực hiện launch; trước đó repository chưa có quyết định Region.

**Consequences:** Chọn đúng Region khi quản lý EC2, key pair và Security Group. Giữ stack/kiến trúc Accepted; Issue #6 chỉ xác minh Ubuntu, SSH và Nginx mặc định. Chi tiết môi trường/evidence ở [tài liệu AWS](../docs/aws/ec2-launch.md); tiến độ ở [CURRENT_STATUS.md](CURRENT_STATUS.md).

## 2026-09-14 — Chọn web technology stack cho Issue #7

**Status: Accepted**

**Decision:** React + TypeScript + Vite, CSS thuần; Node.js 24 LTS + Express 5 + TypeScript; PostgreSQL 16 + Prisma 7. Production target: Ubuntu Server 24.04 LTS trên AWS EC2, Nginx phục vụ frontend/proxy API, systemd quản lý backend.

**Reason:** Tận dụng TypeScript từ PBL3, phù hợp nhóm ba người, dữ liệu quan hệ và mục tiêu học Linux/AWS. Người dùng đã xác nhận lựa chọn và yêu cầu hoàn thành Issue #7, commit vào `main`; không suy diễn thành xác nhận riêng của từng thành viên.

**Consequences:** Khóa dependency, học React/Express/Prisma, quản lý frontend/backend riêng. Target production được chấp nhận nhưng chưa đồng nghĩa đã deploy. Không tự đổi stack nếu không có quyết định mới.

**Related:** [Issue #7](https://github.com/LVTIT/PBL4-517/issues/7), commit [`e1cc09c`](https://github.com/LVTIT/PBL4-517/commit/e1cc09c), [hồ sơ lịch sử](../docs/README.md), [WEB_STACK.md](WEB_STACK.md).

## 2026-09-14 — Skeleton local và quy ước API cho Issue #8

**Status: Accepted**

**Decision:** Source ở `website/frontend` và `website/backend`; chỉ triển khai Home, Login, Products, backend/database và khả năng chạy từ clone sạch. Frontend dùng relative `/api/...`; Vite proxy local và Nginx giữ nguyên prefix khi deploy sau này. Backend production chạy JavaScript compile bằng Node.

**Reason:** Yêu cầu trực tiếp của người dùng cho Issue #8 và hướng kiến trúc Issue #7; cần frontend/backend/PostgreSQL kết nối thật, dễ bàn giao và không phải viết lại khi đưa lên EC2.

**Consequences:** Cần lockfile riêng, `.env.example`, migration/seed, README đầy đủ và kiểm thử thật trước khi đánh dấu DoD. Cart/payment/admin đầy đủ, AWS và scanner không thuộc scope này.

**Related:** [Issue #8](https://github.com/LVTIT/PBL4-517/issues/8), [ARCHITECTURE.md](ARCHITECTURE.md), [website/README.md](../website/README.md).

## 2026-09-14 — PostgreSQL session, cookie và CSRF

**Status: Accepted**

**Decision:** Theo yêu cầu session phía server của Issue #8, dùng `express-session` với `connect-pg-simple`, bảng PostgreSQL được migration quản lý, cookie HttpOnly/SameSite=Lax, Secure khi production. Password bcrypt cost 12; session ID được tạo lại khi login. CSRF synchronizer token lấy qua `GET /api/auth/csrf`, gửi `X-CSRF-Token` cho login/logout.

**Reason:** Lưu phiên qua restart, tránh token nhạy cảm trong localStorage, đáp ứng yêu cầu password hashing và bảo vệ state-changing requests có cookie. CSRF token là lựa chọn triển khai trong phạm vi được giao, tương thích same-origin proxy.

**Consequences:** Auth cần PostgreSQL hoạt động; frontend giữ cookie cùng session khi lấy/gửi token, lấy token mới sau khi session đổi. Production HTTPS và `trust proxy` phải cấu hình theo proxy thực tế. Account seed công khai chỉ dùng local/testing.

**Related:** [Issue #8](https://github.com/LVTIT/PBL4-517/issues/8), [session middleware source](../website/backend/src/middleware/session.ts), [CSRF source](../website/backend/src/middleware/csrf.ts), [SECURITY_PLAN.md](SECURITY_PLAN.md).

## 2026-09-14 — Prisma 7, migration và dữ liệu tiền chính xác

**Status: Accepted**

**Decision:** Dùng Prisma 7 với `prisma.config.ts`, client generate và PostgreSQL driver adapter; CLI/Client khóa cùng phiên bản. Commit migration SQL cho User, Product, Session; clone mới áp dụng `migrate deploy`, seed tường minh. Giá dùng PostgreSQL `Decimal(12,2)`, API trả chuỗi.

**Reason:** Yêu cầu đúng major Prisma 7, migration tái lập được và tránh floating point thiếu kiểm soát cho giá sản phẩm.

**Consequences:** Generate client khi cài/build; không dùng `db push` làm đường setup duy nhất. Seed upsert dữ liệu demo, reset password/role và sản phẩm fixture; bị chặn khi `NODE_ENV=production`. Tạo migration mới bằng `migrate dev` cần shadow database phù hợp.

**Related:** [Issue #8](https://github.com/LVTIT/PBL4-517/issues/8), [schema](../website/backend/prisma/schema.prisma), [migration](../website/backend/prisma/migrations/20260914000000_initial/migration.sql), [Prisma 7 official guide](https://www.prisma.io/docs/guides/upgrade-prisma-orm/v7).

## 2026-09-14 — Knowledge base và tách secure baseline khỏi OWASP lab

**Status: Accepted**

**Decision:** Theo yêu cầu bổ sung của người dùng trong task Issue #8, `wiki/` là nguồn context lâu dài, root `AGENTS.md` hướng dẫn bootstrap, README subsystem giữ lệnh setup canonical. `main` giữ secure baseline; vulnerable → exploit → evidence → fix → retest thực hiện trong môi trường/branch lab được kiểm soát với dữ liệu giả.

**Reason:** Thành viên và AI Agent tiếp theo cần biết quyết định, tiến độ và ranh giới đã chốt mà không suy đoán lại; mục tiêu OWASP không làm yếu website baseline hoặc nhầm kế hoạch với kết quả.

**Consequences:** Cập nhật current status sau công việc đáng kể, ghi decision mới khi đổi kiến trúc, ưu tiên link để tránh trùng tài liệu. Lab/scenario và hạ tầng tương lai phải ghi Planned hoặc Proposed đúng tình trạng; không lưu báo cáo/evidence trong wiki.

**Related:** [wiki/README.md](README.md), [DEVELOPMENT.md](DEVELOPMENT.md), [SECURITY_PLAN.md](SECURITY_PLAN.md), [Issue #8](https://github.com/LVTIT/PBL4-517/issues/8).

## 2026-09-18 — Mở rộng tính năng e-commerce tạo bề mặt kiểm thử OWASP Top 10

**Status: Accepted**

**Decision:** Bổ sung các tính năng cốt lõi cho website nhưng giữ cấu trúc cơ bản và tinh gọn:
1. Xác thực mở rộng: Đăng ký (`Register`), Quản lý hồ sơ (`Profile`), Đổi mật khẩu (`changePassword`).
2. Danh mục & Tìm kiếm: Lọc `category`, tìm kiếm theo từ khóa `search`, xem chi tiết sản phẩm.
3. Đánh giá sản phẩm (`Review`): Xếp hạng 1–5 sao và bình luận đánh giá.
4. Giỏ hàng & Đơn hàng (`Cart` & `Order`): Quản lý giỏ hàng phía client (`CartContext`), tạo đơn hàng với tính toán giá và trừ kho phía server, chặn truy cập trái phép IDOR (`/api/orders/:id`).
5. Phân quyền Quản trị viên (`ADMIN`): Bảng điều khiển admin (`/admin`) cho phép thêm/xóa sản phẩm và cập nhật trạng thái đơn hàng thông qua middleware `requireAdmin`.

**Reason:** Đáp ứng yêu cầu của đề tài PBL4-517: Website thương mại điện tử cần đủ các chức năng nghiệp vụ thông dụng để tạo bề mặt tấn công (attack surface) phong phú cho các bài lab OWASP Top 10 (Injection, Broken Authentication, XSS, Broken Access Control / IDOR, Security Misconfiguration), đồng thời duy trì Secure Baseline trên nhánh `main`.

**Consequences:** Thêm migration schema cho `Review`, `Order`, `OrderItem`, `OrderStatus` và `category` cho `Product`. Cập nhật `seed.ts` tài khoản admin demo. Cả frontend và backend cần tiếp tục duy trì 100% build pass và type safety.

**Related:** [wiki/CURRENT_STATUS.md](CURRENT_STATUS.md), [wiki/SECURITY_PLAN.md](SECURITY_PLAN.md), [website/README.md](../website/README.md).

## 2026-09-18 — Chuẩn hóa kịch bản khai thác OWASP bằng script và cờ cấu hình môi trường

**Status: Accepted**

**Decision:** Thay vì chỉnh sửa/comment code thủ công trong lúc demo, hệ thống sử dụng các cờ cấu hình môi trường độc lập (ví dụ `VULN_IDOR_ENABLED=true/false` trong `.env`) để bật/tắt từng kịch bản lỗ hổng. Xây dựng bộ script khai thác tự động lưu trong `scripts/attacker/` (khởi đầu với `exploit_idor.py`).

**Reason:** Đảm bảo nhánh `main` luôn duy trì **Secure Baseline** mặc định (`VULN_*=false`) khi triển khai lên AWS Cloud, đồng thời cho phép bật nhanh chế độ thực nghiệm an toàn khi bảo vệ đồ án trước giảng viên mà không gây rủi ro lỗi cú pháp hay làm xáo trộn mã nguồn.

**Consequences:** Mọi kiểm thử tự động (integration tests) mặc định chạy trên Secure Baseline (100% pass). Khi làm lab/demo, chỉ cần thay đổi cờ môi trường và chạy script Python tương ứng từ máy tấn công (Attacker).

**Related:** [wiki/CURRENT_STATUS.md](CURRENT_STATUS.md), [wiki/SECURITY_PLAN.md](SECURITY_PLAN.md), [scripts/attacker/exploit_idor.py](../scripts/attacker/exploit_idor.py).

## 2026-09-22 — Mở rộng chu trình IDOR toàn diện và Phòng thủ chuyên sâu tại tầng Database

**Status: Accepted**

**Decision:** 
1. Mở rộng kịch bản OWASP A01 (IDOR) từ Read-only thành chu trình toàn vẹn (Full-Lifecycle): Đọc trộm (`GET /api/orders/:id`), Sửa địa chỉ nhận hàng (`PATCH /api/orders/:id`), và Hủy đơn hàng (`POST /api/orders/:id/cancel`).
2. Áp dụng kỹ thuật Phòng thủ chuyên sâu (Defense-in-Depth) tại tầng Database: Khi ở Secure Baseline (`VULN_IDOR_ENABLED=false`), thay vì nạp dữ liệu lên RAM rồi lọc bằng code ứng dụng, Prisma ép trực tiếp điều kiện sở hữu `where: { id: orderId, userId: requestingUserId }`. Phân biệt mã phản hồi 403 Forbidden cho mục đích lab/chấm điểm và ghi nhận cơ chế 404 Not Found (Denial of Existence) cho mô hình Zero-Trust.
3. Bổ sung các công cụ khai thác tương ứng trong `scripts/attacker/` (`exploit_idor_update.py`, `exploit_idor_cancel.py`) và bộ tài liệu bằng chứng `evidence/OWASP-01/`.

**Reason:** Nâng cao tính thực tế của kịch bản an toàn thông tin (chứng minh hành vi chiếm đoạt kiện hàng và phá hoại giao dịch qua IDOR), triệt tiêu nguy cơ rò rỉ dữ liệu nhạy cảm vào RAM Node.js, và hoàn thiện hồ sơ nghiệm thu cho đồ án PBL4.

**Consequences:** Backend có thêm 2 endpoint nghiệp vụ có kiểm soát phân quyền chặt chẽ; integration test mở rộng bao phủ cả 3 thao tác cho cả hai vai trò (chủ đơn hợp lệ và kẻ tấn công); tài liệu đồ án có đầy đủ bằng chứng đối chiếu trước - sau khi khắc phục.

**Related:** [wiki/CURRENT_STATUS.md](CURRENT_STATUS.md), [wiki/SECURITY_PLAN.md](SECURITY_PLAN.md), [evidence/OWASP-01/README.md](../evidence/OWASP-01/README.md).

