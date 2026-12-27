# Ôn bảo vệ PBL4

[PDF ôn nhanh 19 trang](On-bao-ve.pdf) · [Báo cáo 95 trang kèm Phụ lục H](https://github.com/LVTIT/PBL4-517/blob/e0ae0bda0acc6e61f3060db0e4ab1c0709470d51/Bao-cao_PBL4.pdf) · [Issue #88](https://github.com/LVTIT/PBL4-517/issues/88) · [Minh chứng ngày 27/12](https://github.com/LVTIT/PBL4-517/blob/e0ae0bda0acc6e61f3060db0e4ab1c0709470d51/evidence/TEST-02/issue-83-final/README.md)

**Nếu chỉ còn 10 phút** — Mở trang 19 để xem ba câu hỏi sát đề. Đọc trang 1, tập nói theo trang của mình ở 2–4, rồi thử hai câu ở trang 5 trước khi xem đáp án trang 6. Số trang trong ngoặc là trang báo cáo.

**Ôn theo hai đợt góp ý** — Cả ba cùng học trang 8–11 về lỗi web và tồn kho, trang 12–14 về giám sát, lưu và gửi tin. Trang 15 để tự kiểm tra. Trang 16–18 giúp giải thích ba kết quả mới trên AWS. Khi đọc mã, hãy nêu điều gì sẽ sai nếu bỏ một điều kiện và dùng kết quả nào để nhận ra.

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

**Chốt bài** — Máy đo cho biết điều gì thay đổi từ vị trí của nó. Nhóm đối chiếu cấu hình và nhật ký để giải thích nguyên nhân. Quyền, phiên và nghiệp vụ có phép kiểm riêng.

**Cập nhật ngày 27/12** — Mở trang 16 để giải thích ALB nội bộ đã dọn, trang 17 để chứng minh A09 trên EC2 và trang 18 để phân biệt ba tin phát lại với phép thử tự động. Tự thi ở trang 19.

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

**3–4 phút · Phân biệt A07 và A09** — Giới hạn đăng nhập giúp giảm số lần được thử. Nhật ký giúp người vận hành lần ngược một sự kiện. Yêu cầu có thể bị chặn đúng nhưng thiếu dấu vết nếu đặt phần ghi nhật ký quá muộn. Mã yêu cầu dùng để nối phản hồi với nhật ký mà không cần ghi mật khẩu.

**4–5 phút · Mở bảng 61 (tr. 91)** — Ngày 27/12, web trên EC2 chạy bf99eeb, 74/74 tệp khớp. Một phản hồi 401 từ laptop khớp đúng một bản ghi trên máy chủ. So [phản hồi](https://github.com/LVTIT/PBL4-517/blob/e0ae0bda0acc6e61f3060db0e4ab1c0709470d51/evidence/TEST-02/issue-83-final/public.txt) với [sự kiện A09](https://github.com/LVTIT/PBL4-517/blob/e0ae0bda0acc6e61f3060db0e4ab1c0709470d51/evidence/TEST-02/issue-83-final/login.json). Mốc 601c237 ở bảng 57 thuộc ngày 26/12. Giải thích vì sao thử 401 chưa đủ kết luận về 429.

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
- **Thương** mở bảng 61–63, nêu một kết quả trên web công khai và một kết quả chỉ thuộc môi trường thử.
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
- **Phiên bản** — Web EC2 đổi từ 601c237 sang bf99eeb ngày 27/12. Gói Web24 đo 24 giờ vẫn là a9d7e71. Xem [bảng 61 và phiếu phát hành](https://github.com/LVTIT/PBL4-517/blob/e0ae0bda0acc6e61f3060db0e4ab1c0709470d51/evidence/TEST-02/issue-83-final/release.json).

## 7 · Buổi tập 45 phút và phiếu ghi

**Trước khi bắt đầu** — Lưu sẵn báo cáo 95 trang và tài liệu ôn 19 trang. Thử mở cả hai khi mất mạng. Chuẩn bị giấy trắng, đồng hồ và một phiếu cho mỗi người. Buổi tập dùng bằng chứng đã lưu, không cần tác động dịch vụ thật.

### Chạy thử một lượt

- **00–05 phút** — Cả ba tự vẽ sơ đồ từ trí nhớ rồi ghép lại. Mỗi người chỉ rõ phần nhóm viết, công cụ có sẵn và một giới hạn.
- **05–20 phút** — Mỗi người nói 5 phút. Toàn mở bài về KEVILO và quyền. Thương nối sang đường đi và thời gian. Ninh giải thích lưu trạng thái, cảnh báo và chốt giới hạn. Mỗi người chỉ một đoạn mã và kể một lỗi.
- **20–32 phút** — Hỏi hai vòng trang 5, rồi mỗi người trả lời câu 7–10. Người nghe ghi câu cần hỏi lại.
- **32–40 phút** — Đổi người giải thích bảng. Chạy lại phần chuyển lời giữa ba bạn. Nếu mất mạng, dùng các trang dự phòng bên dưới.
- **40–45 phút** — Hỏi lại các câu còn vướng, giao người bổ sung và ghi hạn cụ thể. Mỗi thành viên tự xác nhận trên #88 sau buổi tập.

### Mở đúng trang khi thầy hỏi

**69** phân công · **81–82** độ trễ · **83–84** mạng · **85–87** lưu, gửi và phiên bản cũ · **88–89** hiệu năng · **90** tra góp ý · **91** A09 · **92** ALB · **93–94** phân quyền và OWASP · **95** Telegram.

### Phiếu cá nhân · sao chép vào bình luận #88

- **Tên, ngày tập và người nghe** — ............................................................
- **Đã trình bày, tệp mã, trang và phiên bản** — ........................................
- **Hai câu ngoài phần mình và câu trả lời** — ..........................................
- **Điều có thể kết luận và giới hạn** — ....................................................
- **Câu còn vướng, người bổ sung và hạn** — ............................................
- **Ngày hỏi lại và kết quả** — ...................................................................

**Người nghe** — Phản hồi dưới bình luận của bạn đã trình bày. Ghi phần trực tiếp nghe, điều đã giải thích được và điều còn cần tập. Chỉ đánh dấu sau khi thực hành. Merge tài liệu không thay cho xác nhận của nhóm.

## 8 · Có phiên hợp lệ, sao vẫn bị từ chối?

**Tự trả lời trước** — An đã đăng nhập, có token đúng và biết mã đơn của Bình. An có được sửa địa chỉ nhận hàng của Bình không? Hãy vẽ ba cửa kiểm tra và chỉ ra cửa nào phải chặn An.

### A01 · IDOR là lỗi kiểm tra quyền trên từng đối tượng

**Nguyên nhân** — Mã đơn giúp tìm bản ghi. Nếu chỉ tìm theo mã rồi trả dữ liệu cho bất kỳ khách nào đã đăng nhập, máy chủ bỏ qua quan hệ giữa người đang yêu cầu và chủ đơn. Mã khó đoán hay nút bị ẩn vẫn để thiếu bước kiểm tra này.

**Cách vá ở KEVILO** — Trong chế độ bảo vệ, với khách thường, lấy danh tính từ phiên phía máy chủ. [Phần sửa địa chỉ](../../website/backend/src/services/order-service.ts#L278-L297) tìm đơn theo cả hai điều kiện. Quyền quản trị có nhánh riêng.

```ts
where: { id: orderId, userId: requestingUserId },
```

**Đọc từng vế** — id đúng nhưng userId sai thì không có bản ghi phù hợp. Nếu đơn tồn tại nhưng khác chủ, nhánh này trả 403. Nếu không có đơn, trả 404. Đúng chủ còn phải kiểm tra đơn đang chờ xử lý mới cho sửa.

### Ba cửa khi thay đổi dữ liệu

- **Phiên** cho biết máy chủ đang nhận diện ai. Đăng nhập thành công chỉ trả lời câu hỏi đầu tiên.
- **CSRF** là nguy cơ trình duyệt tự gửi cookie khi thực hiện một yêu cầu ngoài ý muốn. [Middleware](../../website/backend/src/middleware/csrf.ts) so token trong header với token của phiên. Sai hoặc thiếu ở thao tác được bảo vệ thì trả 403 CSRF_INVALID.
- **Quyền** quyết định người này có được tác động lên đơn cụ thể hay không. Token của An hợp lệ vẫn không trao quyền của Bình.

### Vì sao 403 chưa đủ? · bảng 33 và 63, tr. 54 và 93

Kiểm tra mã FORBIDDEN để phân biệt với CSRF_INVALID. [Trên Windows](https://github.com/LVTIT/PBL4-517/blob/e0ae0bda0acc6e61f3060db0e4ab1c0709470d51/evidence/TEST-02/issue-83-final/order-test.txt), sau từng lần từ chối sửa và hủy, bảy trường đơn và kho giữ nguyên. Chủ đơn sửa, hủy được với 200. Tồn kho 18 → 17 → 18. Nếu chặn tất cả mọi người thì ca chính chủ cũng hỏng.

## 9 · Cùng là A03, vì sao vá ở hai nơi?

**Tự trả lời trước** — Khi một từ khóa tìm kiếm và một bình luận đều do khách nhập, cái gì quyết định chúng có nguy hiểm? Hãy lần theo dữ liệu tới nơi có thể hiểu nhầm văn bản thành chỉ thị.

### SQL Injection · nơi hiểu nhầm là cơ sở dữ liệu

**Đường đi** — Từ khóa → Express → điều kiện tìm sản phẩm → cơ sở dữ liệu → danh sách kết quả. Nếu ghép trực tiếp đầu vào thành câu SQL, nội dung người dùng có thể đổi nghĩa điều kiện tìm.

**Cách vá** — Ở nhánh bảo vệ, [listProducts](../../website/backend/src/services/product-service.ts#L29-L48) dùng bộ lọc Prisma. Lập trình viên định nghĩa cấu trúc điều kiện. Từ khóa chỉ là giá trị cần tìm.

```ts
{ name: { contains: search.trim(), mode: 'insensitive' } },
```

**Câu hỏi phụ** — Xóa khoảng trắng bằng trim có phải bản vá? Không. Điều quan trọng là tách dữ liệu khỏi cú pháp truy vấn. Chỉ nói “có dùng Prisma” cũng chưa đủ nếu đường chạy thực tế vẫn ghép SQL thô.

**Đối chứng local** — Bảng 34, tr. 55 ghi 13 sản phẩm ở bản thử và danh sách rỗng ở bản bảo vệ cho ca bất thường. Từ khóa “Tai nghe” vẫn trả Tai nghe Studio Lite. HTTP 200 chỉ cho biết yêu cầu được xử lý, cần xem cả những bản ghi trả về.

### Stored XSS · nơi hiểu nhầm là trình duyệt

**Đường đi** — Đánh giá → lưu DB → người khác mở lại sản phẩm → React hiển thị. “Stored” nghĩa là dữ liệu còn lại qua nhiều lượt xem. Ghi vào DB thành công chưa làm trình duyệt chạy mã.

**Cách vá** — [Trang chi tiết](../../website/frontend/src/pages/ProductDetailPage.tsx#L429-L432) hiển thị r.comment như văn bản trong JSX ở nhánh bảo vệ. Không chuyển bình luận thành HTML thô. Cách này áp dụng cho vị trí văn bản đang xét.

**Đối chứng local** — Hình 19, tr. 56. Mở lại vẫn thấy đánh giá, biến đánh dấu trong Console là undefined. Chỉ nhìn biến chưa đủ vì nếu bỏ luôn cả đánh giá cũng có thể thấy cùng kết quả.

**Nói lại trong 15 giây** — SQLi làm sai ý nghĩa truy vấn ở máy chủ. XSS làm trình duyệt hiểu dữ liệu thành mã. Vá đúng nơi dữ liệu được diễn giải.

## 10 · Vì sao cần cả giới hạn lẫn nhật ký?

**Tình huống** — Thầy đưa ba phản hồi 401, 429 và 403. Em có thể gọi cả ba là “nhập sai mật khẩu” không? Đọc [đường đăng nhập](../../website/backend/src/routes/auth-routes.ts) theo thứ tự rồi giải thích.

### A07 · Giảm số lần được thử

**401** có thể là đăng nhập bị từ chối do thông tin không hợp lệ. Nếu hệ thống cứ xử lý mọi lần thử, mỗi lượt đều có thể tốn công truy cập phiên và tính toán kiểm tra mật khẩu.

**429** là vượt giới hạn. Trong cấu hình bảo vệ, bộ giới hạn đặt trước bước truy cập phiên. Giới hạn là 10 lượt trong cửa sổ 15 phút, loại lượt thành công khỏi số đếm. Với cùng khóa đếm và 10 lần thất bại liên tiếp trong cửa sổ, lượt thứ 11 bị chặn trước bước xác minh mật khẩu.

**403** có thể do CSRF. Xem mã lỗi và tuyến xử lý trước khi kết luận. Một phản hồi bị chặn sớm chưa cho biết mật khẩu đúng hay sai.

### A09 · Để lại dấu vết đủ điều tra

[Đọc auditLogin](../../website/backend/src/middleware/login-audit.ts) ở bản mới. Hàm đăng ký lắng nghe phản hồi hoàn tất rồi gọi next để các bước sau chạy. Nhờ đứng trước bộ giới hạn, nó vẫn quan sát được phản hồi do chính bộ giới hạn trả về.

- Khi phản hồi là 401, ghi sự kiện đăng nhập thất bại. Khi là 429, chỉ cảnh báo ở lần vượt ngưỡng đầu tiên theo bộ đếm.
- Dùng thời gian, trạng thái, IP nguồn và mã yêu cầu để đối chiếu. Mật khẩu, token và cookie phiên không thuộc bản ghi này.

**Tự suy luận** — Nếu đổi thứ tự, đặt audit sau bộ giới hạn thì sao? Yêu cầu bị chặn ngay có thể kết thúc trước khi hàm audit được gọi. Chức năng chặn vẫn chạy, còn dấu vết quan trọng lại thiếu.

### Bản nào có A09? · bảng 57 và 61, tr. 86 và 91

Ngày 26/12, web 601c237 khớp 70/70 tệp nhưng chưa có auditLogin. Ngày 27/12, bản bf99eeb khớp 74/74 tệp. Mẫu 401 từ laptop khớp nhật ký EC2. Ca 429 có kết quả trong CI. Không thể lấy 74 trừ 70 để kết luận có bốn bản vá. Xem trang ôn 17.

## 11 · Hai người cùng mua, ai lấy món cuối?

**Thử đóng vai** — Một bạn làm khách A, một bạn làm khách B, bạn còn lại làm DB. Viết tồn kho bằng 1. Cho cả A và B đọc trước khi ai được ghi. Hai bạn sẽ cùng trả lời “đủ hàng”. Đó là lỗi tranh chấp giữa kiểm tra và cập nhật.

### BUG-61 · Đặt hàng phải giành được hàng trước

**Vì sao chỉ bọc giao dịch chưa đủ?** Giao dịch cho phép hoàn tác nhiều bước nếu có lỗi. Nếu quyết định “đủ” dựa trên dữ liệu cũ và bước ghi không kiểm tra lại, hai yêu cầu vẫn có thể cùng nghĩ mình được mua. Ràng buộc tồn không âm có thể chặn muộn mà không trả đúng lỗi nghiệp vụ.

**Đọc lại mã trang 4** — [createOrder](../../website/backend/src/services/order-service.ts#L74-L120) gộp các dòng cùng sản phẩm. gte nghĩa là lớn hơn hoặc bằng. Điều kiện đủ hàng nằm ngay trong lệnh trừ. Khi A đã lấy món cuối, lệnh của B không còn dòng thỏa điều kiện. B nhận lỗi thiếu hàng.

**Đổi đề** — Một đơn mua hai sản phẩm. Trừ món đầu thành công nhưng món sau hết. Nếu lỗi làm giao dịch thất bại, phần trừ đầu cũng được hoàn tác. Đây là lý do còn cần giao dịch bên cạnh điều kiện ghi.

### BUG-65 · Hủy đơn phải giành được quyền đổi trạng thái

**Lỗi** — Hai bên cùng đọc đơn còn chờ, cùng cộng lại 2 món. Kho đang 8 sẽ thành 12 dù ban đầu chỉ có 10.

**Vá** — [Khách hủy](../../website/backend/src/services/order-service.ts#L395-L419) và [quản trị cập nhật](../../website/backend/src/services/order-service.ts#L493-L519) kiểm tra trạng thái lúc ghi trong giao dịch. Chỉ bên đổi đơn sang CANCELLED thành công mới được cộng kho. Hủy là trạng thái cuối, không cho mở lại để hoàn thêm lần nữa.

### Tự chấm bằng dữ liệu thật · bảng 39, tr. 60

- Tồn 3, năm yêu cầu mua một món. Ba lần 201, hai lần 400 OUT_OF_STOCK. DB còn 0, có 3 đơn và 3 dòng hàng.
- Hai quản trị viên cùng hủy một đơn mua 2. Mỗi vòng một 200, một 409. Tồn 10 → 8 → 10, hoàn đúng một lần. Ca hai yêu cầu hủy của khách có kết quả 200 và 400.

**Câu chốt** — Đếm số thao tác thành công rồi đối chiếu đơn và tồn trong DB. Mã HTTP riêng lẻ chưa chứng minh kho đúng.

## 12 · Khi nào một kết quả cũ hết đáng tin?

**Vẽ hai cột** — Cột trái ghi “vừa thấy gì”, cột phải ghi “lần cuối biết chắc gì, lúc nào”. Sau OPEN rồi FILTERED, điền “chưa rõ” bên trái và “OPEN lúc đo trước” bên phải. Nếu chỉ lưu một cột, em sẽ phải xóa lịch sử hoặc nói sai về hiện tại.

### Thầy đổi một ký hiệu, em tính lại bộ đếm

O là OPEN, F là FILTERED, X là lỗi cả lượt, dấu gạch là lượt hợp lệ nhưng bỏ qua cổng này. Giả sử chưa qua 24 giờ. Dùng tay che kết quả bên phải rồi đếm từng bước theo [hàm cập nhật](../../scanner/scan.py#L159-L214).

- **O F F X F** → 0, 1, 2, 2, 3. Lượt lỗi không ghi state mới. Lần F cuối đủ ba quan sát hợp lệ nên báo lần xác nhận mở đã cũ.
- **O F F – F** → 0, 1, 2, 0, 1. Lần bỏ đo ghi not_measured và đặt lại bộ đếm. Không đủ ba lần F.
- **O F O** → 0, 1, 0. Đã xác nhận lại khả năng truy cập. Không có cơ sở nói dịch vụ từng dừng.
- **O F F CLOSED** → chỉ đến CLOSED mới có xác nhận đóng. Vẫn cần nhật ký riêng để biết có phải tiến trình dừng.

**Câu hỏi phụ** — Nếu mỗi ngày chỉ đo một lần? Với lần xác nhận cuối là OPEN, khi xử lý F, mã còn xét tuổi xác nhận. Đủ 24 giờ hoặc đủ ba lượt F theo mặc định đều có thể đánh dấu cũ. Không có lượt mới thì hàm này không tự chạy theo đồng hồ.

### Nếu cùng tên web nhưng hôm nay là máy khác?

[Nhận diện đích](../../scanner/scan.py#L92-L145) dùng IP cho địa chỉ trực tiếp và ghép tên chuẩn hóa với IPv4 khi dùng DNS. Nếu bỏ qua IP, khác biệt giữa hai máy dễ bị tính thành thay đổi trên một máy.

- DNS lỗi, có nhiều IPv4 khác nhau hoặc trả IP ngoài danh sách cho phép thì dừng, giữ mốc cũ. IP mới hợp lệ vẫn cần xác nhận đặt lại mốc cho tên đó. Hàng đợi cũ chưa xử lý xong có thể chặn việc đặt lại.
- [Bot](../../alerts/bot_listener.py) chỉ nhận IPv4 được phép. Kiểm tra cả nhóm chat lẫn người gửi, giới hạn 32 cổng, mặc định 3 yêu cầu mỗi 60 giây theo cặp nhóm và người. Không đưa token vào ảnh hay log.

**Tra cứu** — Bảng 58, tr. 87 và [các ca DNS, hàng đợi, quyền bot](../../scanner/tests/test_issue85.py).

## 13 · Cổng mở, ứng dụng vẫn có thể lỗi

**Thử giải thích từ ngoài vào** — TCP kết nối được → TLS xác minh danh tính máy chủ → HTTP trả mã phản hồi → API tự báo sức khỏe. Mỗi bước chỉ trả lời một câu hỏi. Chẳng hạn, Nginx vẫn nhận kết nối khi phía ứng dụng không sẵn sàng.

### Thí nghiệm 1 · Luật mạng thay đổi, dịch vụ vẫn chạy

[Lượt thử Security Group](../../evidence/TEST-02/issue-87/round3/README.md) dùng laptop ngoài AWS quan sát một dịch vụ tạm trên EC2. Giữ nguyên tiến trình, chỉ thay luật cho phép nguồn thử. Đọc bảng 55a, tr. 84 theo thứ tự.

- Cho phép → OPEN, ghi nhận ban đầu. Thu hồi luật → F lần một báo chưa rõ. F lần hai không đổi. F lần ba báo xác nhận cũ đã quá lâu.
- Cho phép lại → OPEN, báo đã quan sát được trở lại. Năm lượt, bốn tin. Lần thứ hai bị lọc không sinh sự kiện mới.

**Vì sao biết đã đổi luật?** Nhóm có lịch sử thao tác và cấu hình AWS để đối chiếu. Nếu chỉ có kết quả TCP, gói bị bỏ hoặc mất đường truyền đều có thể dẫn tới FILTERED. Trong lab, firewall trả reset còn có thể tạo CLOSED giống lúc dịch vụ dừng.

### Thí nghiệm 2 · HTTP thay đổi, cổng vẫn nhận kết nối

[Điểm HTTPS thử riêng](../../evidence/TEST-02/issue-87/round2/README.md) trên EC2 trả 200 → 503 → 200. Ở mỗi đợt, đối chiếu ba lần đọc với lịch sử, 18 dòng audit và hai tin lỗi, phục hồi. 503 là phản hồi HTTP có thật. Không suy ra cổng đóng hoặc web bán hàng chính bị gián đoạn.

**Đổi vị trí đo** — Web24 chạy giữa hai EC2 cùng VPC qua địa chỉ công cộng, khác subnet. Phép thử SG dùng laptop. Nguồn và đường đi khác nhau nên một nguồn truy cập được chưa đại diện cho mọi người dùng Internet.

### Vì sao bỏ A và A+?

[Chính sách hiện tại](../../scanner/risk_matrix.py) ưu tiên rà soát theo vai trò dự kiến. Cùng có hai cổng, 80 và 443 đều INFO, còn 443 và 5432 có một mục CRITICAL cần xem lại quyền truy cập dữ liệu. Số cổng không xác nhận dịch vụ thật, lỗ hổng hay mức an toàn tổng thể. Điểm A trong log cũ thuộc bản cũ.

## 14 · Mất điện hay mất tin, kiểm tra gì trước?

**Đặt ba tờ giấy cạnh nhau** — State là điều chương trình đang nhớ. Audit là nhật ký các bước. Hàng đợi là những tin còn phải xử lý. Ghi cùng một mã lượt lên state và audit để tập đối chiếu. Mã lượt đo khác mã sự kiện gửi tin.

### Nếu dừng giữa hai lần ghi

[Luồng lưu](../../scanner/scan.py) lấy khóa, đọc state, ghi intent vào audit, đo và tạo báo cáo. Sau đó sao lưu bản cũ, ghi tệp tạm, đồng bộ, thay state rồi xử lý gửi và lưu hàng đợi trước khi ghi committed. Xem bảng 56, tr. 85 cho bản mới.

- **Trước khi thay state** — Có thể đã có báo cáo mới nhưng state còn cũ. Kiểm tra failed hoặc intent và mã lượt. Không lấy báo cáo mới nhất làm bằng chứng đã lưu.
- **Sau khi thay state** — Nếu bước cuối lỗi, có thể thấy partial và last_scan_id trùng scan_id. Đọc lại hàng đợi trước khi quyết định phục hồi. Quay lui vội có thể gửi lại tin đã gửi.
- **Hết đĩa hoặc JSON hỏng** — Ngay cả dấu lỗi cũng có thể thiếu. Giữ bản lỗi để điều tra, kiểm tra bản sao và đối chiếu audit. Khóa ngăn ghi chồng. Thay tệp nguyên tử không gộp nhiều tệp thành một giao dịch. Chưa thử mất điện vật lý.

### Một sự cố, hai tin giống nhau

**Dự đoán** — Telegram đã nhận, phản hồi bị mất. Nếu không thử lại có thể bỏ mất tin trong ca máy chủ chưa nhận. Nếu thử lại có thể trùng. [Relay mới](../../alerts/web24_telegram.py) ghi mã sự kiện, lần thử và kết quả. Ca giả lập nhận hai lần cùng mã, phục hồi có mã mới. UUID giúp nhận ra trùng, không bắt Telegram tự loại trùng.

**Phân biệt hai cơ chế** — Hàng đợi scanner giữ riêng kênh chưa xác nhận. Nếu Telegram xong mà Discord lỗi, chỉ Discord cần thử lại. Nếu sau khi thử gửi vẫn vượt 100 mục, chương trình báo lỗi và giữ baseline đã lưu. Đây là ca kiểm thử, không khẳng định Discord thật đã nhận.

**Kết luận** — Khi dữ liệu còn nguyên, bộ chuyển tin tiếp tục chạy và kênh phục hồi, mục tiêu là gửi ít nhất một lần. Không bảo đảm đúng một lần hay người dùng đã đọc. Bản relay b51c2da được kiểm thử riêng, chưa thay bản EC2 của đợt đo.

## 15 · Thầy đổi số liệu, cả ba tự tính lại

**Cách tập** — Mỗi người chọn một câu ngoài phần mình. Che phần dưới mỗi tiêu đề, nói đáp án trong 30 giây rồi để bạn khác thay một dữ kiện. Chỉ đạt khi giải thích được vì sao kết quả đổi.

### 1 · Đủ 288 mốc, web có thể từng lỗi hai phút không?

Có. Đo lúc 10 giờ và 10 giờ 05. Lỗi từ phút 01 tới phút 03 nằm lọt giữa hai lượt. 288/288 cho biết đủ lịch trong cửa sổ 24 giờ. Hai mốc bổ sung giúp kiểm tra khoảng thời gian. Chưa chứng minh dịch vụ luôn sẵn sàng.

### 2 · Tại sao đo 8 ms mà mất hơn một phút mới báo?

Đợt A, chờ 45 giây rồi đo 0,008 giây. Phát hiện sau 45,008 giây. Đến lúc API xác nhận là 65,661 giây. Phần chênh 20,653 giây gồm lưu, chờ relay, xử lý và gửi. Muốn nói tới thiết bị phải có lần quan sát giao diện riêng (tr. 82).

**Đổi đề** — Nếu lỗi xuất hiện ngay sau lượt đo? Khi đúng lịch, không tồn hàng đợi và gửi được ngay, ngân sách tới API là 300 + 75 + 60 + 40 = 475 giây. Ba lần F có thể cần gần 900 giây chờ. HTTP 503 trong bài thử chỉ cần một mẫu. Khi mất mạng kéo dài, không có giới hạn chắc chắn tới thiết bị.

### 3 · Mười snapshot là năm mươi phút lịch sử?

Mười thời điểm chỉ có chín khoảng. Nếu mỗi lượt đều lưu thì 9 × 5 = 45 phút giữa bản đầu và cuối. Audit xoay ở 1 MiB và giữ hai bản cũ. Không suy ra số ngày cố định. Khôi phục ngoài máy khớp 296/296 tệp và 290 mốc, chưa phục hồi hệ điều hành hay bí mật bot (tr. 87).

### 4 · Phát hiện đúng 5/5 có nghĩa là biết mọi nguyên nhân?

Trong 30 cặp đủ điều kiện, phát hiện 5/5 thay đổi TCP, báo nhầm 0/25 cặp không đổi. Hai lượt F nằm ngoài mẫu số. Nếu gán mọi thay đổi cho tiến trình, chỉ 3/5 khớp. Phân biệt tín hiệu với nguyên nhân (tr. 88).

### 5 · Có thể nói hệ thống đã chạy trên 100 máy chưa?

Chưa. Một máy lưu 100 kết quả chia theo 1, 10 hay 100 nhóm chỉ đo chi phí lưu. AWS có hai máy đo và hai đích, 48 tác vụ hoàn tất, 84/336 quan sát xác định. 252 FILTERED không phải số timeout. Xem bảng 59a–59b, tr. 89.

## 16 · Thương — ALB có thật trên AWS chưa?

**Trả lời trong 20 giây** — Nhóm đã dựng và thử một ALB nội bộ ở Singapore. Bốn lượt đọc qua ALB đều nhận 200. Sau khi đối chiếu trạng thái đích, nhóm đã xóa tài nguyên thử. Khách vẫn vào Nginx trực tiếp. Xem bảng 62, tr. 92.

### Vẽ hai đường đi rồi yêu cầu bạn khác chỉ điểm khác nhau

- **Đường công khai** — Laptop → Internet → địa chỉ công khai của EC2 → Nginx HTTPS 443 → Express → PostgreSQL. Sau khi dọn, [năm lượt đọc](https://github.com/LVTIT/PBL4-517/blob/e0ae0bda0acc6e61f3060db0e4ab1c0709470d51/evidence/TEST-02/issue-83-final/after-cleanup.txt) đều nhận 200.
- **Đường thử** — Từ EC2 web → ALB nội bộ HTTP 80 → Nginx HTTPS 443 trên chính EC2 web. Chỉ dùng nội dung công khai. Nhóm bảo mật của ALB chỉ nhận từ một IPv4 riêng và chỉ gửi tới đích đã chỉ định.

**Một ALB, hai vùng, mấy máy đích?** Hai subnet ở hai vùng sẵn sàng cho phép đặt ALB trên hai vùng. Nhóm đích chỉ chứa một EC2. Đếm địa chỉ của ALB không cho biết có bao nhiêu bản ứng dụng. Muốn kết luận chuyển dự phòng cần dữ liệu về đích khác tiếp quản khi một đích không đáp ứng.

### Vì sao đích Unhealthy nhưng web vẫn trả 200?

- **23:01** — Đích trả 200 và điều kiện chấp nhận là 200. AWS báo Healthy.
- **23:02** — Chỉ điều kiện đổi thành 204. API vẫn trả 200. AWS báo mã 200 không khớp điều kiện và đánh dấu Unhealthy.
- **23:08** — Trả điều kiện về 200, AWS lại báo Healthy. Các giờ này là lúc đọc màn hình. Không dùng chúng làm thời gian chính xác để phát hiện lỗi.

**Câu hỏi phụ** — Khi mọi đích cùng không đạt, AWS vẫn có thể chuyển tiếp. Một trạng thái trên Console chưa cho biết khách đã thấy gì. Đối chiếu [tình trạng đích](https://github.com/LVTIT/PBL4-517/blob/e0ae0bda0acc6e61f3060db0e4ab1c0709470d51/evidence/TEST-02/issue-83-final/target.json), [bốn phản hồi](https://github.com/LVTIT/PBL4-517/blob/e0ae0bda0acc6e61f3060db0e4ab1c0709470d51/evidence/TEST-02/issue-83-final/alb.txt) và [CloudTrail](https://github.com/LVTIT/PBL4-517/blob/e0ae0bda0acc6e61f3060db0e4ab1c0709470d51/evidence/TEST-02/issue-83-final/cloudtrail.csv). Từ tạo đến xóa ALB là 807 giây, tức 13 phút 27 giây. Hóa đơn là nguồn xác định chi phí.

**Đổi vai** — Ninh giải thích vì sao FILTERED chưa chỉ ra lỗi cấu hình. Toàn phân biệt kiểm tra health với thử quyền xem đơn.

## 17 · Toàn — Làm sao chứng minh A09 trên EC2?

**Đề bài** — Có một phản hồi 401 ở laptop và nhiều dòng nhật ký trên máy chủ. Đâu là dòng thuộc đúng lần thử? Nếu hai yêu cầu cùng đến trong một giây thì ghép theo giờ có thể sai. Hãy chỉ ra ba mắt xích.

### 1 · Chốt đúng bản ứng dụng

Ngày 26/12, 601c237 khớp 70/70 tệp, chưa có auditLogin. Ngày 27/12, [phiếu phát hành](https://github.com/LVTIT/PBL4-517/blob/e0ae0bda0acc6e61f3060db0e4ab1c0709470d51/evidence/TEST-02/issue-83-final/release.json) ghi 36 tệp giao diện và 38 tệp backend của bf99eeb. API phiên bản trả đúng mã. Máy đo 24 giờ dùng gói khác. Đừng đổi phiên bản của các phép thử cũ theo bản vừa phát hành.

### 2 · Nối đúng phản hồi với nhật ký

[Đường đăng nhập](../../website/backend/src/routes/auth-routes.ts#L30-L36) gắn phần ghi nhận trước bộ giới hạn. [auditLogin](../../website/backend/src/middleware/login-audit.ts#L5-L29) đặt X-Request-Id, đăng ký lắng nghe lúc phản hồi kết thúc rồi chuyển tiếp. Nhờ vậy, hàm biết trạng thái cuối cùng kể cả khi một bước sau từ chối yêu cầu.

- [Máy khách](https://github.com/LVTIT/PBL4-517/blob/e0ae0bda0acc6e61f3060db0e4ab1c0709470d51/evidence/TEST-02/issue-83-final/public.txt) ghi 401 với mã bắt đầu bằng 203385ec. So toàn bộ mã trong hai tệp, không chỉ tám ký tự đầu.
- [Máy chủ](https://github.com/LVTIT/PBL4-517/blob/e0ae0bda0acc6e61f3060db0e4ab1c0709470d51/evidence/TEST-02/issue-83-final/login.json) ghi cùng requestId, auth.login_failed, mức info lúc 15:44:51,612 UTC, tương ứng 22:44:51,612 giờ Việt Nam. Bản trích đã bỏ IP nguồn.
- **Đổi giả thiết** — Nếu chuyển hàm ra sau bộ giới hạn, yêu cầu bị chặn sớm có thể không đi qua hàm. Chặn có thể vẫn đúng nhưng thiếu dấu vết vượt ngưỡng.

### 3 · Tách phạm vi kết luận

**Web công khai** có mẫu 401. Đăng xuất thiếu CSRF trả 403, có mã hợp lệ trả 200. **Môi trường riêng trên EC2** dùng dữ liệu giả và bản an toàn. **CI** kiểm tra cả 429 và kết quả trước, sau vá. **Windows** kiểm tra lại đơn và kho sau từng thao tác. Xem tr. 91, 93–94.

**Câu hỏi phụ** — Cùng trả 403 thì phân biệt lỗi nào? CSRF_INVALID thuộc bước đối chiếu yêu cầu với phiên. FORBIDDEN có thể do thiếu quyền trên đơn. Xem mã lỗi, danh tính và trạng thái dữ liệu.

## 18 · Ninh — Ba tin có chứng minh tự động?

**Trả lời ngắn** — Phải xem tin bắt nguồn từ đâu. Bốn phép thử dưới đây trả lời bốn câu hỏi khác nhau. Không cộng số tin của chúng rồi gọi tổng đó là số sự cố.

### 1 · Lịch chạy có đủ trong một ngày?

Web24 có 288 mốc chính cách nhau năm phút và hai mốc bổ sung. Hệ thống tiếp tục ở lượt 183 sau khi khởi động lại máy đo. Một sự cố diễn ra trọn giữa hai lượt có thể bị bỏ qua. Hai mốc thêm không thuộc mẫu số 288.

### 2 · Dịch vụ thử đổi trạng thái, máy có báo và phục hồi?

Hai đợt HTTPS riêng ngày 26/12 cho 200 → 503 → 200, mỗi đợt có tin lỗi và phục hồi. Đợt A tới API lần lượt mất 65,661 và 96,012 giây. Trang 82 tách chờ chu kỳ, đo, xử lý và gửi. API xác nhận khác với giao diện đã hiện hoặc người dùng đã đọc.

### 3 · Nếu mất khả năng kết nối, nguyên nhân là gì?

Kết quả từ laptop là OPEN → FILTERED → OPEN. Phải ghép với lịch sử đổi luật mạng mới biết nguyên nhân của ca này. Lúc xác nhận lại cùng cổng, sự kiện là SCAN_RECOVERED. Chưa đủ căn cứ gọi đây là cổng mới. Xem bảng 55a, tr. 84.

### 4 · Ngày 27/12, tại sao năm mốc chỉ có ba tin?

- **Mốc 0** tạo mốc so sánh. Mốc 1 không đổi. Tin 268 ghi lần đầu.
- **Mốc 2** thêm một cổng đang nghe. Mốc 3 giữ nguyên. Tin 269 ghi phần tăng.
- **Mốc 4** quay về tập ban đầu. Tin 270 ghi cổng vừa ngừng lắng nghe.

Nguồn là trạng thái hai socket thử trên cùng máy. Laptop phát lại ba sự kiện có mã. So [năm mốc](https://github.com/LVTIT/PBL4-517/blob/e0ae0bda0acc6e61f3060db0e4ab1c0709470d51/evidence/TEST-02/issue-83-final/events.jsonl) → [ba xác nhận API](https://github.com/LVTIT/PBL4-517/blob/e0ae0bda0acc6e61f3060db0e4ab1c0709470d51/evidence/TEST-02/issue-83-final/telegram.jsonl) → [ba tin trên Desktop](https://github.com/LVTIT/PBL4-517/blob/e0ae0bda0acc6e61f3060db0e4ab1c0709470d51/evidence/TEST-02/issue-83-final/desktop.jsonl). Màn hình chỉ hiện tới phút. Không tính độ trễ từ ba tin này. Đợt này chỉ dùng Telegram, chưa xác nhận Discord hay toàn tuyến tự động từ cổng mới ngoài Internet.

## 19 · Cả nhóm — Ba câu phản biện sát đề 517

**Bài thi thử sáu phút** — Mỗi người bốc một câu ngoài phần mình. Trong hai phút, nêu kết luận, mở đúng trang, giải thích cơ chế và chỉ ra một điều chưa chứng minh. Người nghe đổi một dữ kiện rồi yêu cầu trả lời lại.

### “Đề có ALB. Hiện tại khách hàng đi qua đâu?”

**Mở trang 92.** Khách vào Nginx qua HTTPS. ALB nội bộ từng có một đích, hai vùng và bốn yêu cầu kiểm tra thành công. Nhóm đã dọn bộ thử. Nếu thầy hỏi tại sao health sai mà trang chủ vẫn được, giải thích mã đích trả khác mã kiểm tra chấp nhận. Vẽ lại hai đường đi.

**Đổi dữ kiện** — Nếu có hai địa chỉ DNS, có kết luận hai backend chưa? Phải xem số máy đăng ký và trạng thái từng đích. Hai địa chỉ của ALB không trả lời câu hỏi đó.

### “Nhóm đã chứng minh bản vá trên đúng website chưa?”

**Mở trang 91, 93 và 94.** Chỉ ra bản web bf99eeb. Ghép một yêu cầu 401 với nhật ký. Phân biệt phần đã kiểm tra trên web công khai với ca dùng dữ liệu giả trên EC2 và CI. Bảng 64 phân loại mười nhóm rủi ro. A10 chưa có phép thử trực tiếp. Không tuyên bố đã kiểm thử đủ mọi lỗ hổng.

**Đổi dữ kiện** — Nếu khách bị từ chối nhưng tồn kho vẫn tăng, bản vá có đạt không? Không. Phải kiểm tra dữ liệu sau thao tác và đối chứng chủ đơn vẫn thao tác được. Bảng 63 cho biết kho còn 17 sau lần từ chối và về 18 sau lần hủy hợp lệ.

### “Vì sao không dùng ảnh Telegram để kết luận mọi thứ?”

**Mở trang 81–84 và 95.** Đọc tên sự kiện, mã, mốc nguồn và kênh nhận. Ca HTTPS trên AWS có lịch sử phát hiện, lỗi và phục hồi. Ba tin ngày 27/12 là phát lại. Một ảnh nhận tin thiếu dữ liệu đầu vào không chứng minh được cơ chế nào đã kích hoạt.

**Tự chấm** — Mỗi câu được một điểm cho từng phần đúng trong bốn phần ở đầu trang. Điểm chỉ dùng để chọn nội dung cần ôn. Cả ba phải tự giải thích được một đoạn mã và nhận phản hồi trực tiếp từ bạn cùng nhóm.
