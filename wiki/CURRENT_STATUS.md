# Current Project Status

**28/12/2026 · Refs #83, Related to #44, #45, #87.** Thành viên đã demo năm ca sau vá trên EC2. [Bộ 25 ảnh đã che](../evidence/TEST-02/ec2-20261228/README.md) có đủ bốn ảnh Burp chuyển tiếp. A01 ghi 403 cho cả ba thao tác trên đơn của khách khác và 200 cho chủ đơn. A03 có đối chứng tìm kiếm hợp lệ và đánh giá hiển thị dưới dạng văn bản. A07 ghi mười phản hồi 401 rồi một 429. A09 có hai cặp phản hồi và nhật ký khớp mã yêu cầu từ các lượt trước. Phụ lục I trong [Word](../Bao-cao_PBL4.docx) và [PDF](../Bao-cao_PBL4.pdf) ở trang 96–99, kèm hình 27–31 và bảng 66–67. [Kịch bản trình bày](../docs/burp/presentation.md) dẫn tới từng đối chứng.

Danh mục ở trang 62 chỉ gồm 11 tài liệu bên ngoài được trích trong bài. Phụ lục A.1 ở trang 63 tập hợp 32 liên kết đến hồ sơ của nhóm. Chú thích hình ghi nguồn ảnh và sơ đồ. Nhóm đã xuất PDF 99 trang bằng Microsoft Word và đối chiếu với DOCX. Cả 185 liên kết nội bộ dẫn đúng trang. Hai bản có cùng 71 lượt liên kết ngoài đến 60 địa chỉ. Trang bìa và nội dung phân công tại bảng 43 trang 69 giữ nguyên so với bản ngày 27/12.

Mốc ứng dụng là `bf99eeb` theo [hồ sơ phát hành ngày 27/12](../evidence/TEST-02/issue-83-final/README.md). Nhánh tài liệu dựa trên `main` tại `25ea94c`, có cùng mã nguồn giao diện và backend trong hai thư mục `src`. Ảnh ngày 28/12 không ghi riêng phiên bản web hay số phiên bản Burp. Hai ảnh kho đều chụp sau khi hủy bị từ chối. Việc rà chéo, nghiệm thu nhóm và các mục hạ tầng còn mở được theo dõi riêng. Những ghi nhận dưới đây phản ánh thời điểm của từng đợt.

**27/12/2026 · Refs #83, Related to #34, #36, #44, #87, #88.** [Word](../Bao-cao_PBL4.docx) và [PDF](../Bao-cao_PBL4.pdf) có 95 trang. Bảng 60 ở trang 90 dẫn tới Phụ lục H, bảng 61–65 ở trang 91–95. Đã đối chiếu 177 đích nội bộ, 45 địa chỉ nguồn và bố cục bìa, bảng phân công với bản trước. [Hồ sơ ngày 27/12](../evidence/TEST-02/issue-83-final/README.md) cập nhật bản web từ 601c237 lên bf99eeb. Trên EC2, 74/74 tệp khớp và mã yêu cầu của một phản hồi 401 qua HTTPS trùng với nhật ký A09. Bộ tích hợp với dữ liệu tạm trên EC2 ghi 40 mục đạt sau lọc. Kiểm thử bổ sung tại c5c0053 trên Windows ghi 28 mục đạt, đối chiếu đơn và kho sau từng lần từ chối. Không cộng hai bộ.

ALB nội bộ chuyển tiếp 4/4 yêu cầu với một máy đích. Thay mã chấp nhận rồi khôi phục cho chuỗi Healthy → Unhealthy → Healthy. Đã dọn ALB, listener, nhóm đích và nhóm bảo mật thử. Tuyến công khai vẫn qua Nginx, 5/5 yêu cầu sau dọn trả 200. Chưa thử dự phòng nhiều đích. Ổ gốc máy web còn 779 MiB ở lần kiểm tra 23:00. Telegram Desktop có đủ ba tin phát lại từ dữ liệu thử, tách khỏi phép thử HTTPS và thay đổi nhóm bảo mật ngày 26/12. Chưa có đối chứng cổng mới từ ngoài AWS tới cả hai kênh, ảnh Burp riêng cho bốn mục chuyển tiếp hay xác nhận thực hành của nhóm. Phiên Web24 24 giờ trước đây vẫn thuộc a9d7e71.

**26/12/2026 · Refs #87, Related to #83, #85, #86.** [Word](../Bao-cao_PBL4.docx) và [PDF](../Bao-cao_PBL4.pdf) có 90 trang, 171 đích điều hướng khớp. Phụ lục G trang 81–90 và [nhật ký đợt 2](../evidence/TEST-02/issue-87/round2/README.md) đối chiếu hai đợt HTTPS 200 → 503 → 200 trên EC2 đo. Telegram Desktop ghi nhận đủ bốn tin. Đến API mất 65,661 và 96,012 giây ở đợt A, 65,667 và 95,659 giây ở [đợt B](../evidence/TEST-02/issue-87/round2/receiver/README.md). Trang 82 ghi khoảng tới giao diện kèm giả thiết về đồng hồ và giới hạn lần đọc. Bảng 60 tách riêng 14 mục. Đã phục hồi 296 tệp ngoài máy và đối chiếu 290 mốc cũ. Bản nhánh bổ sung ID bền qua gửi lại và sửa lỗi snapshot trùng giờ. Chưa thay phần mềm đang chạy trên EC2. Hai đợt đổi nguồn quản trị có hồ sơ trong AWS-03 và AWS-04. Ngày 26/12, [đợt 3](../evidence/TEST-02/issue-87/round3/README.md) đã chạy chuỗi cho phép → chặn → phục hồi bằng SG trên cùng EC2 thử, có phân loại OPEN → FILTERED → OPEN, năm cặp audit và bốn mục Telegram khớp mã sự kiện, gồm một tin lưu mốc. Chưa có bằng chứng nhận trên Discord. Bản trích CloudTrail ghi nhận các thay đổi. Sau dọn cấu hình chỉ còn luật SSH. Cả 48 tác vụ hoàn thành với mã 1. Trong 336 quan sát có 84 OPEN và 252 FILTERED. Bảng 55a và 59a đối chiếu tin nhắn và trung vị tính từ hai mẫu giữa. Bảng 59b đối chiếu [bốn phiên EC2](../evidence/TEST-02/issue-87/round3/multi-host/ec2-resources.txt) với bốn nhóm theo thời gian. Tổng CPU cả phiên là 6,217 giây. RAM 167,4 MiB là mẫu toàn máy lúc 07:10 sau khi đo. Chưa có CPU/RAM từng tác vụ, số kết nối đồng thời thực tế, timeout hay ba cấu hình nhiều máy đề xuất. Ngày 26/12, [AWS Systems Manager](../evidence/TEST-02/issue-87/round2/release.txt) xác nhận HEAD 601c237, 70/70 tệp khớp. Phiên HTTPS ẩn danh lúc 04:31:22 đạt. Lab giới hạn một tác vụ đã tái hiện 200 → 503 → 200 ba lần. Bản ngày 24/12 dưới đây là lịch sử.

**Tài liệu ôn ngày 27/12 · Refs #88, Related to #83.** [Bản đọc trên GitHub](../docs/bao-ve/README.md) và [PDF 19 trang](../docs/bao-ve/On-bao-ve.pdf) tra theo [báo cáo 95 trang](https://github.com/LVTIT/PBL4-517/blob/e0ae0bda0acc6e61f3060db0e4ab1c0709470d51/Bao-cao_PBL4.pdf). Trang 1–7 gồm phiếu nói, hai vòng hỏi chéo và lịch tập chung. Trang 8–15 có bài tập về nguyên nhân, biện pháp bảo vệ và kiểm tra dữ liệu theo hai đợt góp ý. Trang 16–19 cập nhật ALB nội bộ, A09 trên EC2 và phân biệt phát lại Telegram với phép thử HTTPS. Thành viên cần tự trình bày và xác nhận chéo. Tài liệu không thay cho buổi tập.

**24/12/2026 · Kiểm chứng bổ sung, Refs #87.** Bản Word và PDF có 80 trang, 159 đích điều hướng khớp, 26 hình và 52 bảng. Bảng 43 trang 69 đối chiếu bảy mảng với issue, PR và commit. Chỉ ghi phần việc có minh chứng. Phụ lục F.8–F.9 và [nhật ký](../evidence/TEST-02/issue-87/kiem-chung-24-12/README.md) ghi ba lần dừng tiến trình ghi, ảnh FAT12 thiếu chỗ, hai định dạng thông báo qua HTTP cục bộ, độ trễ tới cửa sổ thử và 74/74 tệp dựng lại khớp. Phiên #45 chưa rõ SHA lúc chạy. Chưa đo trọn tuyến AWS tới Telegram hay Discord thật. Lưu bản sao 30 ngày là đề xuất.

**24/12/2026 · Bản ghép từ tài liệu nhóm cung cấp, Refs #87, Related to #83.**
[Word](../Bao-cao_PBL4.docx) và [PDF](../Bao-cao_PBL4.pdf) ở bản PR #94 có 78 trang.
Bản này thay thế bản 70 trang bên dưới. Mở bằng Word ở chế độ thường, xuất
PDF và kiểm tra 157 đích điều hướng. Phụ lục E ở trang 70–71. Phụ lục F
ở trang 72–78 giữ các minh họa và câu hỏi từ bản ngày 21/12, bổ sung đối
chứng từ #85, #86 và [mẫu B11-87-T3](../evidence/TEST-02/issue-87/B11-87-T3.md).
Thời gian từ lúc có dữ liệu giả đến khi thấy tin trong Telegram Desktop
là 1.084–1.357 ms. Chưa đo từ lúc xảy ra sự cố thật trên AWS. Xem
[đối chiếu chín ghi chú](../evidence/TEST-02/issue-87/report-review.md).
Phần việc ngoài Git chưa được xác nhận nên không tính vào bảng phân công.
Chưa ghi nhận phê duyệt của nhóm cho bản ghép.

**24/12/2026 · Rà soát PR #94, Refs #87, Related to #83.** Theo xác nhận
của trưởng nhóm, giảng viên đã đồng ý tên “Xây dựng hệ thống giám sát thay đổi
bề mặt mạng và cảnh báo trạng thái dịch vụ trên AWS”. [Word](../Bao-cao_PBL4.docx)
và [PDF](../Bao-cao_PBL4.pdf) đã cập nhật bìa, phạm vi và phụ lục. Microsoft
Word mở bình thường trên máy của Thương. Đối chiếu 70 trang, 148 đích điều
hướng, 21 mục ở Phụ lục E và 290 dòng CSV với JSON của #86. Bảng 43 chỉ
ghi đóng góp có minh chứng. Chưa xác nhận phần việc ngoài Git hay đọc chéo
thay thành viên khác. Không gán SHA bản dựng cho phiên chạy local thiếu log
định danh. Hai mẫu Telegram chỉ xác định được độ trễ tới API. Chưa có thời
hạn lưu dài hạn theo ngày. Giữ riêng [hồ sơ A10](../evidence/TEST-02/issue-87/local-20261221/README.md)
và [biên bản Web24](../evidence/TEST-02/issue-86/B12.md).

**24/12/2026 · Refs #87.** Báo cáo ghép theo phản hồi của Thương ở PR #94
đã có DOCX và PDF 70 trang, xuất từ bản mở lại bình thường trong Microsoft
Word. Giữ đủ 21 mục đối chiếu, cập nhật B11/B12 theo #86 và dẫn
[hồ sơ hai bản dựng local A10](../evidence/TEST-02/issue-87/local-20261221/README.md).
Tên đề tài, phần đóng góp ngoài Git và kiểm tra Word trên máy thứ hai
còn chờ người phụ trách xác nhận.

**24/12/2026, 00:30 UTC+7 · Refs #86.** [Web24 đã đủ 24 giờ](../evidence/TEST-02/issue-86/B12.md).
Đã kiểm tra 288 mốc chính và 2 mốc bổ sung với journal, audit và bản sao riêng.
Relay xử lý 290 mốc. [B11](../evidence/TEST-02/issue-86/B11.md) có hai lần
API Telegram xác nhận thử nghiệm, chưa đo được độ trễ đến thiết bị.
[Word cập nhật](../evidence/TEST-02/issue-86/Thuong-86.docx) chờ ghép và rà chéo.

**23/12/2026, 15:30 UTC+7 · Refs #86.** [Kiểm tra reboot riêng máy đo](../evidence/TEST-02/issue-86/reboot.md)
đạt. Cả hai timer tự khởi động. Lượt 183 tự chạy, không lỡ mốc hoặc khởi
tạo lại baseline. Đã đối chiếu journal và hai bản sao, chưa đủ 24 giờ.

**23/12/2026, 15:15 UTC+7 · Refs #86, #44, #45.** [180/180 mốc](../evidence/TEST-02/issue-86/snapshot-180.json)
khớp journal, không có lỗi đo. Chưa đủ 24 giờ.
[Lab cô lập](../evidence/TEST-02/issue-86/lab.md) đã đối chiếu 33 lượt,
gồm 24 lượt đo chi phí Nmap và Python. Thay đổi khả năng kết nối TCP
được nhận ra 5/5 lần, trong đó hai lần do chính sách mạng.
[Kiểm chứng web 601c237](../evidence/TEST-02/issue-86/web-release.md)
gồm phiên ẩn danh qua HTTPS trên AWS và 17/17 kết quả tích hợp trên
Windows. [Bản Word sáu trang](../evidence/TEST-02/issue-86/Thuong-86.docx).

**23/12/2026, 15:04 UTC+7 · Refs #86.** Đã đọc lại bản sao tạm ngoài Git
và đối chiếu 177 tệp mốc với 177 dòng audit. [Thử Telegram trên Windows](../evidence/TEST-02/issue-86/B11.md)
ghi nhận API xác nhận sau 1.701 ms kể từ khi gửi. Mẫu này dùng dữ liệu
giả, không xác nhận độ trễ của một sự cố EC2.

**23/12/2026, 14:55 UTC+7 · Refs #86, #42, #45.** [Biên bản và số liệu](../evidence/TEST-02/issue-86/README.md)
đối chiếu 176/176 lượt đến hạn với journal, máy đo vẫn dùng a9d7e716.
Relay Telegram riêng đã xử lý 176 lượt. Web dùng 601c237, đã tắt cờ demo
quyền đơn hàng và kiểm tra lại backend theo phê duyệt lúc 14:53.
Hai PR #90, #91 đã merge. Chưa đủ 24 giờ, chưa reboot máy đo, chưa đo
độ trễ sự cố hay kiểm chứng hai kênh thực. [Việc nhóm và điều kiện còn mở](../evidence/TEST-02/handoff.md).
Các bản ghi bên dưới phản ánh thời điểm ghi nhận riêng.

**23/12/2026 · Sau rà soát #85, PR #91.** `f5d9aa4` sửa trạng thái Telegram,
phục hồi khi đo tập con, chuẩn hóa tên, lỗi báo cáo và audit muộn, reset có tin
chờ và từ chối quét đồng thời trong vòng polling. Windows 106 đạt + 1 bỏ qua;
[Linux 107/107](https://github.com/LVTIT/PBL4-517/actions/runs/51152179026/job/157975319897).
[Word và bảng kiểm chứng mới](../evidence/MON-01/issue-85/README.md).
Xem [PR #91](https://github.com/LVTIT/PBL4-517/pull/91) để kiểm tra CI của bản
bàn giao và review. Gói EC2 #86 dùng phiên bản riêng.

**23/12/2026 — Mốc trước rà soát (Refs #85, Related to #83, #86, #87).**
Nhánh `feature/85-scanner-reliability`, commit mã nguồn
[`a72b18d`](https://github.com/LVTIT/PBL4-517/commit/a72b18dfd26ad9c5244829ef1d47470a3ea6fe1f)
trên `main` `7f18f0b`. Đã triển khai A2 (bỏ xếp hạng/điểm tổng hợp, giữ mức
tra cứu theo cổng), A4 (tách quan sát/xác nhận theo cổng, `stale` ≥3 lượt hoặc
≥24 giờ, `not_measured`), A5 (phân giải IPv4 tập trung, fail-closed DNS/đa bản
ghi/ngoài allowlist/đổi danh tính, `--reset-baseline`), A6/B14 (state atomic +
`.bak`, khóa single-writer, `--restore-backup`, audit intent/committed/failed,
snapshot 10 bản kèm `snapshot_path`/`pruned_snapshots`), A7 (outbox
at-least-once theo kênh, `event_id`, backoff, ghi rõ nguy cơ trùng), A8 (rate
limit 3/60 giây mỗi `(chat,user)`, single-flight, chỉ IPv4 literal, che token).
Cục bộ Windows 11, Python 3.13.7, Nmap 7.993: `compileall` đạt;
`python -m unittest discover -s scanner/tests -v` chạy **100 ca: 99 đạt, 1 bỏ
qua** (`test_systemd_units`, yêu cầu Linux). Bộ mới gồm 66 ca cũ + 6 ca Web24 +
28 ca `test_issue85.py`; không dùng lại số 72/72 của mốc cũ. [Minh chứng và Word
bàn giao #87](../evidence/MON-01/issue-85/README.md). CI Linux trên PR #91
([run 51143042928](https://github.com/LVTIT/PBL4-517/actions/runs/51143042928))
đạt 6/6; job scanner báo 100/100 trên Ubuntu 24.04.5, Python 3.12.16, Nmap 7.94.
Review người khác chưa có nên chưa đủ điều kiện đóng #85. Gói đo 24 giờ `a9d7e716`
của #86 được giữ nguyên, không gộp số liệu.

**23/12/2026 · Vận hành 24 giờ (Refs #86, Related to #35, #83).**
Đã bật [dịch vụ cảnh báo Telegram riêng](../scanner/systemd/WEB24.md#5-cảnh-báo-telegram-độc-lập)
trên máy đo. Xác nhận nhận tin lúc 00:51 và một lượt timer không gửi lại
cùng mốc. Chưa kiểm chứng sự cố thật, độ trễ nhận tin hay Discord trong đợt này.
EC2 ARM64 riêng chạy gói `a9d7e716`. [Đã xác nhận hai lượt đầu](../evidence/MON-01/web24/README.md)
lúc 00:20 và 00:25 giờ Việt Nam. TCP 443 OPEN, HTTPS health ok cả hai lần.
Giữ nguyên phiên bản đang đo, [xuất báo cáo](../scanner/systemd/WEB24.md)
sau 00:30 ngày 24/12. Còn chờ đủ 24 giờ và kiểm chứng reboot.
Tiêu chí máy ngoài AWS của #35 vẫn mở.

**A09:2021 · Nhật ký đăng nhập (Refs #44).** Backend ghi lỗi xác thực ở mức `info` và lần đầu vượt ngưỡng ở mức `warn`. [Biên bản local](../evidence/OWASP-05/README.md) đối chiếu mã yêu cầu với log. Hai bản build và 41 kiểm tra backend đạt trong lượt kiểm chứng được ghi ngày 19/12/2026. Kiểm thử tích hợp bổ sung đối chiếu mã yêu cầu trên tuyến đăng nhập thật. [CI tại f629ff9](https://github.com/LVTIT/PBL4-517/actions/runs/50655827072) đạt 6/6. Xem [PR #82](https://github.com/LVTIT/PBL4-517/pull/82) để kiểm tra CI và review của revision mới nhất.

**Theo dõi giai đoạn 2 (Related to #83).** [Bảng đối chiếu A07 và A09 ngày 28/12](../evidence/TEST-02/ec2-20261228/README.md) ghi nhận 401 ở mức `info` và 429 ở mức `warn` trên EC2. Lượt 16:17 chỉ khớp giờ và trạng thái với nhật ký. Hai lượt trước có đủ mã yêu cầu. A09 chưa gửi cảnh báo tập trung. [Minh chứng Discord và Telegram](../evidence/MON-01/website-demo-20261128/README.md) thuộc scanner A05 trên máy local.

**Giai đoạn 1 · KEVILO local (Refs #44, #68)**

[Phiếu nghiệm thu nhóm](../evidence/TEST-02/burp-local/README.md) ghi tiêu chí đối chiếu từng mục và dẫn đến ảnh bổ sung của giai đoạn 2. Nhóm chưa xác nhận nghiệm thu.

Đã đối chiếu tài liệu phòng thủ của bốn ca web với báo cáo hiện có. [Biên bản](../docs/burp/audit.md) phân biệt minh chứng Burp, trình duyệt và kiểm thử tự động. [Kịch bản thuyết trình](../docs/burp/presentation.md) tách kết quả cục bộ khỏi buổi demo EC2.

- [ ] Nghiệm thu nhóm · Ghi nhận xác nhận của nhóm sau buổi trình bày và các điểm còn tồn tại, nếu có.

**Giai đoạn 2 · Bốn ảnh Burp đã nhận từ buổi demo EC2 ngày 28/12**

Các mục dưới đây chỉ ghi nhận ảnh đã đối chiếu. Đánh giá của nhóm được ghi riêng trên phiếu nghiệm thu.

- [x] IDOR · [Sửa đơn của khách khác trả 403](../evidence/TEST-02/ec2-20261228/A01/A01-04-patch-403.png).
- [x] IDOR · [Hủy đơn của khách khác trả 403](../evidence/TEST-02/ec2-20261228/A01/A01-05-cancel-403.png).
- [x] SQL Injection · [Biến thể UNION cho danh sách rỗng](../evidence/TEST-02/ec2-20261228/A03/SQLi/A03-SQLi-04-union-0.png).
- [x] Stored XSS · [HTTP 201 khi lưu đánh giá](../evidence/TEST-02/ec2-20261228/A03/XSS/A03-XSS-03-post-201.png), [giao diện hiển thị nguyên văn](../evidence/TEST-02/ec2-20261228/A03/XSS/A03-XSS-04-render-literal.png).

**2026-12-19 — SQLi lab search giữ `imageKey` cho thẻ sản phẩm (Refs #44, Related to #37): implemented / locally verified.** Nhánh raw SQL của `listProductsWithRawSql()` trong `website/backend/src/services/product-service.ts` bổ sung cột `"imageKey"` vào câu `SELECT` để kết quả tìm kiếm ở lab giữ đúng trường ảnh như nhánh Prisma secure; trước đó thẻ sản phẩm rơi về icon danh mục khi bật `VULN_SQLI_ENABLED=true`. Kiểm tra local: `npx tsc --noEmit -p tsconfig.json` PASS; khi bật cờ lab, tìm “Tai nghe” trả sản phẩm có `imageKey: "studio-lite-headphone"`, payload SQLi `' OR '1' = '1` vẫn trả 13 dòng lab; sau khi tắt cờ, payload trả `data: []` và tìm hợp lệ vẫn giữ `imageKey`. Không đổi schema, API contract hay secure baseline; không có thay đổi AWS/deployment. Các cờ lab đã trả về `false`; hosted CI và human review được theo dõi trên PR.

**2026-11-30 — Hướng dẫn Burp Community cho nhóm (Refs #44, #68).** [Bài thực hành có sáu ảnh giao diện thật](../docs/burp/README.md) hướng dẫn từng thành viên đọc HTTP history, gửi lại GET danh mục bằng Repeater và so sánh response bằng Comparer. Đã xác minh các thao tác trên KEVILO local secure. [Kịch bản trình chiếu](../docs/burp/presentation.md) dùng kết quả hồi quy đã ghi cho phần đối chiếu bốn lab. Nghiệm thu trình diễn và review PR #76 đang chờ.

**2026-11-28 — Demo scanner bằng website KEVILO local (Refs #35).** Nmap quét
Express `3000/tcp`, Vite `5173/tcp` và PostgreSQL `55432/tcp`. Hai kênh xác
nhận tin lập mốc và chỉ ghi `5173/tcp` ở mục cổng mới mỗi lần bật Vite. Lượt
giữ nguyên im lặng. [Bằng chứng](../evidence/MON-01/website-demo-20261128/README.md).

**2026-11-28 — Giao diện báo cáo quét cổng (Refs #35).** HTML dùng toàn bộ bề rộng
khả dụng trên desktop. Bảng phân biệt kết quả TCP và thay đổi so với mốc đã
lưu. Hướng dẫn, mã sự kiện và chi tiết cổng mở hiển thị trực tiếp. Điểm tham
khảo giữ nguyên giá trị. 66 kiểm thử scanner/ChatOps pass. Chrome kiểm tra sáu
trạng thái trên sáu kích thước, bốn bản in A4 và bản HTML tải lại từ Telegram.
[Bằng chứng](../evidence/MON-01/report-wide-20261128/README.md).

**2026-11-27 — Báo cáo scanner và phản hồi Telegram (Refs #35, Related to #36 và #43).**
Scanner dùng chung sự kiện thay đổi cho audit, HTML, Markdown và hai kênh cảnh báo.
Báo cáo nêu cổng mới và cổng vừa đóng. Telegram xác nhận thao tác Báo cáo và
báo tên file khi chỉ gửi được một phần. 65 kiểm thử scanner/ChatOps pass trên Windows.
Demo localhost dùng Nmap thật và đối chiếu được mã sự kiện giữa HTML, audit,
Discord và Telegram. Chrome kiểm tra sáu trạng thái ở 1440, 390 và 320 px.
Bản in giữ trạng thái cổng. [Bằng chứng local](../evidence/MON-01/report-refresh-20261127/README.md).

**2026-11-27 — Nmap external monitoring (Refs #35, related to #36 and #43).**
Implemented Nmap TCP Connect as the scanner's single measurement engine and
removed the Python TCP port loop and its worker option. CLI, timer and Telegram
`/scan` share the same scanner. Baseline, reports and alert retry use the existing
flow. Local Windows tests verified the initial scan, silent steady state, a new
lower-numbered port, preserved state after failure and a fresh ChatOps process
using the same baseline. Discord and Telegram each confirmed the initial and
new-port alerts from the authorized local run. The scanner suite passed 61/61
on Windows and Ubuntu 24.04 in a container, where static systemd unit
verification also passed. Ubuntu VM reboot and EC2 acceptance remain pending.
[Local evidence](../evidence/MON-01/local-nmap-20261127/README.md)
and [scanner setup](../scanner/README.md).

**2026-11-26 — Burp Community local (Refs #44, #68).** Đã bổ sung [hướng dẫn đọc HTTP và bốn bài học](../docs/burp/README.md). Đã chạy secure trên PostgreSQL local, kiểm tra danh mục và DOM review trong Chromium. [Biên bản và phạm vi kiểm chứng](../docs/burp/audit.md) phân biệt kết quả mới với ma trận vulnerable/secure lịch sử. PR #75 được merge tại `1444cb9`; mục ngày 10/11 bên dưới ghi trạng thái tại thời điểm đó.

**2026-11-10 demo evidence and probe layout (#68, Related to #44):
implemented / offline verified; committed `afc896d`, PR #75 open.** `.\demo
<scenario>` now prints a bounded `observed` section for what the vulnerability
actually exposed or changed,
plus `controls` and `limits`; it still prints the numbered request/status trace,
fixture run/order/product/review identifiers and report paths. IDOR read shows
only the disclosed order (not stock); IDOR update/cancel show address/status and
stock impact; SQLi shows row count and disclosed product names/IDs; XSS shows the
stored review, `labUnsafeReviewHtml`, `<img>` count and marker; auth shows the
12-result status chain and first 429. The engine is split into
`scripts/attacker/demo.py` (dispatcher), `scripts/attacker/core.py` (shared HTTP,
login/CSRF/cookie, trace, fixture, redaction), `scripts/attacker/probes/{idor,sqli,auth,release}.py`
and `scripts/attacker/xss.mjs` for Chromium. `scripts/demo/cli.py` renders through
`scripts/demo/report.py` and writes both `.local/reports/security/<scenario>.json`
and `.md`. Positional `phase` syntax and environment-derived phase inference are
removed; ordinary runs use `--observe`, and `--expect vulnerable|secure` remains
only for CI/automation. Non-loopback targets redact `observed` unless
`--show-evidence` is explicitly allowed. Password, cookie, CSRF token and session
values are never printed. Existing `exploit_*.py` remain 5-line compatibility
wrappers. Offline checks: demo **9/9**, attacker Python **16/16**, mocked XSS
**5/5**, `py_compile`, `node --check` and both `--help` commands PASS. Hosted CI
run [42807230570](https://github.com/LVTIT/PBL4-517/actions/runs/42807230570)
passed all six checks on `afc896d`. No live service/probe, env/DB mutation, EC2
deployment or human review is claimed; the earlier #68 entries below retain their
historical CLI behavior.

**2026-11-10 operator feedback: concise demo CLI (#68, Related to #44):
implemented / offline verified; uncommitted.** Default `.\demo <scenario>` now
asks only target/request inputs and streams numbered request/status/error traces
as responses arrive; terminal lessons, patch explanations and password printing
were removed. Default probes observe actual behavior without inferring an expected
phase from env. Optional legacy `secure`/`vulnerable` and `--expect` still assert
expectations for regression and do not change backend flags. Ordinary reports use
`<scenario>.json` with `completed`; expectation runs retain `<scenario>-<expect>.json`
and `passed`. Python/XSS JSON stdout contracts and explicit-expect behavior are
preserved; trace uses stderr. Manual now explains terminal commands, optional
expectations, repeated identical before/after commands and exit/report semantics.
Demo tests **7/7**, attacker Python **11/11**, mocked XSS module tests **4/4** PASS;
XSS syntax and launcher help PASS. [Verification and limits](../evidence/DEVTOOLS-01/manual-guide-20261110/README.md#operator-feedback-follow-up).
No live service/probe, env/DB mutation, chat send, AWS change, new build/integration,
commit/PR, latest-head hosted CI or human review is claimed. The earlier guide
entry below records the previous CLI behavior before this explicit user correction.

**2026-11-10 detailed operator-run demo guide (#68, Related to #44):
documentation/source audit and offline checks complete; uncommitted.**
[MANUAL.md](../scripts/demo/MANUAL.md) now maps the current working-tree symbols,
terminal prompts, requests/bodies, controls, browser observations and secure code
for IDOR read/update/cancel, SQLi, stored XSS, auth and TCP exposure. It documents
manual env/restart ownership, order reset, fresh auth counters, separate CLI/browser
sessions, actual SQL interpolation, report overwrite/exit behavior and dev metadata
limits. CLI explanation now names `handleUpdateOrderDetails` correctly and no
longer describes address updates as an atomic transaction; XSS/auth observation
instructions were clarified. Website README supplies the missing canonical local
setup anchor and manual startup path. Existing demo 5/5 and attacker 8/8 offline
tests PASS; 59 internal links/anchors checked, launcher help and scoped diff checks
PASS. [Verification and limits](../evidence/DEVTOOLS-01/manual-guide-20261110/README.md).
No runtime startup/restart, env/DB mutation, live probe, chat send or AWS action in
this task. Full runtime walkthrough, fresh-clone acceptance, hosted latest-head CI,
commit/PR and required human review remain separate/pending.

**2026-11-10 ChatOps copy, buttons and demo walkthrough (#68): implemented /
locally verified with real Telegram + Discord receipts; uncommitted; not
deployed.** Alert and ChatOps text was reduced to concise Vietnamese: no
all-caps banners, horizontal rules or decorative emoji; severity is shown as
`[CRITICAL]`/`[HIGH]`/`[MEDIUM]`; the "Không suy ra…" safety wording is kept.
`/scan` now parses `Cổng đang mở (N): [...]` correctly (previous stray
"3): [...]"), treats exit 1 with only pending deliveries as a completed scan
instead of uncertain ports, and reports the last `[-]` scanner error instead of
dumping raw stdout. Discord webhook execution now adds
`with_components=true&wait=true` while preserving `thread_id`, so link buttons
are no longer silently dropped; payloads disable mentions and no longer override
the webhook avatar. Bot startup validates the token with `getMe` and exits
clearly on HTTP 409 instead of looping. Real sends used the existing local
`.env`: Telegram buttons Ping, Baseline, Help, Report and the scan actions
responded; `.\demo idor --non-interactive` returned `EXPLOIT_CONFIRMED` against
the running local backend. Suite results: scanner 55/55, demo 5/5, attacker 8/8,
dev 5/5 PASS. No AWS/deployment change, no commit/PR and no human review;
latest-hosted CI and issue closure remain pending. The earlier #68 entries
below retain their dated scope.

**2026-11-09 scanner, ChatOps and report UX polish (#68): implemented /
locally verified on `feature/68-simple-local-demo`, uncommitted; not deployed.**
Scanner HTML reports now show an explicit event/status banner and a
limitations section; a scan with `timeout/filtered` ports can no longer render
as "no open ports / safe", and a failed scan (DNS, state/lock, configuration)
writes a dedicated error page over `latest.html`/`latest.md` unless
`--no-alert` is set. Telegram ChatOps adds `/report` (sends `latest.html` and
`latest.md` as documents), `/status` with risk grade/open/uncertain/pending
counts, a shared action keyboard, `/menu`/`/start`, and clearer validation,
delivery and missing-report errors; Discord embeds now include uncertain ports
and posture. Pending-alert payloads validate `uncertain_ports`. Scanner suite
now 46/46 PASS (31 existing + 15 focused report/error/ChatOps/document tests);
attacker, dev and demo suites also PASS. No real chat, DNS or AWS call was
used; hosted CI, fresh-clone verification, commit/PR and human review remain
pending. The existing #68 entry below retains the earlier consolidation scope.

**2026-11-09 local demo consolidation (#68): IN PROGRESS on
`feature/68-simple-local-demo`, uncommitted; not deployed.** User approved short
commands and one shared synthetic local database, then requested stopping agent
services and learning manual operation. Earlier local setup copied legacy website
tables to `kevilo_local_lab` and compared table contents before switching config;
legacy sources/private backup retained. Initial launcher checks for IDOR
read/update/cancel, SQLi, XSS and auth observed vulnerable/secure outcomes locally.
These preliminary checks do not establish final automated acceptance or fresh-clone
readiness. At the handoff the agent stopped managed web/database services and
verified ports 3000/5173/8080/55432 no longer listening; subsequent manual runtime
belongs to the user. [Detailed manual tutorial](../scripts/demo/MANUAL.md) now
documents login, browser actions, before/after controls, source defenses and probe
limitations. Documentation links checked; no runtime started for this tutorial.
Remaining consolidation, documentation, fresh-source verification, latest-head CI,
commit/PR and human review are pending. Existing entries below retain their dated
historical scope; no merge, issue completion, AWS acceptance or team understanding
is inferred.

**2026-11-04 ALB integration design (#34 / PR #60): Proposed; integrated with
main `359acee`, awaiting latest-head CI and human review.**
[docs/aws/alb-design.md](../docs/aws/alb-design.md) documents the current
direct-to-EC2 topology, the proposed Internet -> ALB -> Nginx -> Express flow, and
the constraints that decide whether the change is safe: ALB requires at least
two subnets in different Availability Zones; the target group must point at Nginx
port 80 because the backend binds loopback; ACM public certificates need a DNS
name and the EC2 IP certificate does not identify the ALB endpoint; `X-Forwarded-Proto` must be
forwarded instead of overwritten or the `Secure` session cookie will break login;
the real client IP needs `real_ip` with the ALB subnets; and the 80 -> 443
redirect has to move to the ALB listener. Security Group rules, listener, target
group, health check, ALB attributes, cost structure and a proposed rollout plan
are included. The current network/EIP/renewal baseline comes from the dated
#33/#14 evidence: region `ap-southeast-1`, EIP `52.221.157.206`, and renewal
timer/deploy-hook dry-run verification on 2026-11-03. A newer certificate alone
does not prove automatic renewal. Domain/DNS ownership, budget and target date
remain decisions for the team; a second eligible ALB subnet/AZ still needs
verification. Conflict resolution preserves the existing main status entries.
No ALB deployment or human acceptance is inferred; delivery/CI status is tracked
on [PR #60](https://github.com/LVTIT/PBL4-517/pull/60).

**2026-11-03 23:56 Asia/Bangkok AWS-04 live window (#33 / PR #71): external
observations recorded; Issue OPEN.** User authorized live network tests and
started EC2; Console confirms Running with the expected instance/EIP/private IP.
From admin public IP `171.225.185.44`, TCP 22/80/443 reachable 2/2; HTTP 308 to
HTTPS, trusted IP certificate, frontend and `/api/health` 200/database connected.
3000/5432/8080 time out 2/2; consistent with SG denial, not proven CLOSED or
proof of host binding. Non-admin SSH negative control and current host
binding/profile remain unverified. `/api/version` 404 and frontend release path
returns HTML, so exact deployed revision is unknown; no current-main deployment
claim. [Sanitized live results](../evidence/AWS-04/live-20261103/README.md),
[updated coverage matrix](../evidence/AWS-04/live-test-plan.md). No agent AWS
mutation, SSH login, deploy, lab listener or alert. User explicitly deferred
the non-admin SSH test to later. Hosted CI/latest-head review
remain tracked on PR #71; no issue closure or human acceptance inferred.

**Earlier 2026-11-03 AWS-04 (#33) control-plane snapshot: review complete;
live tests were DEFERRED at that time.** Read-only AWS Console audit confirms the expected EC2
is **Stopped**, EIP `52.221.157.206` → primary ENI/private `172.31.11.224`, default
VPC `172.31.0.0/16`, subnet `172.31.0.0/20` in `ap-southeast-1c`, implicit main
route table with active IGW default route and matching VPC attachment. Actual
SG: SSH `171.225.185.44/32`, public 80/443, no ingress permission covering
3000/5432/8080; all-IPv4 egress. Default NACL: rule 100 IPv4 allow-all then `*`
deny, inbound and outbound. No IPv6 CIDR/route/address/rule observed. After the
user's manual SSH-source update, read-only follow-up after 16:40 UTC confirms
the new `/32` matches this workstation's public IP and the old source is absent;
original source warning resolved. Broad egress/default ACL are INFO. No agent
AWS mutation, EC2 start, SSH, scan, deploy, resource creation or alert.
[Sanitized evidence/verification](../evidence/AWS-04/README.md),
[network architecture](../docs/aws/network-control-plane.md),
[deferred live matrix](../evidence/AWS-04/live-test-plan.md). Hosted CI and human
review are tracked on the delivery PR; no team understanding, runtime acceptance,
issue completion or ALB deployment inferred.

**2026-11-03 data error re-audit (#63 / PR #64): implemented / locally verified;
final-head hosted CI and human review tracked on PR, not deployed.** Integrated
main `b0bedc71` with merge `16333eb`, resolving order-service admin conflict by
retaining #65's state/claim/restock logic and changing only error catches.
Machine comparison confirms #61/#65 service equality after import/catch
normalization; latest-main API suite remains identical. Controllers reject
malformed product/order UUIDs with 400. Only contextual Product P2025/P2003 and
known unique P2002 map to 404/409; broad format/check/relation/unknown failures
stay 503. Registration keeps pre-check and re-reads email after P2002 to prove
EMAIL_EXISTS; PostgreSQL lock test proves the stale-precheck uniqueness path.
All AppErrors pass through by identity. Independent controls A/B/C fail for
blanket 503, swallowed AppError and unsafe unknown->400 respectively; compiled
files restored byte-for-byte. Final local mapper 26/26, API 40/40, lifecycle 9/9,
config 2/2 and E2E 58/58 PASS; builds/installs/audits PASS, zero vulnerabilities.
Required backend-integration now explicitly executes mapper unit tests and the
new HTTP suite. Exact final head, five hosted checks and readiness are recorded
on [PR #64](https://github.com/LVTIT/PBL4-517/pull/64).
[Audit/commands/controls/limits](../evidence/BUG-63/audit-20261103/README.md),
[implementer teach-back](../evidence/BUG-63/teach-back.md). No schema, dependency,
middleware, lab flag, frontend or AWS change; no human acceptance or merge inferred.

**Historical 2026-11-01 data error implementation (#63), on base 43bebb1; superseded mapping and test counts, not final acceptance.**
Services ended every path with `catch { throw databaseUnavailable(); }`, so all
Prisma failures became `503 DATABASE_UNAVAILABLE`. A malformed UUID, a missing
record and a delete blocked by an order all told the client the service was down
and invited a retry that could never succeed. A shared `translatePrismaError()`
now maps `P2007`/`P2023` to `400 INVALID_ID`, `P2025` and friends to `404 NOT_FOUND`,
`P2003` to `409 CONFLICT`, `P2002` to `409` (and `409 EMAIL_EXISTS` on the raced
registration path), `P2000`/`P2004` to `400 INVALID_INPUT`, and leaves genuine
infrastructure failures and unknown codes at `503` so real outages are not masked.
Product routes also reject a non-UUID id before touching the database. The new
HTTP subtest fails on the old code (17/19) and passes on the new code (19/19); the
unit mapping test is 3/3, API integration 19/19 and security lifecycle 9/9 PASS.
No schema, migration, lab flag, `.env` or AWS change.
[Reproduction, code table and limits](../evidence/BUG-63/README.md).

**2026-11-03 admin order state/inventory audit (#65 / PR #66): implemented / locally
verified; human review pending, not deployed.** Merged latest main `96ece57` into
`feature/65-admin-status-inventory` without rewriting history. Only status wiki
content conflicted; `createOrder` and `cancelOrder` remain identical to main's
#61 implementation. Admin uses explicit forward transitions, terminal DELIVERED /
CANCELLED and a conditional source-state claim before restoring stock in the same
transaction. Independent PostgreSQL 16.15 regression covers 20 invalid edges with
no row mutations, both cancel source states, duplicate quantities, all forward
edges, missing order, rollback and phantom replay. Three rounds each of admin/admin
and customer/admin overlap at real SQL row locks: one winner, CANCELLED, stock
10 -> 8 -> 10. Independent compiled-service controls A/B/C fail for missing restore,
missing guards and missing claim; final compiled output restored byte-for-byte.
Local API 29/29, lifecycle 9/9, browser 58/58, config 2/2, installs/builds/audits and
policy tests PASS. The initial new browser-test selector was corrected before the
58/58 final run. Exact final head and hosted CI evidence are maintained on
[PR #66](https://github.com/LVTIT/PBL4-517/pull/66); readiness requires five checks
on that head with latest main included. No #63 mapping, schema/migration, lab flag,
.env, dependency or AWS change. [Commands, controls and limits](../evidence/BUG-65/audit-20261103/README.md).

**2026-11-03 existing EIP HTTPS repair (Refs #14): verified; READY TO STOP EC2
for the owner, with EC2 left running.** Instance
`i-0ccfb2772f854e78b` serves `https://52.221.157.206/` with a matching Let's
Encrypt IP certificate (`pbl4-517-eip`), using existing Snap Certbot 5.9.0.
External HTTP-01, staging dry-run, one production issuance, trusted HTTPS/health,
Nginx validation/reload and unfiltered renewal dry-run with deploy hook PASS.
Nginx/backend remain active/enabled, backend PID unchanged, API/DB loopback-only,
and `.env` checksum unchanged. Old certificates retained; obsolete old-IP renewal
configs archived privately. User's fresh incognito homepage screenshot has no
red certificate warning; the owner confirmed its products list displayed
normally. DevTools on normal Chrome verified a trusted certificate and TLS 1.3,
but recorded prior permission to run content with certificate errors. After
browser-session troubleshooting, the owner explicitly confirmed normal Chrome
was safe too. Documentation PR #70 / latest CI and required human review are
tracked separately from operational readiness; no review or merge is inferred.
No application redeploy, database mutation, AWS resource/network change or EC2
stop/reboot. [Evidence and limits](../evidence/WEB-04/eip-20261103/README.md),
[current TLS/renewal/rollback runbook](../docs/aws/ec2-eip-https.md).

**2026-11-03 inventory audit (#61 / PR #62): implemented / locally verified;
human review pending, not deployed.** Source atomic stock/cancel claims from
`d8c3fa3` retained after audit. The original sequential cancel test and combined
negative-control claim did not prove the double-cancel race. Four independent
regressions (`cda5a62`) now observe overlapping SQL writes with real PostgreSQL
row-lock barriers: checkout, three fresh concurrent-cancel rounds, duplicate
quantities/pricing/OrderItems and rollback after the first product was claimed.
Independent old-create-only control fails with 503; old-cancel-only control fails
with two successes and stock=12. The other fixed function passes in each control;
fixed source restored before final API 22/22 and security lifecycle 9/9 PASS.
Both builds/audits, config 2/2 and browser 54/54 PASS locally; exact commands,
remaining check results and final hosted CI are linked in the
[audit evidence](../evidence/BUG-61/README.md). Existing main rejected duplicate
IDs as INVALID_PRODUCT; valid duplicate support now guards the aggregated total.
No schema, migration, `.env`, lab architecture, admin transition (#65), global
error mapping (#63) or AWS changes. Issue stays open; no merge or human
understanding/demo acceptance inferred. [Teach-back](../evidence/BUG-61/teach-back.md).

**2026-10-26 one-EC2 demo tooling (#44): Implemented / locally verified; not deployed.**
On `feature/44-ec2-lab-demo`, runtime NODE_ENV is separated from an explicit
acknowledged lab profile; default production profile still refuses all lab flags.
Compiled fixture creation/reset uses a dedicated synthetic lab database. Portable
Windows HTTP probes and real-browser XSS probes verify controls and distinguish
inconclusive failures from defense. Build metadata, frontend remote hash checks
and local artifact verification support exact-release deployment checks.
Both builds/audits, real API (18), lifecycle (9), UI (54), scanner (27), demo
classification (8) and policy (5) checks passed locally. Additional latest-revision
CI is tracked on the delivery PR; no human acceptance is inferred.
[Evidence and limits](../evidence/TEST-02/ec2-lab-tools-20261026/README.md),
[EC2/Windows demo runbook](../scripts/attacker/README.md),
[updated decision](DECISIONS.md). AWS, real receipts and human review remain pending.

**2026-10-26 PR #57 integration (#43):** Updated
`feature/43-monitoring-safety` with `main` at `5a7abb7` after PR #56 was
squash-merged. Resolved nine conflicts while retaining #57's alert recovery,
strict audit/state validation, ChatOps chat/sender/IPv4 boundaries and honest
port-reporting behavior. Runtime source remains identical to `f30f01e`;
the #56 documentation/evidence corrections are retained. Current verification
and remaining acceptance are recorded in
[integration evidence](../evidence/MON-03/pr57-integration-20261026/README.md).
Latest hosted CI and required human review are tracked on
[PR #57](https://github.com/LVTIT/PBL4-517/pull/57).

Monitoring local regression originally passed 27 scanner/ChatOps checks, builds,
audits, real PostgreSQL API/security lifecycle and browser tests on `82abdff`;
[historical verification](../evidence/MON-03/local-20261026/README.md).
The [delivery plan](DELIVERY_PLAN.md) separates local implementation from the
next operational work: external Ubuntu VM scheduling/reboot and current real
dual-channel receipts (#35/#36/#43), AWS/deployment/network verification
(#16/#17/#33), A05 hardening/log correlation (#41/#42), then combined evidence and
human handoff (#44/#45/#46). No VM reboot, live chat receipt, deployment or AWS
acceptance is inferred from local tests. Issue #43 remains open.

**2026-10-26 PR #56 integration:** Updated `feature/44-local-security-regression`
with `main` at `3af7f9f` after PR #55 was squash-merged. Resolved eight conflicts
without changing the previously tested #56 application/scanner source; the #55
pre-squash baseline `8625681` has the same tree as `3af7f9f`. Current verification,
issue closure audit and remaining human/VM/AWS gates are recorded in
[integration evidence](../evidence/TEST-02/pr56-integration-20261026/README.md).
[PR #56](https://github.com/LVTIT/PBL4-517/pull/56) was merged on 2026-10-26 as
`5a7abb7`; all five [main CI jobs](https://github.com/LVTIT/PBL4-517/actions/runs/40293698090)
PASS. The related issues still require their own DoD/review acceptance; merge is
not issue completion.

**2026-10-25 local security integration (#44):** SQLi from `59b75f3` adapted to
KEVILO without dropping catalog/image fields. IDOR read/update/cancel, SQLi,
persisted review XSS and bounded login-guessing have vulnerable/secure local
controls; production rejects every lab flag. Real browser checkout persists phone
and address to PostgreSQL. Scanner adds uncertain/recovery observations, atomic
state/single writer, per-channel durable retry and rotating audit; scheduler is a
template pending Ubuntu VM install/reboot. [Matrix and verified results](../evidence/TEST-02/local-20261025/README.md).
Delivery: [PR #56](https://github.com/LVTIT/PBL4-517/pull/56) on `feature/44-local-security-regression`; parent baseline fixes from [PR #55](https://github.com/LVTIT/PBL4-517/pull/55) were merged on 2026-10-26 as `3af7f9f` (all five main CI jobs PASS). Hosted CI status for #56 is tracked on its latest revision.
No AWS changes, real-channel alert sends, issue closure or human acceptance were
performed in that verification. #33/#35/#36/#41/#42/#43 AWS/VM evidence remains pending. Historical deployment
paragraphs below describe earlier revisions, not today's availability.

**2026-10-25 local baseline (#51):** dependency audits zero vulnerabilities; both builds, fresh PostgreSQL 16 migration/seed, 16 API subtests and 54 Playwright runs PASS. Removed API mock fallback; confirmation storage bound to authenticated owner and cleared across login/logout. AWS not rechecked; human review/hosted CI and broader lab regression tracked separately. [Evidence](../evidence/UI-01/local-baseline-20261025/README.md).

**Latest #51 deployment — 2026-10-19 16:37 Asia/Saigon:** Application
`601c237` is active at `https://13.251.128.130/`. Added an optional recipient phone field
to checkout for signed-in customers and guests, separate from the shipping
address. The create-order API accepts customer phone input and stores it in the
existing `Order.customerPhone` column; guest payload compatibility is preserved.
`npm ci` and both builds PASS; 48/48 Playwright cases PASS on desktop/mobile
(including 8 focused checkout-phone cases);
all 16 API integration subtests PASS against an isolated local PostgreSQL cluster,
including phone persistence, invalid input, omitted phone, guest checkout and IDOR
protection. A real browser checkout through the API saved phone/address in
PostgreSQL and displayed the phone in order detail; desktop/mobile screenshots
were visually checked. No database schema, `.env` or attacker-script changes.
Transitive-only lockfile patches: backend `proxy-addr` 2.0.8, `ip-address` 10.7.4,
`fast-uri` 3.1.8; frontend `source-map-js` 1.2.2. Main dependency versions are
unchanged; local and Linux builds/audits pass with zero vulnerabilities. All five
application CI checks pass on `601c237`. Backend active/enabled, HTTPS frontend
and health 200, database connected. Public guest and customer-view UI checks
show the phone field on desktop/mobile (customer view mocks auth only; no live
account/order mutations). Existing `.env` and `VULN_IDOR_ENABLED=true` were
preserved under the owner's explicit IDOR demo instruction; this is a lab-mode
deployment, not live secure-baseline acceptance. Protected `production`
environment configured as reviewed; manual activation only, automatic CD still
disabled. [Deployment evidence, limits and rollback](../evidence/UI-01/ec2-checkout-phone-20261019/README.md).
[PR #55](https://github.com/LVTIT/PBL4-517/pull/55) was merged on 2026-10-26;
full deployed real-data acceptance is not established by that merge. API contract:
[website README](../website/README.md#api-endpoints).

**Last updated:** 2026-11-10 (Asia/Saigon; ChatOps copy/buttons and demo walkthrough verified locally with authorized real Telegram/Discord sends, no new AWS availability claim)

**Latest #15 check:** Human-approved reboot completed at 15:15–15:17 Asia/Bangkok. Boot ID changed, backend automatically started without manual intervention, backend/Nginx/PostgreSQL active/enabled, IP unchanged, Express/PostgreSQL loopback-only. External HTTPS frontend/health/products all 200. [Reboot/autostart evidence](../evidence/LINUX-02/07-reboot.txt), [external check](../evidence/LINUX-02/08-post-reboot-https.txt). Lifecycle and journal also PASS; PR #48 now records human review and is merged, all five PR checks PASS, and #15 is CLOSED.

**Current phase:** Local-first security integration is implemented and verified; hosted CI and required human review are tracked on the integration PR. EC2/Ubuntu VM/network acceptance remains pending. Historical completed issue evidence below is preserved.

**Completed:**

- [#24 — IDOR local lab](https://github.com/LVTIT/PBL4-517/issues/24): **CLOSED / completed 2026-10-02.** Local vulnerable 200 → secure 403 evidence, update/cancel coverage and 16/16 tests in [OWASP-01](../evidence/OWASP-01/README.md). PR #30 records human review; all five checks PASS on `40c7cd8`. Secure Baseline remains default.

- [#10 — Scanner](https://github.com/LVTIT/PBL4-517/issues/10): **CLOSED / completed 2026-10-02.** PR #31 records human review and passed all five checks on `a00b9b0`; external EC2 evidence verifies open ports 22/80. **Implemented / Verified dual alerts.** Đã hoàn thiện prototype scanner đa luồng (ThreadPoolExecutor), cơ chế lưu Baseline và phát hiện cổng mới mở thêm (`scanner_state.json`), tích hợp module `alerts/notifier.py` gửi cảnh báo đồng thời về Discord Webhook (kênh `# scanner`) và Telegram Group Bot (`PBL4-517 Alerts`). Đã kiểm chứng thực nghiệm thành công cả 3 sự kiện (`INITIAL_SCAN`, `NEW_PORT_DETECTED`, `PORT_CLOSED`).
- [#15 - Run Website as a Linux Service](https://github.com/LVTIT/PBL4-517/issues/15): **CLOSED / completed 2026-10-02; lifecycle and reboot-autostart verified.** Human installed the approved unit on 2026-10-02 after the earlier tool-policy block. Exact unit hash, root:root 0644, env 0600 ubuntu:ubuntu and unit syntax PASS; stop/start/restart/status/journal PASS. Stopped backend exits 0 with port 3000 absent, frontend 200 and health 502; start/restart restore health/database connection. Separately approved reboot changed boot ID; backend automatically started, no manual service start needed, Nginx/PostgreSQL active. Final active/enabled service, zero priority err-or-higher backend journal entries in observed test windows, Express/PostgreSQL loopback-only, external HTTPS root/health/products 200. EC2 source remains clean at `e0f783b`, IP unchanged. PR #48 records completed human review and merged delivery; all five checks PASS on `b4358b5`; no crash-recovery or full application regression claim. [Evidence and pending work](../evidence/LINUX-02/README.md).
- [Issue #14 - Deploy Website to EC2](https://github.com/LVTIT/PBL4-517/issues/14): **CLOSED / completed on GitHub 2026-09-27**, confirmed live; [PR #32](https://github.com/LVTIT/PBL4-517/pull/32) merged as `70253f9`. Deployed SHA `e0f783b619def8c7123ec417239e32866ff72ee7`; Linux builds, migrations, HTTPS and approved customer/cart/order checks passed in a temporary backend session. Backend then stopped; persistent service remains #15. [Historical evidence/limitations](../evidence/WEB-04/README.md), [deployment/rollback](../docs/aws/ec2-deployment-review.md). Closure does not establish continuous availability or reboot verification.

- [Issue #12 — Configure EC2 Web Environment](https://github.com/LVTIT/PBL4-517/issues/12): **Implemented / verified ngày 2026-09-21; EC2 READY cho #14.** Ubuntu sau nâng cấp/reboot là 24.04.5 LTS, kernel 7.0.0-1012-aws; APT không còn package chờ nâng cấp. Git 2.43.0, Node.js v24.21.0, npm 11.19.0, PostgreSQL 16.15 (cluster 16/main active, query local PASS, chỉ listen 127.0.0.1:5432), Nginx 1.24.0 active/enabled và HTTP local/public 200. Thư mục `/var/www/pbl4-517` rỗng, `ubuntu:ubuntu`, 0755, kiểm tra ghi file PASS. Người dùng xác nhận toàn bộ SG rules: SSH `171.225.185.22/32`, HTTP/443 public; chưa có TLS, không public 3000/5432/8080. Agent đối chiếu metadata/listeners và scan từ Windows: 22/80 OPEN, 3000/5432/8080 FILTERED; không có quyền đọc SG qua API. [Tài liệu canonical](../docs/aws/ec2-web-environment.md), [evidence thật và giới hạn](../evidence/AWS-03/README.md); trạng thái merge/đóng issue xem liên kết GitHub. Chưa deploy source/app database/systemd backend; RAM khoảng 909 MiB, không swap, chưa kiểm chứng build website.
- [Issue #6 — Launch EC2 Linux](https://github.com/LVTIT/PBL4-517/issues/6): **Completed / CLOSED ngày 2026-09-21.** Human review đã hoàn thành; [PR #25](https://github.com/LVTIT/PBL4-517/pull/25) đã merge cùng evidence (commit `8a66a88`). EC2 Ubuntu 24.04.4 LTS tại Singapore: Running và cả ba status checks PASS, SSH PASS, Nginx active/enabled PASS, port 80 PASS, HTTP local và Browser Public IP PASS. External scanner từ Windows: 22/80 OPEN, 3000/5432 FILTERED; SG giới hạn SSH theo một IP `/32`. Rule 443 được giữ, HTTPS chưa triển khai. [Evidence gốc](../evidence/AWS-02/README.md) được giữ nguyên; trạng thái hiện tại và giới hạn kiểm chứng ở [tài liệu AWS](../docs/aws/ec2-launch.md). Không còn blocker thuộc Issue #6; chưa deploy website.
- [Issue #7 — Web technology stack selected](https://github.com/LVTIT/PBL4-517/issues/7): đã chốt và CLOSED; hồ sơ ở commit `e1cc09c`.
- [Issue #8 — Website skeleton](https://github.com/LVTIT/PBL4-517/issues/8): **CLOSED / completed 2026-10-02.** Skeleton source in `main` (commit `01a3da3`); current main CI PASS. User confirmed another member cloned and ran the website successfully. Original Tasks/DoD checked on GitHub.
- **Nâng cấp tính năng e-commerce phục vụ bề mặt kiểm thử OWASP (2026-09-18):**
  - **Auth mở rộng:** Đăng ký tài khoản mới (`POST /api/auth/register` với rate limiter, check trùng email, hash mật khẩu), xem và cập nhật họ tên (`PUT /api/auth/profile`), đổi mật khẩu có kiểm tra mật khẩu cũ (`PUT /api/auth/password`).
  - **Tìm kiếm & Chi tiết sản phẩm:** Tìm kiếm theo từ khóa `search` và lọc theo `category` (`GET /api/products?search=...&category=...`), xem chi tiết sản phẩm (`GET /api/products/:id`).
  - **Đánh giá sản phẩm (Reviews):** Viết đánh giá 1–5 sao và bình luận (`POST /api/products/:id/reviews`), xem danh sách đánh giá từ khách hàng.
  - **Giỏ hàng & Đơn hàng:** Lưu trữ giỏ hàng client (`CartContext`), tạo đơn hàng với xác thực tồn kho và tính tổng tiền phía server chống gian lận giá (`POST /api/orders`), xem lịch sử đơn hàng (`GET /api/orders`), xem chi tiết đơn hàng (`GET /api/orders/:id`) có cơ chế kiểm tra quyền sở hữu chống **IDOR**.
  - **Bảng điều khiển Quản trị (Admin Panel):** Quản lý kho hàng (thêm mới, xóa sản phẩm) và quản lý danh sách đơn hàng theo bảng transition trong [website README](../website/README.md#api-endpoints). Phân quyền chặt chẽ qua middleware `requireAdmin`.
  - **Tối ưu phân quyền (RBAC) & Đặt hàng Khách vãng lai (Guest Checkout) (2026-09-18):**
    - **Tách bạch vai trò Admin & Khách hàng:** Quản trị viên (`ADMIN`) chỉ thực hiện các tác vụ quản trị, không thể tham gia mua hàng/đặt đơn (`403 ADMIN_CANNOT_ORDER`) và không được tự viết review sản phẩm (`403 ADMIN_CANNOT_REVIEW`). Ẩn giỏ hàng trên thanh điều hướng đối với tài khoản Admin.
    - **Đặt hàng cho Khách vãng lai (Guest):** Cho phép đặt hàng mà không bắt buộc tạo tài khoản (`POST /api/orders` hỗ trợ `guestInfo: { name, email, phone }`), vẫn được bảo vệ CSRF và session đầy đủ.
    - **Cô lập giỏ hàng & Fix rò rỉ session (Cart Session Isolation):** Giỏ hàng được lưu theo namespace (`pbl517_cart_user_<id>` hoặc `pbl517_cart_guest`). Khi đăng xuất, giỏ hàng trong bộ nhớ và localStorage được xóa sạch hoàn toàn để bảo mật phiên dùng chung máy; khi đăng nhập, giỏ hàng khách được tự động hợp nhất vào tài khoản người dùng.
    - **Sửa giao diện giỏ hàng:** Điều chỉnh CSS `.cart-item-details` dạng flex-column, ngăn chặn việc tên sản phẩm và đơn giá bị dính liền chữ trên cùng một dòng.
  - **Chuẩn hóa kịch bản khai thác OWASP A01 (IDOR) & Attacker Script (2026-09-18):**
    - Viết script tấn công tự động [`scripts/attacker/exploit_idor.py`](../scripts/attacker/exploit_idor.py) kiểm thử khai thác IDOR và đánh giá mã phản hồi HTTP 200 vs 403.
    - Tích hợp cờ môi trường `VULN_IDOR_ENABLED` (mặc định `false` trên baseline) giúp demo chuyển đổi trạng thái "Chưa bịt lỗi" $\leftrightarrow$ "Đã bịt lỗi" tức thì mà không cần can thiệp sửa code thủ công.
  - **Hoàn tất toàn diện kịch bản OWASP A01 (IDOR), Giao diện Demo & Bộ Bằng chứng Thực nghiệm (2026-09-22):**
    - Mở rộng kịch bản IDOR đầy đủ 3 thao tác: Đọc trộm (`GET /api/orders/:id`), Sửa địa chỉ nhận hàng (`PATCH /api/orders/:id`), và Hủy đơn hàng có hoàn tồn kho (`POST /api/orders/:id/cancel`).
    - Triển khai kỹ thuật **Phòng thủ chuyên sâu (Database-level Scoping)** thống nhất trong [`order-service.ts`](../website/backend/src/services/order-service.ts) cho cả 3 thao tác: Ép điều kiện sở hữu `id + userId` ngay tại tầng truy vấn Database khi ở Secure Baseline (`VULN_IDOR_ENABLED=false`), triệt tiêu hoàn toàn nguy cơ rò rỉ dữ liệu nhạy cảm (PII) lên RAM Node.js.
    - Phát triển giao diện Web trực quan: Trang chi tiết đơn hàng [`OrderDetailPage.tsx`](../website/frontend/src/pages/OrderDetailPage.tsx) hiển thị cảnh báo đỏ **403 FORBIDDEN** khi bị truy cập trái phép hoặc banner cảnh báo rò rỉ khi bật cờ lab; nâng cấp [`OrdersPage.tsx`](../website/frontend/src/pages/OrdersPage.tsx) với nút Xem chi tiết và nút Hủy đơn nhanh cho đơn hàng `PENDING`.
    - Bộ công cụ khai thác hoàn chỉnh trong [`scripts/attacker/`](../scripts/attacker/): [`exploit_idor.py`](../scripts/attacker/exploit_idor.py), [`exploit_idor_update.py`](../scripts/attacker/exploit_idor_update.py), [`exploit_idor_cancel.py`](../scripts/attacker/exploit_idor_cancel.py).
    - Thu thập đầy đủ 7 file log bằng chứng thực nghiệm thực tế tại [`evidence/OWASP-01/`](../evidence/OWASP-01/) bao phủ cả 2 chiều (Vulnerable 200 OK vs Secure Defense 403 Forbidden) và kết quả kiểm thử tự động.
    - Bộ kiểm thử tự động [`tests/api.integration.test.mjs`](../website/backend/tests/api.integration.test.mjs) đạt 16/16 test PASS; cả Frontend (`npm run build`) và Backend (`npm run build`) biên dịch 100% không lỗi.
  - **Database & Prisma:** Migration `20260918000000_expand_ecommerce` và `20260918140000_guest_checkout` (hỗ trợ `userId String?`, lưu `customerName`, `customerEmail`, `customerPhone` cho đơn hàng khách vãng lai). Cập nhật `seed.ts` với tài khoản Admin demo (`admin@example.com` / `AdminOnly517!`).
  - **Kiểm thử & Build:** Đã bổ sung bộ kiểm thử tự động, 16/16 backend integration tests chạy thành công (`npm run test:integration`); cả frontend (`npm run build`) và backend (`npm run build`) biên dịch 100% không lỗi.

**In progress:**

- [#51 — Nâng cấp toàn diện UI/UX KEVILO Store theo phong cách công nghệ premium](https://github.com/LVTIT/PBL4-517/issues/51): **Implemented / locally verified.**
  - **Deployment 22:58 Asia/Bangkok:** Human-authorized deployment of `524c878` (exact [CI 5/5 PASS](https://github.com/LVTIT/PBL4-517/actions/runs/37121814826)) from previous `9f75879`. Linux worktree build, private backup, frontend/backend/dependency switch and service restart PASS; backend active/enabled, HTTPS/database healthy, build hashes match and `.env` unchanged. Public Home/Catalog display 2 columns at 320/375/390/414px; populated cart fits 320/390px; catalog returns 10 products. Four axe scans have zero violations with incomplete results requiring manual review. [Deployment/browser evidence and rollback](../evidence/UI-01/ec2-ui-update-20261003/README.md). No schema/data change, real checkout or PR merge; remaining F14/DoD still pending.
  - **Cải tiến source theo Audit Plan 2026-10-03 (F01–F13, chưa hoàn tất mọi DoD):**
    - *F01 (Ảnh sản phẩm Studio AI):* Thay 3 ảnh sai lệch nghiêm trọng (`usb-c-hub`, `laptop-stand`, `leather-desk-mat`) bằng ảnh studio AI tỷ lệ 1:1, nền trung tính `#F1F4F8`, ánh sáng định hướng, dung lượng nhẹ (11–19 KB WebP). Cập nhật hồ sơ prompt trong `IMAGE_PROVENANCE.md`.
    - *F02 (Ẩn Deployment Verification Item mặc định):* Backend (`listProducts`, `getProductById`) và frontend lọc item kiểm chứng khỏi catalog mặc định. Cờ `includeVerification=true` vẫn truy cập được từ API public, chưa phải cơ chế cô lập theo quyền admin. Test tích hợp đã PASS trên hosted CI sau sửa fixture tại `e07b554`; xem bằng chứng CI bên dưới.
    - *F03 (Khắc phục tràn ngang giỏ hàng mobile):* Tái cấu trúc layout giỏ hàng dạng 2 khối (thông tin sản phẩm + điều khiển/xóa); test với dữ liệu fixture PASS ở 320px và 390px.
    - *F04 (Touch Target theo mục tiêu dự án ≥44px):* Tăng vùng chạm các điều khiển giỏ hàng, bộ lọc và CTA được sửa; chưa kiểm toán mọi nút của toàn website. Mục tiêu 44×44px của dự án không đồng nghĩa mọi yêu cầu WCAG 2.2 đã được xác minh.
    - *F05 (Bẫy tiêu điểm Drawer & Dialog):* Thêm focus trap (Tab/Shift+Tab) trong mobile navigation drawer và `ConfirmDialog`; tự động focus phần tử đầu tiên khi mở và hoàn trả focus chính xác về nút mở khi đóng/Escape.
    - *F06 (Add-to-cart & Quản lý bão hòa tồn kho):* `addToCart` trả về `AddToCartResult`, vô hiệu hóa nút chuyển thành "Đã đạt tối đa" khi số lượng trong giỏ đạt trần tồn kho, hiển thị toast cảnh báo loại `warning`.
    - *F07 & F08 (Debounce Reset & Ngữ nghĩa bộ lọc):* Hủy timeout debounce khi bấm "Đặt lại bộ lọc" hoặc unmount; chuyển category tabs sang `role="group"` với `aria-pressed`, thêm vùng thông báo live `aria-live="polite"` cho số lượng kết quả.
    - *F09 (Điều hướng lỗi Form & ARIA):* Gắn `aria-invalid`, `aria-describedby` và tự động focus ô nhập bị lỗi (`confirmPassword`, `email`, `password`) trên `RegisterPage` và `LoginPage`.
    - *F10 (Lưu trạng thái xác nhận đơn hàng):* Lưu `createdOrder` vào `sessionStorage` để không mất khi refresh; thêm nút sao chép mã đơn và in phiếu xác nhận (`window.print()`).
    - *F11 (Phân tách mã nguồn Route-level Code Splitting):* Áp dụng `React.lazy` và `Suspense` cho các trang quản trị/lịch sử đơn hàng/hồ sơ (`AdminPage`, `OrdersPage`, `OrderDetailPage`, `ProfilePage`, `RegisterPage`); build tạo các chunk riêng. Chưa đo lại LCP mobile để kết luận hiệu năng đạt DoD.
    - *F12 (Khả năng phục hồi lỗi & Điều hướng 404):* Bổ sung nút "Thử lại" khi API featured products lỗi; trang chi tiết sản phẩm 404 xử lý dứt khoát kèm liên kết quay lại danh mục.
    - *F13 (Grid Catalog 2 cột trên điện thoại):* Triển khai hiển thị 2 cột trên toàn bộ màn hình 320px–767px (`repeat(2, minmax(0, 1fr))`), thu gọn card padding, ẩn mô tả dài và căn chỉnh CTA 44px dạng khối đứng.
  - **Kiểm thử tự động & Trợ năng:**
    - Nâng cấp bộ test Playwright E2E đạt **40/40 tests PASS** trên cả desktop-chrome (1440px) và mobile-chrome (Pixel 7 / 390px):
      - 8 test case trợ năng (10 lượt quét Axe) trên Home, Catalog, Cart trống, Login, Register: 0 violation ở các trạng thái đã quét; chưa phải chứng nhận WCAG toàn website.
      - 10 lượt kiểm tra responsive không tràn ngang tại 5 breakpoint (320, 390, 768, 1024, 1440px).
      - Kiểm thử bẫy tiêu điểm và khôi phục focus drawer mobile.
      - Kiểm thử lưới catalog 2 cột và giỏ hàng không tràn ngang tại 320px và 390px.
      - Kiểm thử đồng bộ bộ lọc URL, hủy debounce khi đặt lại bộ lọc, và toast giới hạn tồn kho.
    - Cả Frontend (`vite build`) và Backend (`prisma generate && tsc`) biên dịch 100% không lỗi.
    - Nhánh làm việc: `feature/51-kevilo-ui`; đã chuyển đầy đủ commit từ `feature/51-kevilo-ux-audit` và bỏ nhánh cũ theo yêu cầu người dùng. PR #52/#53 đã đóng, chưa merge.
    - **Sửa CI 2026-10-03:** Run `37119945132` của `c729667` đạt 4/5 jobs; `backend-integration` lỗi vì fixture ID không phải UUID. Đã sửa fixture dùng `randomUUID()` và cung cấp `updatedAt` bắt buộc trong INSERT SQL; giữ nguyên schema và các assertion. [Run 37121601251](https://github.com/LVTIT/PBL4-517/actions/runs/37121601251) kiểm tra `e07b554` PASS cả 5 jobs, API 17/17 và UI 40/40. [Bằng chứng CI và phạm vi](../evidence/UI-01/ci-fix-20261003.md); commit cập nhật tài liệu sau đó cần đối chiếu CI riêng trên latest revision.
    - [Bằng chứng bàn giao local và giới hạn](../evidence/UI-01/public-audit-20261003/commit-verification.md): audit frontend 0 vulnerabilities; backend có 2 moderate, 0 high/critical, PASS ngưỡng `--audit-level=high`. Bản `524c878` đã deploy theo bằng chứng ở trên; human review toàn bộ Issue còn chờ.
  - **F14 — Planned:** Chưa nghiệm thu catalog đã kiểm duyệt với API/PostgreSQL thật từ đầu đến cuối. UI tests vẫn dùng mock và Vite dev/preview vẫn có fallback dữ liệu khi backend mất kết nối. Chưa hoàn tất mọi DoD F01–F13 (kiểm duyệt toàn bộ ảnh, nền drawer inert, xác nhận đơn qua đổi tài khoản, đo lại hiệu năng và các trạng thái/breakpoint còn thiếu). [Plan và audit gốc](../docs/ui/kevilo-public-audit-20261003.md).
  - **Nhận diện thương hiệu KEVILO (Phase B0):** Wordmark `KEVILO`, biểu tượng `K` hình học SVG, tagline "Nâng chuẩn góc làm việc.", favicon SVG chuẩn, module cấu hình thương hiệu tập trung `brand.ts`. Đã loại bỏ chuỗi thương hiệu cũ `517 Store` khỏi toàn bộ UI người dùng sở hữu nhưng vẫn bảo toàn mã định danh hệ thống (`PBL4-517`, `pbl517_cart_*`, `pbl517.sid`).
  - **Hệ thống thiết kế & Typography:** Token CSS chuẩn hóa (nền `#F6F7F9`, card `#FFFFFF`, chữ `#111827`, phụ `#526071`, CTA `#1D4ED8`), font **Be Vietnam Pro** (OFL 1.1) tự host 12 file WOFF2, bộ icon SVG đồng bộ (thay emoji điều hướng), đáp ứng chuẩn tương phản và kích thước vùng bấm tối thiểu 44×44px.
  - **Bộ ảnh studio chuyên nghiệp:** 10 ảnh sản phẩm studio AI và 1 ảnh hero WebP tối ưu (toàn bộ ≤66KB, đạt mục tiêu hiệu năng ≤180KB và ≤350KB), lưu hồ sơ nguồn gốc trong `IMAGE_PROVENANCE.md`.
  - **Prisma Schema & Catalog Importer:** Migration SQL bổ sung cột nullable `imageKey` cho bảng `Product`, script importer độc lập `npm run catalog:import` (mặc định dry-run, `-- --apply` để thực thi ghi mà không ghi đè tồn kho hay tạo trùng tài khoản).
  - **Tối ưu hóa các luồng giao diện:**
    - *Home:* Hero góc làm việc, 5 danh mục trực quan, hiển thị tối đa 4 sản phẩm còn hàng từ API, giới thiệu triết lý và footer ghi chú demo.
    - *Catalog & Tìm kiếm:* Lọc danh mục, tìm kiếm có debounce 300ms, đồng bộ hai chiều query URL (`search`, `category`, `sort`), sắp xếp theo giá.
    - *Chi tiết sản phẩm:* Breadcrumb, layout 2 cột desktop, điều khiển số lượng, hiển thị "Chưa có đánh giá" chính xác khi 0 review (đã sửa hàm tính điểm).
    - *Giỏ hàng & Đặt hàng:* Media thumbnail, cô lập giỏ hàng theo phiên, địa chỉ giao hàng ban đầu để trống, thông báo rõ ràng cho khách vãng lai và chặn submit lặp.
    - *Tài khoản & Đơn hàng:* Form-first mobile, hiện/ẩn mật khẩu, chờ auth trước khi khởi tạo form hồ sơ, hiển thị trạng thái tiếng Việt, hộp thoại xác nhận hủy đơn `ConfirmDialog`.
    - *Bảng điều khiển Admin:* Selector khóa ảnh studio có preview, chuyển trạng thái đơn hàng có pending per-order, danh sách hiển thị dạng bảng desktop và card mobile, xử lý lỗi tải rõ ràng với nút "Thử lại".
  - **Kiểm thử tự động & Trợ năng:**
    - Cài đặt `@playwright/test` và `@axe-core/playwright` ở `devDependencies`.
    - Kết quả lịch sử trước lượt bàn giao audit: 28/28 tests PASS trên desktop 1440px và mobile 390px bao gồm kiểm toán WCAG 2.2 AA (0 lỗi critical/serious), kiểm tra không tràn ngang tại 5 mốc breakpoint (320, 390, 768, 1024, 1440px), và khả năng phục hồi lỗi mạng API.
    - Tích hợp vào job `backend-integration` trong `ci.yml` và script `backend-integration.sh`.
    - Kết quả lịch sử: cả frontend và backend build PASS, audit 0 vulnerabilities ở revision đã kiểm tra trước đó; kết quả mới nhất ghi trong bằng chứng bàn giao ở trên.

- [#49 — Project-local UI UX Pro Max](https://github.com/LVTIT/PBL4-517/issues/49): **CLOSED / completed; PR #50 merged**, confirmed on GitHub 2026-10-26. Pinned upstream `09170ee` in `.agents/skills/ui-ux-pro-max`, repository paths and plain-CSS stack constraints added. Data validation, 39 upstream core tests and design-system/UX/React smoke checks PASS. [Usage and provenance](../.agents/skills/ui-ux-pro-max/INSTALLATION.md), [evidence](../evidence/DEVTOOLS-01/README.md).

- [#28 — GitHub CI/process](https://github.com/LVTIT/PBL4-517/issues/28): **CLOSED / completed; [PR #29](https://github.com/LVTIT/PBL4-517/pull/29) merged**, confirmed on GitHub 2026-10-26; the issue records human review and delivery as complete. [Historical run](https://github.com/LVTIT/PBL4-517/actions/runs/35713164678) PASS cả 5 checks; PostgreSQL 16.15 thật, 3 migration, seed, health, integration 16/16 PASS; audit cả hai project 0 vulnerabilities. PR template, policy/evidence governance và [CI/CD docs](../docs/devops/ci-cd.md) đã được triển khai. [Evidence và giới hạn](../evidence/DEVOPS-01/README.md) ghi rõ SHA. Branch protection/rulesets vẫn chưa bật theo API audit 2026-10-26; [đề xuất settings](../docs/devops/github-branch-protection.md) cần human review trước áp dụng. Automatic CD chưa bật.

**Next:**

- Tiếp tục các backlog đã giao:
  - [#11](https://github.com/LVTIT/PBL4-517/issues/11): Architecture v0.1.
  - [#16](https://github.com/LVTIT/PBL4-517/issues/16): verify deployment; [#17](https://github.com/LVTIT/PBL4-517/issues/17): tài liệu/evidence triển khai.
  - Các lab OWASP tiếp theo dùng môi trường được kiểm soát theo [SECURITY_PLAN.md](SECURITY_PLAN.md); IDOR #24 đã hoàn thành.

**Important constraints:**

- `main` luôn giữ vững **Secure Baseline** (mã nguồn chuẩn mực, fix đầy đủ các lỗ hổng Injection, XSS, CSRF, IDOR, Broken Authentication).
- Lab cố tình làm yếu hệ thống chỉ chạy trong profile/môi trường dữ liệu giả được kiểm soát theo quyết định 2026-10-26; mặc định mọi cờ false. Mọi sửa code vẫn qua feature branch, PR và human review; không phát triển trực tiếp trên `main`.
