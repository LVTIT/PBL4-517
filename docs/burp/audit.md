# Biên bản đối chiếu minh chứng phòng thủ KEVILO

**Giai đoạn 2 ngày 28/12/2026.** [Buổi demo sau vá trên EC2](../../evidence/TEST-02/ec2-20261228/README.md) bổ sung đủ bốn ảnh Burp chuyển tiếp. Phụ lục I của [báo cáo](../../Bao-cao_PBL4.pdf) trình bày các phản hồi bên cạnh kết quả trên trình duyệt và nhật ký. [Phiếu nghiệm thu](../../evidence/TEST-02/burp-local/README.md) chờ nhóm rà chéo.

**Giai đoạn 1 trên máy cục bộ** có kết quả cho bốn ca. Bảng bên dưới giữ các giới hạn của báo cáo cũ để phân biệt nguồn trước và sau vá.

## Nguồn và giới hạn

- [Báo cáo trực quan](../../TrucquanCacloi.docx) có trong `main` từ PR #81. Số hình và kết luận dưới đây theo chú thích và bảng tổng hợp của báo cáo. Không gán toàn bộ hình cho một phiên hoặc một commit kiểm thử.
- [Hướng dẫn Burp](README.md) và [bản Word](Huong-dan-Burp-Suite-KEVILO.docx) minh họa thao tác trên danh mục bình thường. Sáu hình này và [ảnh phạm vi local](screenshots/07-target-scope.png) chỉ minh họa cách dùng công cụ.
- [Ma trận TEST-02](../../evidence/TEST-02/local-20261025/README.md) và [biên bản hồi quy](../../evidence/TEST-02/pr56-integration-20261026/README.md) ghi kết quả ở các lần kiểm thử trước. [Mã kiểm thử](../../website/backend/tests/security-lifecycle.test.mjs) cho biết phạm vi kiểm tra, còn kết quả phải đối chiếu với biên bản tương ứng.

## Đối chiếu trên EC2 ngày 28/12

- **A01.** Ảnh [sửa đơn](../../evidence/TEST-02/ec2-20261228/A01/A01-04-patch-403.png) và [hủy đơn](../../evidence/TEST-02/ec2-20261228/A01/A01-05-cancel-403.png) đều ghi 403 FORBIDDEN. Cùng với quyền xem, cả ba thao tác trả 200 khi KH1 dùng đơn của mình. KH2 vẫn thấy địa chỉ ban đầu và trạng thái chờ xử lý. Hai số đo kho đều sau lúc từ chối hủy.
- **A03.** [Tìm kiếm UNION](../../evidence/TEST-02/ec2-20261228/A03/SQLi/A03-SQLi-04-union-0.png) trả mảng rỗng. Tìm kiếm hợp lệ trả đúng sản phẩm. [Tạo đánh giá](../../evidence/TEST-02/ec2-20261228/A03/XSS/A03-XSS-03-post-201.png) trả 201. Trình duyệt hiện văn bản và không tạo phần tử ảnh từ đánh giá.
- **A07 và A09.** [Lịch sử đăng nhập](../../evidence/TEST-02/ec2-20261228/A07/A07-04-ten-401.png) ghi mười lượt 401 và lượt thứ 11 trả 429. [Nhật ký lúc 16:17:08](../../evidence/TEST-02/ec2-20261228/A07/A07-journal-161708.png) khớp theo giây và trạng thái. Bảng 67 đối chiếu mã yêu cầu của hai phản hồi khác có đầy đủ thông tin ở cả hai phía.

## Đối chiếu trên máy cục bộ

Theo [bản tổng kết hồi quy đã lưu](../../evidence/TEST-02/pr56-integration-20261026/security-lifecycle.txt), bộ kiểm thử có 7 phép kiểm đạt và không có phép kiểm bị bỏ qua. Những số hình dưới đây thuộc báo cáo trực quan cục bộ.

| Phạm vi | Bằng chứng đã ghi | Giới hạn còn lại |
| --- | --- | --- |
| A01 · Đọc đơn | Hình 3.1–3.10 và 3.17–3.20 ghi nhận quyền của chủ đơn và việc từ chối người khác sau vá. | Hai lượt dùng hai đơn khác nhau. Có đối chứng quyền đọc, chưa phải phép so sánh trên cùng một đơn. |
| A01 · Sửa và hủy đơn | Hình 3.11–3.16 ghi nhận thay đổi trước vá. Bảng tổng hợp mục 4 ghi nhận API từ chối cả hai thao tác sau vá. | Thiếu ảnh Burp sau vá riêng cho **sửa** và **hủy**. Hình 3.19–3.20 chỉ minh họa quyền đọc. |
| A03 · SQL Injection | Hình 3.21–3.28 có đối chứng tìm kiếm bình thường và so sánh trước, sau vá cho trường hợp chính. | Biến thể UNION có trong hồi quy, chưa có minh chứng Burp riêng trong báo cáo. |
| A03 · Stored XSS | Hình 3.29–3.35 ghi nhận cùng đánh giá đã lưu, cách hiển thị và hành vi trình duyệt trước, sau vá. | Thiếu minh chứng Burp cho phần truyền dữ liệu. Trình duyệt và DOM vẫn là căn cứ để kết luận về thực thi. |
| A07 · Giới hạn đăng nhập | Hình 3.36–3.41 ghi nhận cơ chế giới hạn sau vá và đối chứng đăng nhập hợp lệ. | Đủ cho phạm vi giới hạn cục bộ đã báo cáo. Chưa chứng minh hiệu quả trên nhiều máy chủ. |

[Giám sát dịch vụ A05](../../evidence/MON-01/website-demo-20261128/README.md) thuộc phần hạ tầng. Không tính vào bốn nhóm web và không suy rộng kết quả local sang AWS.

## Mốc kiểm chứng

- Ngày 26 và 30/11/2026, nhóm đã ghi nhận hoạt động của proxy và giao diện Burp Community với danh mục local. Các mốc này xác nhận thao tác công cụ.
- Biên bản cũ trên nền mã nguồn `1444cb9` ghi nhận 40/40 kiểm tra tích hợp backend, 2/2 kiểm tra cấu hình, 26/26 kiểm tra lỗi dữ liệu và 58/58 kiểm tra giao diện. Hai bộ kiểm thử Python đạt 55/55 và 9/9 với kênh gửi mô phỏng. Đây là số liệu lịch sử, không phải kết quả chạy lại trên nhánh hiện tại.
- Tại `8909fa6`, [backend-integration](https://github.com/LVTIT/PBL4-517/actions/runs/45735757721/job/139628468713) đạt và [backend-build](https://github.com/LVTIT/PBL4-517/actions/runs/45735757721/job/139628468775) bị chặn ở kiểm tra phụ thuộc. Tại `b6783f4`, [cả sáu kiểm tra CI](https://github.com/LVTIT/PBL4-517/actions/runs/50509918812) đã đạt. Kết quả này chỉ áp dụng cho commit đó.
- Ngày 28/12/2026, bộ ảnh EC2 đã được che và [lập danh sách SHA-256](../../evidence/TEST-02/ec2-20261228/SHA256SUMS). Nhóm vẫn cần xác nhận phần nghiệm thu độc lập với việc rà soát [PR #76](https://github.com/LVTIT/PBL4-517/pull/76).

Xem [nguyên nhân và cách vá](labs.md) cùng [kịch bản trình bày](presentation.md). Phạm vi dự án được theo dõi ở [#44](https://github.com/LVTIT/PBL4-517/issues/44) và [#68](https://github.com/LVTIT/PBL4-517/issues/68).
