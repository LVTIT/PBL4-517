# A10 · Hai bản dựng website local ngày 21/12/2026

Refs #87, related to #45.

| Thành phần | Mốc log npm (UTC+7) | Giờ sửa manifest (UTC+7) | Đối chiếu nội dung |
| --- | --- | --- | --- |
| Frontend | 00:57:35,111 | 00:57:38,371 | [Log lọc](frontend-build.txt), [manifest](frontend.release.json), 36/36 tệp khớp |
| Backend | 00:57:35,112 | 00:57:45,777 | [Log lọc](backend-build.txt), [manifest](backend.release.json), 38/38 tệp khớp |

Npm 11.17.0, Node.js 24.19.0 trên Windows. Hai log có lệnh `npm run build`
và mã thoát 0. Mốc log lấy từ tên tệp npm theo UTC. Giờ sửa manifest lấy từ
LastWriteTime của tệp trên máy dựng. Manifest được ghi ở bước đóng dấu sau
khi biên dịch. Giờ kết thúc lệnh chưa có bản ghi riêng.

Hai manifest ghi SHA local `e2bd50f1dba19333c81b527e00e495bed4bbe766`
và `dirty: false`. API GitHub trả HTTP 422 khi tra SHA local tại thời điểm
đối chiếu. [SHA tham chiếu truy xuất được](https://github.com/LVTIT/PBL4-517/commit/f629ff9e323e2a59ccfaf5d088a1ca2d15aed5a1)
là `f629ff9e323e2a59ccfaf5d088a1ca2d15aed5a1`. Cả hai commit có cùng cây Git
`website` là `7d0b9a67308336321cfb5b2f7e6b59f20568bfd0` và
`scripts/release` là `36f65ff5595f54fb611fdd26f074b5445c9048a7`.
`git diff --name-only f629ff9 e2bd50f -- website scripts/release` không có đầu ra.
SHA tham chiếu định danh phần mã nguồn giống nhau. SHA in trong hiện vật vẫn
là SHA local.

Ngày 24/12, chạy tại thư mục gốc với hai thư mục dist còn lại trên máy:

```powershell
node scripts/release/verify-local.mjs website/frontend/dist e2bd50f1dba19333c81b527e00e495bed4bbe766
node scripts/release/verify-local.mjs website/backend/dist e2bd50f1dba19333c81b527e00e495bed4bbe766
```

Cả hai lệnh trả `ARTIFACTS_VERIFIED`. Đếm mục `files` trong từng manifest
và tính lại SHA-256 từng tệp cho kết quả 36/36 và 38/38. Manifest công bố
được giới hạn ở tên thành phần, SHA, cờ dirty và danh sách tên tệp/mã băm.
Hồ sơ gốc #45 chưa đủ định danh để khẳng định trùng hai hiện vật này.
[Biên bản phiên bản EC2](https://github.com/LVTIT/PBL4-517/blob/23eef19edd21742f3627b73874b4040c8ee37040/evidence/TEST-02/issue-45/release.md)
xác minh riêng website `601c237`.
