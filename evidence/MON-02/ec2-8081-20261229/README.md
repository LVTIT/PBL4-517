# KEVILO · Công tắc EC2 cho cổng 8081

Ngày 29/12/2026, giờ Việt Nam (UTC+7). Refs #36, Related to #35, #41.

## Phạm vi

Nhóm cho phép một lần gắn rồi gỡ nhóm bảo mật trên EC2 Web và gửi hai tin
tự động vào nhóm Telegram. EC2 Scanner là nguồn IPv4 /32 duy nhất được phép
kết nối tới TCP 8081. Cả hai máy ở AWS. Dịch vụ thử không gửi nội dung ứng dụng.
Cách thao tác nằm trong [hướng dẫn vận hành](../../../scanner/systemd/README.md#temporary-ec2-demo-on-tcp-8081-refs-36).

Hai máy chạy cùng tệp `scanner/systemd/demo8081.py` tại bản
`1e122c5f8776c25a256cd3642c5eb21efa46bc84`. Kết quả `sha256sum` trên cả hai
bản trong `/run` là `0276bb70f4a192e326db4433d96ae029e5401f10c9328eb499ca5f00a3591aff`.
Hai phiên systemd tạm bắt đầu lúc 10:04:47 và 10:04:53, mỗi phiên tối đa
sáu giờ. Giới hạn này lấy từ `systemctl show`. Chưa chứng kiến thời điểm hết hạn.

## Nhật ký đã lược thông tin máy

Đối chiếu `journalctl -u kevilo-demo8081.service -o short-iso` trên từng máy.
Cột giờ đã quy đổi từ UTC. Đã bỏ tên máy, địa chỉ, mã tiến trình và thông tin nhóm.

| Giờ | Máy | Dòng ghi nhận |
| --- | --- | --- |
| 10:04:47 | Web | `listener=off` |
| 10:07:19 | Scanner | `state=filtered pending=0` |
| 10:07:20 | Web | `listener=on` |
| 10:07:24 | Web | `connection=monitor` |
| 10:07:24 | Scanner | `state=open pending=0` (giờ đo) |
| 10:07:25 | Scanner | `Telegram confirmed` |
| 10:08:00 | Scanner | `state=open pending=0` |
| 10:08:06 | Web | `listener=off` |
| 10:08:06 | Scanner | `state=filtered pending=0` |
| 10:08:12 | Scanner | `state=filtered pending=0` (giờ đo) |
| 10:08:13 | Scanner | `Telegram confirmed` |
| 10:08:31 | Scanner | `state=filtered pending=0` |

Telegram Bot API trả `ok=true` hai lần. Lần đầu báo OPEN, lần sau báo mất
kết nối FILTERED sau hai lần đo liên tiếp. Mốc đo trong tin có thể sớm hơn
mốc ghi nhật ký do chờ phản hồi API. Chưa xác nhận người xem đã đọc tin.
FILTERED chỉ cho biết Scanner không kết nối được. Nhật ký Web và kiểm tra
socket trên máy đó xác nhận dịch vụ đã ngừng lắng nghe.

## Đối chiếu sau khi gỡ nhóm

- Lúc 10:08:35, `ss -H -ltn '( sport = :8081 or sport = :3000 or sport = :5432 )'`
  trên Web chỉ trả về hai địa chỉ loopback cho 3000 và 5432. Nginx đang chạy.
- Lịch TCP lúc 10:08:18 vẫn ghi 80 và 443 OPEN, 22, 3000, 5432 và 8080
  FILTERED, hàng đợi trống. Hai lượt HTTPS lúc 10:00:16 và 10:05:17 đều OK.
  `systemctl is-active` xác nhận bot và hai lịch đang hoạt động.
  `sha256sum -c` khớp cả năm tệp cấu hình dịch vụ và lịch đã lưu trước thử.
- EC2 xác nhận Web chỉ còn nhóm ban đầu với ba luật vào. Scanner giữ nhóm
  cũ với một luật vào. Đã thu hồi đúng hai luật SSH tạm và đối chiếu lại
  mã từng luật gốc. Nhóm demo được giữ riêng để dùng lại theo yêu cầu.
  Trong lần bàn giao, nhóm đó đã gỡ khỏi Web và phiên tạm còn chờ.
- Chưa nghiệm thu toàn bộ #36. Cần phân biệt ca này với sự kiện từ mốc sáu
  cổng. Chưa có Discord, phép đo ngoài AWS, kiểm chứng hết phiên hay xác nhận
  trình diễn của thành viên. Mỗi lần bật lại cần gỡ nhóm khi kết thúc.
