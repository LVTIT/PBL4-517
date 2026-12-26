# Ôn bảo vệ PBL4

[PDF ôn nhanh](On-bao-ve.pdf) · [Báo cáo 90 trang](../../Bao-cao_PBL4.pdf) · [Issue #88](https://github.com/LVTIT/PBL4-517/issues/88) · Mốc tài liệu bf99eeb

**Chỉ còn 10 phút?** Đọc trang 1, tập nói theo trang của mình, rồi che đáp án trang 6 và thử trả lời trang 5. Số trang trong ngoặc là trang báo cáo.

## 1 · Cả nhóm nói được trong một phút

**Câu mở đầu** — Nhóm em xây hệ thống theo dõi thay đổi bề mặt mạng và cảnh báo trạng thái dịch vụ trên AWS. KEVILO là website để nhóm kiểm chứng. Mỗi lần đo, nhóm ghi lại máy quan sát thấy gì và so với các lần trước. Nếu chưa đủ dữ liệu, hệ thống giữ kết quả đã xác nhận và ghi rõ điều chưa biết.

### Vẽ lại bằng ba dòng

- **Đường web** — Người dùng → HTTPS → Nginx → Express → PostgreSQL.
- **Đường đo** — systemd trên EC2 đo → Web24 → TCP 443 và HTTPS /api/health trên EC2 web → lưu kết quả từng mốc.
- **Đường tin** — Bộ chuyển tin đọc mốc đã lưu → nhận diện thay đổi → Telegram → lưu vị trí đã xử lý.

**Ai làm gì?** AWS cung cấp hạ tầng. Linux và systemd quản lý tiến trình, lịch chạy. Nmap cung cấp kết quả TCP. Nhóm viết phần Python so sánh trạng thái, xử lý lượt chưa rõ, lưu lịch sử, tạo báo cáo và gửi tin. Nhóm cũng xây KEVILO để có dịch vụ thật làm đối tượng quan sát.

### Bốn con số cần nhớ

- **5 phút** — Khoảng cách giữa hai lần đo. Sự cố nằm trọn giữa hai mốc có thể bị bỏ qua.
- **288 + 2** — 24 × 60 / 5 = 288 mốc chính. Hai mốc bổ sung dùng để đối chiếu khoảng thời gian. Đây là một đợt đo có giới hạn.
- **2 đợt, 4 tin** — Hai lần thử HTTPS riêng trên EC2. Mỗi lần có một tin lỗi và một tin phục hồi (tr. 81–82).
- **1 nguyên tắc** — Nói điều đo được trước. Muốn giải thích nguyên nhân, chỉ ra bằng chứng độc lập.

**Chốt bài** — Hệ thống giúp nhóm biết điều gì thay đổi từ vị trí đang đo. Để biết vì sao, nhóm đối chiếu cấu hình và nhật ký. Để đánh giá an toàn ứng dụng, cần kiểm thử riêng quyền, phiên và nghiệp vụ.

## 2 · Ninh — Vì sao kết quả cũ vẫn còn?

**0–1 phút · Kể một tình huống** — Hôm qua em xác nhận cổng mở. Hôm nay phép đo không nhận được phản hồi rõ ràng. Em giữ hai thông tin riêng gồm lần cuối đã xác nhận và điều vừa quan sát được.

**1–2 phút · Vẽ luồng** — Nmap đo TCP → Python phân loại → so với baseline (mốc đã biết) → lưu trạng thái và sự kiện → xử lý thông báo. Lần đầu tạo mốc để so sánh. OPEN là kết nối được. CLOSED là có kết quả xác định đóng. FILTERED là chưa xác định được mở hay đóng.

### 2–3 phút · Đọc đoạn mã lưu dữ liệu

[scanner/state_store.py · save_state](../../scanner/state_store.py#L222-L227) · Bản mã dùng để ôn bf99eeb

```python
if path.exists():
    backup_state(path)
data = json.dumps(state, indent=2, ensure_ascii=False).encode("utf-8")
_atomic_write_bytes(path, data)
```

**Nói bằng lời** — Nếu có bản cũ thì sao lưu. Sau đó chuyển dữ liệu thành byte và thay tệp chính một cách nguyên tử. Khóa giúp hai lượt ghi không giẫm lên nhau. State giữ tình trạng hiện tại. Audit ghi diễn biến của từng lượt.

**3–4 phút · Kể lỗi thật** — State đã thay nhưng bước ghi committed bị lỗi. Nếu chỉ đọc dòng cuối của audit, em có thể tưởng state chưa đổi. Em đối chiếu last_scan_id trong state với scan_id ở bản ghi partial trước khi quyết định khôi phục. Thay một tệp nguyên tử không khiến hai tệp cùng thành công. [Ca lỗi muộn #85](../../evidence/MON-01/issue-85/README.md) · f5d9aa4 · tr. 85.

**4–5 phút · Chỉ bảng 55a (tr. 84)** — Ba lần FILTERED liên tiếp lần lượt cho biết chưa rõ, không có thay đổi mới, rồi xác nhận cũ đã quá lâu. Khi OPEN trở lại, chương trình báo đã xác nhận lại. Không có bằng chứng dịch vụ từng dừng. [Năm lượt và bốn tin](../../evidence/TEST-02/issue-87/round3/README.md) · e5d66e3.

**Nếu thầy hỏi gửi trùng** — Telegram có thể đã nhận nhưng máy gửi mất phản hồi. Hàng đợi thử lại cùng mã sự kiện trên kênh chưa xác nhận. Bản relay mới lưu mã và số lần thử. Vẫn có thể trùng. Không hứa mỗi tin chỉ đến đúng một lần. Phân biệt bản mới với bản EC2 ở bảng 57.

## 3 · Thương — Mất bao lâu để biết web lỗi?

**0–1 phút · Vẽ hai máy** — EC2 đo và EC2 web ở Singapore, cùng VPC (mạng riêng trên AWS), khác subnet và vùng sẵn sàng. Máy đo dùng IPv4 công cộng của web. Người dùng mạng khác có thể thấy kết quả khác. Laptop chỉ kiểm tra ở một số thời điểm (tr. 83).

**1–2 phút · Giải thích từ ngoài vào** — NACL kiểm soát lưu lượng qua subnet, xét riêng hai chiều. Security Group kiểm soát giao diện mạng và theo dõi kết nối. TLS giúp xác minh máy chủ và bảo vệ dữ liệu truyền. Nginx nhận HTTPS, chuyển yêu cầu API cho Express. Express xử lý nghiệp vụ và làm việc với PostgreSQL.

### 2–3 phút · Đọc đoạn mã kiểm tra HTTPS

[scanner/systemd/web24.py · health](../../scanner/systemd/web24.py#L42-L56) · Web24 a9d7e71

```python
response = conn.getresponse()
if response.status != 200:
    return f"http_{response.status}"
```

**Nói bằng lời** — 503 nghĩa là máy chủ có phản hồi nhưng dịch vụ báo chưa sẵn sàng. Kể cả 200, chương trình vẫn kiểm tra nội dung trả về có status bằng ok và database bằng connected. Đây là thông tin API tự báo.

**3–4 phút · Tính ngay trên bảng 54 (tr. 82)** — Đợt A, dịch vụ thử đổi sang 503. Chờ 45 giây, đo khoảng 0,008 giây. Phát hiện sau 45,008 giây. Cộng thời gian lưu, chờ bộ chuyển tin, tạo tin và gọi API, tổng đến khi Telegram xác nhận là 65,661 giây. Chênh khoảng 20,653 giây.

**4–5 phút · Kể lỗi đo** — Lúc đọc cửa sổ Telegram, công cụ bị gián đoạn. Em chỉ ghi khoảng, không lấy giờ API thay giờ nhận. Đợt B phục hồi, API xác nhận sau 95,659 giây. Giao diện có tin trong khoảng 104,308–114,406 giây sau thay đổi. [Đối chiếu đồng hồ](../../evidence/TEST-02/issue-87/round2/receiver/README.md) · bộ thử daeb6d5 đổi tiền tố tin.

**Nếu thầy hỏi tắt laptop** — Timer trên EC2 gọi dịch vụ theo lịch. Dịch vụ chạy xong có thể inactive trong khi timer vẫn chờ. [Biên bản khởi động lại](../../evidence/TEST-02/issue-86/reboot.md) ghi việc nối tiếp lịch. Đủ 24 giờ chưa chứng minh chạy 24/7 lâu dài.

## 4 · Toàn — KEVILO giúp chứng minh điều gì?

**0–1 phút · Nêu phạm vi** — KEVILO là website bán hàng của nhóm. Máy đo nhìn thấy đường kết nối và phản hồi dịch vụ. Muốn kết luận ai được xem đơn hay tồn kho có đúng, nhóm phải kiểm tra ở backend và cơ sở dữ liệu.

**1–2 phút · Phân biệt ba việc** — Xác thực trả lời “Bạn là ai?”. Phân quyền trả lời “Bạn được thao tác trên đơn này không?”. CSRF token giúp máy chủ kiểm tra yêu cầu thay đổi dữ liệu có mang token đúng của phiên. Phiên hợp lệ vẫn cần kiểm tra quyền trên từng đơn.

### 2–3 phút · Hai người mua sản phẩm cuối

[website/backend/src/services/order-service.ts · cập nhật tồn](../../website/backend/src/services/order-service.ts#L102-L118) · Mã trên main bf99eeb

```ts
const claimed = await tx.product.updateMany({
  where: { id: productId, stock: { gte: quantity } },
  data: { stock: { decrement: quantity } },
});
```

**Nói bằng lời** — Lỗi cũ là cả hai người đều đọc thấy còn một sản phẩm trước khi ai kịp trừ. Bản sửa gắn điều kiện đủ hàng ngay trong câu cập nhật. Nếu không có dòng nào được cập nhật, giao dịch báo thiếu hàng. Khi hủy, chỉ bên đổi trạng thái thành công mới được hoàn kho.

[Tranh chấp khi mua · b1b0d12](../../evidence/BUG-61/teach-back.md) · [Hoàn kho khi hủy · b0bedc7](../../evidence/BUG-65/teach-back.md)

**3–4 phút · A07 và A09** — A07 liên quan nhận dạng và xác thực, ví dụ giới hạn lần đăng nhập. A09 liên quan ghi log và giám sát, ví dụ lưu kết quả đăng nhập để điều tra. Không đưa mật khẩu hoặc token vào nhật ký. Bản 6a2e4af có auditLogin. Không gán tính năng đó cho web 601c237.

**4–5 phút · Mở bảng 57 (tr. 86)** — Trên EC2, HEAD là 601c237 và 70/70 tệp trong danh mục khớp. Phiên ẩn danh nhận cookie, nhận CSRF token và đăng xuất hợp lệ. Kết quả này chưa chứng minh mọi yêu cầu sai đều bị chặn. [Bản phát hành](../../evidence/TEST-02/issue-87/round2/release.txt) · [Phiên thật](../../evidence/TEST-02/issue-87/round2/session-verified.txt)

**Nếu thầy hỏi phiên bản** — Nói rõ môi trường, mã commit, ca đã thử và phần chưa thử. Phân công theo bảng 43 trang 69. Người trình bày đoạn mã cần phân biệt phần tự làm và phần giải thích thay đồng đội.

## 5 · Hỏi chéo không nhìn đáp án

**Cách chơi** — Mỗi người có 30 giây cho một câu. Nói kết luận, đưa ví dụ rồi nêu giới hạn. Người nghe chọn thêm một câu “Vì sao?” và yêu cầu mở đúng trang báo cáo. Đổi vai sau mỗi vòng.

### Vòng 1 · Ninh hỏi Thương, Thương hỏi Toàn, Toàn hỏi Ninh

- **1 · Thương** — Tệp state đã thay nhưng audit thiếu committed. Vì sao không nên lập tức chép bản cũ đè lên?
- **2 · Toàn** — Tại sao 288 lần đo thành công vẫn có thể bỏ sót một lần gián đoạn hai phút?
- **3 · Ninh** — Đã đăng nhập và có token CSRF hợp lệ. Vì sao vẫn chưa chắc được xem một đơn hàng?

### Vòng 2 · Đổi chiều để mỗi người trả lời bạn còn lại

- **4 · Ninh hỏi Toàn** — Một tin đến hai lần. Làm sao phân biệt gửi lại với hai sự kiện khác nhau?
- **5 · Toàn hỏi Thương** — Chỉ còn một sản phẩm. Vì sao kiểm tra tồn rồi mới trừ có thể sai?
- **6 · Thương hỏi Ninh** — Trang 84 ghi OPEN rồi FILTERED rồi OPEN. Dữ liệu nào cho phép nói tới thay đổi Security Group?

### Cả ba cùng trả lời

- **7** — Cổng 443 mở thì KEVILO có an toàn không?
- **8** — Vì sao hai lần đo thành công chưa đủ kết luận ổn định?
- **9** — Đo HTTPS chỉ khoảng 8 ms. Vì sao hơn một phút mới có xác nhận gửi?
- **10** — 48/48 tác vụ hoàn tất nhưng chỉ 25% quan sát xác định được. Có mâu thuẫn không?

### Đổi người cầm báo cáo

- **Ninh** mở bảng 54, tự tính hai khoảng thời gian của Thương.
- **Thương** mở bảng 57, nêu một kết quả EC2 và một kết quả chỉ thuộc local hoặc CI.
- **Toàn** mở bảng 55a, chỉ ra lượt không sinh mã sự kiện mới và giải thích vì sao.

**Tự chấm** — Chỉ nhớ đáp án thì tập lại. Nói được bằng lời của mình và mở được minh chứng thì chuyển câu. Nếu chưa chắc, ghi vào trang 7.

## 6 · Đáp án ngắn để tự kiểm tra

**1 · State và audit** — Có thể state mới đã được công bố trước khi ghi audit lỗi. So mã lượt trong state, audit và hàng đợi. Quay lui vội có thể làm mất thay đổi hoặc gửi lại tin cũ (tr. 85).

**2 · Điểm mù** — Ví dụ đo lúc 10:00 và 10:05. Nếu web gián đoạn từ 10:01 đến 10:03 thì cả hai lần đo vẫn tốt. Đây là ví dụ minh họa, không phải sự cố đã ghi nhận (tr. 82).

**3 · Quyền trên đơn** — Phiên xác nhận danh tính. Token CSRF không cấp quyền sở hữu. Backend còn phải kiểm tra đơn thuộc người đó hay người đó có quyền quản trị.

**4 · Tin trùng** — So mã sự kiện, kênh và lần gửi. Cùng mã ở lần thử sau có thể là gửi lại vì mất xác nhận. Không đếm số tin như số sự cố (tr. 85).

**5 · Tồn kho** — Hai yêu cầu có thể cùng đọc một giá trị cũ. Kiểm tra điều kiện và trừ ngay lúc ghi, trong giao dịch tạo đơn. Bên không lấy được hàng phải dừng.

**6 · Nguyên nhân** — So giờ thay đổi luật trên Console và CloudTrail với từng lượt đo. Chỉ có FILTERED thì chưa phân biệt được luật mạng với mất đường truyền (tr. 84).

**7 · 443** — Kết nối TCP thành công vẫn có thể gặp lỗi TLS, HTTP 503 hoặc sai phân quyền. Mỗi lớp có kiểm tra riêng.

**8 · Độ ổn định** — Hai kết quả chỉ đại diện hai thời điểm và vị trí đã đo. Cần xem thời gian theo dõi, số mốc thiếu và sự cố giữa các mốc.

**9 · Độ trễ** — Đợt A chờ khoảng 45 giây, đo khoảng 8 ms, chờ bộ chuyển tin gần 20 giây, rồi mới có phản hồi API. Lúc thiết bị hiện tin lại là mốc khác (tr. 82).

**10 · Mẫu số** — 48 là số tác vụ, 336 là số quan sát. Có 84 OPEN và 252 FILTERED. Cả 48 tác vụ đều kết thúc với mã 1 vì còn kết quả chưa rõ (tr. 89).

### Ba câu phụ dễ nhầm

- **Dữ liệu cũ** — Lượt thứ hai bị lọc ghi NO_CHANGE vì vẫn chưa rõ. Lượt thứ ba mới đủ ngưỡng đánh dấu mốc cũ. HTTPS 503 trong đợt thử không chờ ba lượt.
- **CPU và RAM** — 6,217 giây CPU thuộc cả bốn phiên EC2, gồm việc phụ. RAM 167,4 MiB là mẫu toàn máy sau phép đo. Hai đích chưa đại diện cho 100 đích.
- **Phiên bản** — bf99eeb là mốc tài liệu sau PR #97. Web trên EC2 được xác minh ở 601c237. Web24 đợt 24 giờ dùng a9d7e71. Xem [bằng chứng](../../evidence/TEST-02/issue-87/round2/versions.txt).

## 7 · Buổi tập 45 phút và phiếu ghi

**Trước khi bắt đầu** — Lưu sẵn hai PDF. Mở thử khi mất mạng. Báo cáo có 90 trang, tài liệu ôn có 7 trang. Chuẩn bị giấy trắng, đồng hồ và một bản phiếu cho mỗi người. Không cần thay đổi AWS, gửi bot hay chạy lại phép đo.

### Chạy thử một lượt

- **00–05 phút** — Cả ba tự vẽ sơ đồ từ trí nhớ rồi ghép lại. Mỗi người chỉ rõ phần nhóm viết, công cụ có sẵn và một giới hạn.
- **05–20 phút** — Mỗi người nói 5 phút. Toàn mở bài về KEVILO và quyền. Thương nối sang đường đi và thời gian. Ninh giải thích lưu trạng thái, cảnh báo và chốt giới hạn. Mỗi người chỉ một đoạn mã và kể một lỗi.
- **20–32 phút** — Hỏi hai vòng trang 5, rồi mỗi người trả lời câu 7–10. Người nghe ghi câu cần hỏi lại.
- **32–40 phút** — Đổi người giải thích bảng. Chạy lại phần chuyển lời giữa ba bạn. Nếu mất mạng, dùng các trang dự phòng bên dưới.
- **40–45 phút** — Hỏi lại các câu còn vướng, giao người bổ sung và ghi hạn cụ thể. Mỗi thành viên tự xác nhận trên #88 sau buổi tập.

### Mở đúng trang khi thầy hỏi

**69** phân công · **81–82** lịch sử và độ trễ · **83–84** mạng và Telegram · **85** lỗi ghi, gửi trùng · **86** phiên bản · **87** ba lượt, phục hồi dữ liệu · **88–89** hiệu năng · **90** tra 14 góp ý.

### Phiếu cá nhân · sao chép vào bình luận #88

- **Tên, ngày tập và người nghe** — ............................................................
- **Đã trình bày, tệp mã, trang và phiên bản** — ........................................
- **Hai câu ngoài phần mình và câu trả lời** — ..........................................
- **Điều có thể kết luận và giới hạn** — ....................................................
- **Câu còn vướng, người bổ sung và hạn** — ............................................
- **Ngày hỏi lại và kết quả** — ...................................................................

**Người nghe** — Phản hồi dưới bình luận của bạn đã trình bày. Ghi phần trực tiếp nghe, điều đã giải thích được và điều còn cần tập. Chỉ đánh dấu sau khi thực hành. Merge tài liệu không thay cho xác nhận của nhóm.
