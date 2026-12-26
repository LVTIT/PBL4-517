# Đối chiếu lần hai · Phụ lục G

Refs #87, related to #83, #85, #86. Đầu mối đợt chỉnh sửa này là Lê Viết Thương. Phần việc trước đó theo bảng 43. Ngày 26/12/2026, giờ Việt Nam.

## Hai đợt quan sát độc lập

Bảng 53 ghi đợt A. Bảng 54 đối chiếu cả A và [đợt B với các lần đọc Telegram Desktop](receiver/README.md). Mỗi đợt gồm ba lần lấy mẫu HTTPS, hai tin và 18 dòng audit. Phần kiểm chứng bên dưới mô tả đợt A. Dùng [bộ kiểm tra đợt B](receiver/verify_receiver.py) để tính lại các khoảng ở G.2.

## Kiểm chứng độc lập

Chạy `python -B evidence/TEST-02/issue-87/round2/verify.py` từ thư mục gốc với Python 3.12, không bật tối ưu hóa. Lệnh chỉ đọc bản ghi có sẵn. Trình kiểm tra so sánh mã bộ thử, tệp lịch sử, thứ tự các pha, định danh và nội dung Telegram đã chép từ giao diện. Đây là phép kiểm tra nhất quán của hồ sơ, không xác thực độc lập nguồn gốc tin nhắn. **Không chạy lại acceptance.py** vì đây là bộ thử đã dùng trên EC2 và có gửi tin thật.

| Môi trường | Chức năng và kịch bản | Kết quả, giới hạn và tệp |
|---|---|---|
| EC2 đo, Ubuntu ARM64 | [Bộ thử](acceptance.py) daeb6d5 thay trạng thái HTTPS vòng lặp. Dùng hàm health và notifier a9d7e71 cùng relay đã cài, đối chiếu 31909ae. | [18 dấu audit](trial.jsonl), [3 lượt và con trỏ](history.json). TLS dùng chứng chỉ riêng. Chuỗi 200 → 503 → 200. Trường TCP 443 trong cursor là nhãn có sẵn của relay, không phải phép đo TCP độc lập. Điểm thử dùng 18443, đã đóng. |
| Telegram Desktop, Windows | Đối chiếu hai mục Messages của đúng nhóm và mã tin. | [Nội dung hiển thị](desktop.txt). Thời gian đến API 65,661 và 96,012 giây tính từ lúc đổi. Không lấy giờ hiển thị theo phút làm giờ nhận chính xác. |
| EC2 web Singapore | Đọc trang, health, CSRF, phiên ẩn danh và đăng xuất hợp lệ từ laptop. | [Phiên thử](session.txt), [mã băm](versions.txt), [biên bản ngày 23/12](https://github.com/LVTIT/PBL4-517/blob/23eef19edd21742f3627b73874b4040c8ee37040/evidence/TEST-02/issue-45/release.md). [AWS Systems Manager](release.txt) lúc 04:31:20 ngày 26/12 xác nhận HEAD 601c237 và 70/70 tệp. [Phiên ẩn danh mới](session-verified.txt) lúc 04:31:22 theo đồng hồ laptop. Không dùng hiệu hai đồng hồ để đo độ trễ. |
| Laptop, Windows | [Kiểm thử](offline.txt) tại 5464200 gồm các lớp test_issue85, test_web24_telegram và test_report_ux trong scanner/tests. | 73 đạt, một ca cần systemd bỏ qua. Các lỗi giả lập không phải sự cố AWS. [Đợt nhận trùng cục bộ](../kiem-chung-24-12/receivers.txt) và [dừng sau ACK](../kiem-chung-24-12/ack.txt) là thử nghiệm riêng. |
| Ngoài máy đo | [Đối chiếu khôi phục](restore.txt) trên bản sao riêng ngày 26/12. | 296 tệp khớp SHA-256 trước và sau truyền. Đối chiếu 290 hàng audit với từng mốc theo thứ tự, kết quả TCP và sự kiện. Không công bố bản lưu riêng. |
| Dữ liệu tổng hợp | [Bộ đo lưu trữ](storage_cost.py), Windows, Python 3.12.10 và psutil 7.2.2. | [Ba lần mỗi cấu hình](cost.jsonl), mỗi bộ ba là thời gian thực ms, CPU ms và peak working set MiB. Mỗi nhóm ghi một lần. Không có lưu lượng quét nhiều máy. |

## Mốc nhận và đồng hồ

[clock.txt](clock.txt) gồm bốn loạt 10 mẫu qua SSH. Ba cột đầu là thời gian laptop trước yêu cầu, thời gian máy đo và thời gian laptop sau phản hồi, tính theo ns Unix. Hai cột cuối là cận dưới và trên của độ lệch EC2 trừ laptop, tính bằng ms. Với A, S, B lần lượt là ba cột đầu, mỗi mẫu giới hạn độ lệch trong [S − B, S − A]. Nếu độ lệch ổn định, giao 40 khoảng là [1,861069023, 1,883724768] giây. Lúc kiểm tra xong 04:18:52,262 trên laptop, cả hai tin đã hiện diện.

Cận dưới lấy lúc bắt đầu gửi trừ lúc thay đổi. Không lấy thời điểm API trả lời vì tin có thể đến trước phản hồi. Cận trên lấy giờ kiểm tra trên laptop cộng độ lệch lớn nhất rồi trừ giờ thay đổi trên EC2. Làm tròn ra ngoài tới 0,1 giây cho khoảng 65,0–405,2 giây với sự cố và 95,0–135,2 giây với phục hồi. Đây là hai khoảng có điều kiện cho đúng hai tin thử. Cửa sổ thu nhỏ và gián đoạn truy cập khiến không có thời điểm xuất hiện đầu tiên. Thời gian từng pha của bảng 54 chỉ dùng một đồng hồ EC2.

## Mạng và giới hạn

AWS Console hiển thị hai máy đang chạy trong cùng VPC ở Singapore. Máy đo ở ap-southeast-1a, subnet kết thúc d0e3a, máy web ở ap-southeast-1c, subnet kết thúc dbd89. Đường đi từ hệ điều hành máy đo dùng ens5 qua cổng mặc định. [Cấu hình đối chiếu cũ](../../issue-86/README.md) và [lab có nhãn](../../issue-86/lab.md) không chứng minh đã thay SG ngày 26/12. Đợt 3 tại [round3](../round3/README.md) bổ sung chuỗi SG thật trên EC2 thử và 48 job quét từ hai máy; các số liệu trong tệp này vẫn chỉ thuộc đợt 2. Việc quy trách nhiệm thay đổi cho firewall cần chứng cứ quản trị độc lập.

## Lưu giữ

Lưu bản sao riêng ngoài EC2 qua SSH sau đợt đo. Chỉ sao chép dữ liệu Web24, không lấy thư mục thông tin bot. Bản thử khôi phục dùng thư mục mới, kiểm tra mã băm tất cả tệp với nguồn trước và sau. Chính sách đề xuất là lưu bản sao hằng ngày 30 ngày, xác minh hằng tuần, không xóa bản cuối còn phục hồi được, không áp dụng xóa tự động cho minh chứng nghiệm thu. Giới hạn 10 snapshot áp dụng theo sự kiện. Audit 1 MiB và hai bản xoay áp dụng cho bản có RotatingFileHandler, không mặc định cho mọi phiên bản.

### Đối chứng e8f5b1e

[Máy chủ cục bộ](capacity.py) giới hạn một tác vụ bằng semaphore. [Ba chuỗi](capacity.txt) cho thấy lúc giữ chỗ thì health trả 503 và nhả chỗ thì trở lại 200. Chỉ dùng loopback. Không suy ra KEVILO bị quá tải.

Với bản sao riêng 290 mốc, kiểm tra lại bằng python -B evidence/TEST-02/issue-87/round2/restore_check.py ARCHIVE SHA256. Thay hai đối số bằng đường dẫn bản lưu đáng tin cậy và mã SHA-256 ghi lúc lưu. Dùng Python 3.12. Lệnh giải nén vào thư mục tạm, kiểm tra đích, phiên bản, trạng thái và 290 hàng rồi tự dọn thư mục tạm. Không cần đăng nhập AWS. Bản kiểm tra đã qua với mã băm trong restore.txt.

## Hồ sơ thay đổi SG đã có trong Git

| Đợt độc lập | Chứng cứ cấu hình | Kết quả ở phía ngoài | Giới hạn |
|---|---|---|---|
| 21/09, 3817326 | [AWS-03](../../../AWS-03/08-security-group.md), người vận hành xác nhận nguồn quản trị được sửa. | Hết hạn chờ trước khi sửa và đăng nhập quản trị thành công sau đó. | Không có ảnh hoặc dữ liệu API xác minh luật ở cả hai thời điểm. |
| 03/11, 359acee | [AWS-04](../../../AWS-04/security-group.md), đối chiếu Console trước và sau. Nguồn được phép thay đổi, mã luật giữ nguyên. | [Biên bản](../../../AWS-04/live-20261103/README.md) và [kết quả lưu sẵn](../../../AWS-04/live-20261103/results.json) ghi kết nối TCP từ nguồn đã cho phép lúc 23:56:36 giờ Việt Nam thành công 2/2, 32 và 47 ms. | Chưa có kết quả trước thay đổi từ cùng điểm đo. Không suy ra đăng nhập thành công. |

Không ghép hai đợt thành một chuỗi kiểm thử. Cả hai đều thiếu phân loại của chương trình và cảnh báo tương ứng từng trạng thái SG. Dữ liệu lab và HTTP 503 độc lập với hai hồ sơ quản trị.
