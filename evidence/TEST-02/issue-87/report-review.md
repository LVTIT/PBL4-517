# Đối chiếu bản Word ngày 21/12 và PR #94

Refs #87 · Related to #83 · [Word](../../../Bao-cao_PBL4.docx) · [PDF](../../../Bao-cao_PBL4.pdf)

Nhóm cung cấp tệp `Báo-Cáo-PBL4.docx` có mã Git blob
`c773e31abccbda184cd52d76c904d95c3079f9df`. Bản gốc lưu riêng.
Tài liệu ghép giữ bìa, đầu và chân trang, phần lý thuyết, đặc tả và sơ đồ
phù hợp từ bản này. Nội dung cập nhật dựa trên bản Toàn bàn giao tại
`8e1f798` và lần rà `da3d7d8`. Các minh họa lịch sử chọn lọc nằm ở Phụ lục F.
Không dùng hình cũ thay kết quả đo mới. Bảng dưới lưu cả những câu hỏi
chưa đủ căn cứ, sau khi bỏ nhận xét biên tập khỏi bản nộp.

| Ghi chú gốc | Xử lý và giới hạn |
|---|---|
| 42 · Tác nhân tạo đơn | Hình 3 trang 25 nối trực tiếp khách với UC-03. Không vẽ kế thừa. Đoạn dưới hình giải thích luồng riêng của thành viên TN-04 ở bảng 27. |
| 112 · Ảnh đang tải | Không dùng ảnh này làm chứng cứ triển khai. Hình 14 và Phụ lục F ghi phạm vi local. Kiểm chứng [EC2](../issue-86/web-release.md) tách riêng. |
| 124 · SHA hai bản dựng | [Log và manifest](local-20261221/README.md) ghi e2bd50f, đối chiếu 36/36 và 38/38 trên máy dựng. f629ff9 là mã tham chiếu. Chưa tra được commit local trên GitHub. |
| 130 · Health và tồn kho | Bảng 27 là ghi nhận lịch sử. Không có đủ log nối lượt chạy với bản dựng. Bảng 39 dùng kết quả BUG-61/65 độc lập, không gán cho cùng lần chạy. |
| 137 · Hai báo cáo EC2 | Bảng 49 giữ số liệu từ tài liệu ngày 21/12. Chưa có đầy đủ HTML và log cùng thời điểm. Bảng 28 dùng [B12](../issue-86/B12.md) của ngày 23–24/12. |
| 142 · Mã sự kiện thứ hai | Chỉ nêu sự kiện chính. Chưa xác nhận được mã thứ hai từ nhật ký lịch sử. |
| 144 · Kết quả CI | Đối chiếu các lần chạy theo phiên bản ở bảng 26 và nguồn [36], [38], [39] của báo cáo. Không đếm ca được định nghĩa thành ca đã chạy. Không suy ra kết quả middleware độc lập 1/1 từ bộ tích hợp. |
| 148 · Nhật ký A09 | Tách [hồ sơ A09](../../OWASP-05/) khỏi lần minh họa ngày 21/12. Chưa có log đã lọc gắn cùng phiên bản cho lần đó. |
| 151 · Tin nhắn bot | Tách biên nhận cũ, [T1 và T2](../issue-86/B11.md) và [T3](B11-87-T3.md). Bảng 50 cho khoảng xuất hiện tin trên Telegram Desktop từ dữ liệu giả. Không công bố ảnh nhóm riêng hoặc suy ra độ trễ sự cố thật. |

## Kiểm tra bản ghép

- Microsoft Word trên Windows mở ở chế độ thường, 78 trang, 0 nhận xét và 0 thay đổi chờ duyệt. PDF xuất từ DOCX này.
- So sánh 157 trường PAGEREF trong DOCX với đích thực của liên kết PDF theo thứ tự mục lục, hình và bảng. Kiểm tra 21 dòng A1–A10, B11–B17 và IV.1–IV.4 ở trang 70–71. Phụ lục F.5–F.7 ở trang 76–78 bổ sung đối chứng và giới hạn của phép đo.
- Mốc B12 gồm 288 lượt chính và 2 lượt bổ sung. [CSV](../issue-86/observations.csv) và [JSON](../issue-86/snapshot-288.json) khớp về kết quả và thống kê thời gian. Không coi độ trễ lịch là độ trễ người nhận.
- Trưởng nhóm xác nhận tên đề tài mới đã được giảng viên đồng ý. Bảng 43 chỉ tổng hợp công việc có chứng cứ. Không xác nhận thay thành viên về đóng góp ngoài Git hoặc việc đọc chéo.
