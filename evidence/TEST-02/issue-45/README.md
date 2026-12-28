# Ma trận nghiệm thu và nguồn kiểm chứng W1–W4

Refs #45. Related to #17, #33, #34, #36, #41, #42, #44, #46, #83, #86.
Lê Viết Thương đối chiếu ngày 23/12/2026. Thời gian trong bảng theo UTC+7,
log giữ nguyên UTC. Các liên kết vào #92 cố định tại 7e7d6c2 để đọc được
trước khi PR được duyệt. [Bảng phân công và giới hạn của 13 issue](https://github.com/LVTIT/PBL4-517/blob/7e7d6c2fe568b6b5eb40156498b0fad8e6b3e33c/evidence/TEST-02/handoff.md).

## Phần có thể đưa vào Word

- **2.4.4 và 3.2.2.** [Đối chứng A3](network.md) bổ sung ca gián đoạn thực trong môi trường cô lập. Cùng một dịch vụ đang lắng nghe, cả loại gói và mất đường kết nối đều có thể cho FILTERED.
- **3.1.6 và 3.2.1.** [Giờ build và xác minh 70 tệp](release.md) của bản web 601c237. Tách bản web khỏi mã 31909ae đã kiểm thử trên GitHub.
- **3.2 và 3.3.** Hai bảng dưới đây tách số ca kiểm thử, số lượt đo EC2 và kết quả quan sát trên từng môi trường. Không cộng các bộ kiểm thử qua nhiều phiên bản.

## A10 · Chứng cứ chạy thật

| Mã và ngày | Môi trường | Kỳ vọng và thực tế | Bản ghi |
|---|---|---|---|
| 6b8a7bead028beb92098bf60ce40965cf0e7d2d1, 30/11 | Ubuntu 24.04.5, Python 3.12.16, gói Nmap 7.94 | 66/66 đạt, 0,415 giây | [66 tên ca và kết quả](scanner-66.txt) · [Job gốc](https://github.com/LVTIT/PBL4-517/actions/runs/46431124669/job/141890880778) |
| 31909ae4d124190292d91019219fbad8e6c4c741, 23/12 | Ubuntu 24.04.5, Python 3.12.16, gói Nmap 7.94 | 114/114 đạt, 0,888 giây | [114 tên ca và kết quả](scanner-114.txt) · [Job gốc](https://github.com/LVTIT/PBL4-517/actions/runs/51277567756/job/158397019656) |
| Cùng 31909ae, 23/12 | Ubuntu 24.04.5, Node 24.22.3, npm 11.19.1, PostgreSQL 16 trong CI | 41/41 tích hợp gồm A09, 9/9 bộ bảo mật, không bỏ qua | [Log theo ca](backend.txt) · [Job gốc](https://github.com/LVTIT/PBL4-517/actions/runs/51277567756/job/158397020080) |

Với mỗi job Python, lấy đúng phần `python -m unittest discover -s scanner/tests -v`.
Giữ giờ, tên, kết quả, dòng tổng và OK. Bỏ stdout phụ tại vị trí
`[output removed]`. Các dòng ok riêng thuộc ca ngay trước đó. Đã đối chiếu
tập tên đầy đủ mô-đun, lớp, phương thức với các hàm test_ trong scanner/tests
tại mỗi commit. Không có ca thiếu hoặc trùng. Bộ cũ gồm 4 cấu hình, 14
an toàn, 6 Nmap, 13 độ bền và 29 báo cáo. Bộ mới giữ 63 tên đầy đủ.
Ba ca thay tên và điều kiện kiểm tra liên quan đến audit sau lỗi DNS,
tra cứu cổng lạ và mức tham khảo trong HTML. Ngoài ra có 6 ca Web24,
35 ca của #85 và 7 ca relay Telegram, tổng cộng 63 + 3 + 6 + 35 + 7 = 114.
Trùng tên cũng chưa chứng minh nội dung ca không thay đổi. Thời gian
của bộ kiểm thử không phải độ trễ thông báo.

Với backend, lấy các dòng kết quả và tổng kết của hai lần chạy Node.
Các nhóm cha có trong số đếm của runner. Dòng login audit trong nhóm
41 đạt sau 133,408651 ms. [Mã kiểm thử](../../../website/backend/tests/login-audit.test.mjs)
và [hồ sơ A09](../../OWASP-05/README.md) cho biết điều kiện đối chứng.
Giờ in trong log CI có thể là lúc xuất lại tệp kết quả. Không dùng khoảng
giữa các dòng làm thời gian chạy.

## #44 · Phạm vi xác nhận của từng ca

Các cột trước và sau dùng [dữ liệu thử Windows ngày 25/10](../local-20261025/README.md)
tại eb4d9fe nếu không ghi riêng. Cột cuối dùng log 31909ae ở trên và
ghi rõ giới hạn trên AWS. [Lần tích hợp PR #56](../pr56-integration-20261026/README.md)
là hồ sơ lịch sử độc lập.

| Tiêu chí và điều kiện | Trước thay đổi | Kiểm soát và thử lại | Phạm vi đã xác minh |
|---|---|---|---|
| A01, hai tài khoản và đơn mẫu | Người khác có thể đọc và thay đổi đơn | Kiểm tra chủ đơn, từ chối 403 và giữ dữ liệu | CI đạt. [Bản web 601c237](https://github.com/LVTIT/PBL4-517/blob/7e7d6c2fe568b6b5eb40156498b0fad8e6b3e33c/evidence/TEST-02/issue-86/web-release.md) đạt trên DB thử |
| A03, tìm kiếm dữ liệu mẫu | Trả dòng ngoài phạm vi | Xử lý đầu vào như giá trị tìm kiếm, tìm kiếm hợp lệ vẫn hoạt động | CI đạt, chưa kiểm chứng trên AWS |
| A03, hiển thị đánh giá | Dấu kiểm thử thực thi trên trình duyệt | Hiển thị dạng chữ, dấu không chạy | CI đạt, chưa kiểm chứng trên AWS |
| A07, tài khoản thử | Không áp giới hạn trong lab | Bật giới hạn, lượt 11 và 12 bị chặn | CI đạt. 601c237 có thử riêng middleware trên máy phát triển |
| A09, lỗi đăng nhập và vượt ngưỡng | Ngày 19/12 trên 673255b thiếu sự kiện | Thêm audit, đối chiếu mã yêu cầu và cảnh báo | CI đạt, bản web 601c237 chưa có auditLogin |
| #61, #63, #65, dữ liệu và tồn kho | [Tranh chấp tồn kho](../../BUG-61/README.md), [mã lỗi](../../BUG-63/README.md), [chuyển trạng thái](../../BUG-65/README.md) | CI xác nhận hoàn kho, rollback, luồng đồng thời và phân loại lỗi | Đạt trong CI. Ba issue còn mở, chưa xác nhận cùng kết quả trên web thật |
| #33, #41, A05 | Chưa có cặp thay đổi SG và phục hồi được nghiệm thu | [SG, NACL và listener](https://github.com/LVTIT/PBL4-517/blob/7e7d6c2fe568b6b5eb40156498b0fad8e6b3e33c/evidence/TEST-02/issue-86/README.md) đã kiểm tra ngày 23/12 | Đã xác minh cấu hình. Chưa xác minh chu trình A05 trên AWS |
| #36, #43, so sánh trạng thái và kênh | Có quan sát bất định và lỗi gửi trong bộ thử | [Thử phục hồi #85](../../MON-01/issue-85/README.md), [tin Telegram thật với dữ liệu giả](https://github.com/LVTIT/PBL4-517/blob/7e7d6c2fe568b6b5eb40156498b0fad8e6b3e33c/evidence/TEST-02/issue-86/B11.md) | Telegram API xác nhận. Discord chưa cấu hình. Chưa có cặp thay đổi và phục hồi qua hai kênh |
| #17, #42, web và nhật ký | [Quy trình và nguồn hình W2](https://github.com/LVTIT/PBL4-517/blob/7e7d6c2fe568b6b5eb40156498b0fad8e6b3e33c/evidence/W02/README.md) | [Đối chiếu nhật ký hai máy](https://github.com/LVTIT/PBL4-517/blob/7e7d6c2fe568b6b5eb40156498b0fad8e6b3e33c/evidence/LINUX-03/README.md) và [reboot máy đo](https://github.com/LVTIT/PBL4-517/blob/7e7d6c2fe568b6b5eb40156498b0fad8e6b3e33c/evidence/TEST-02/issue-86/reboot.md) | HTTPS và health đạt khi kiểm tra. SSH thành công trên máy đo. Truy cập quản trị web qua SSM |

## Việc chuyển sang W5

- [ ] Thương chốt B12 sau 00:30 ngày 24/12. Đối chiếu 288 mốc chính, hai mốc bổ sung, khoảng thời gian thực và bản sao. Không tự lấp mốc.
- [ ] Thương và Ninh đối chiếu thời điểm nhận của cùng sự kiện cho B11. Ghi rõ giới hạn Telegram. Giữ mở tiêu chí Discord của #36 nếu nhóm tiếp tục dùng một kênh.
- [ ] Nhóm quyết định phạm vi nghiệm thu #41 và #44. Bằng chứng cấu hình hiện hành không thay thế một cặp thử trước và sau. Không thay đổi quyền truy cập AWS để hoàn thành tài liệu.
- [ ] Toàn rà kết luận AWS với Thương, tách khỏi kết quả CI. Không gán SHA cho hai bản local 21/12 khi chưa xác định được nguồn.
- [ ] Mỗi thành viên thực hành, đối chiếu bảng với bản Word, ghi người duyệt và quyết định nghiệm thu từng issue. [ALB](../../../docs/aws/alb-design.md) vẫn ở mức thiết kế.
