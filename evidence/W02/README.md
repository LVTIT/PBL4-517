# Triển khai KEVILO và nguồn hình

Refs #17. Related to #18, #86. Mục lục dùng lại ảnh gốc theo đợt,
tránh gán địa chỉ hoặc phiên bản cũ cho máy hiện tại. Khi đưa vào báo cáo,
che địa chỉ, định danh tài khoản và chi tiết kết nối trên bản sao.

| Bước | Tài liệu thực hiện | Bằng chứng gốc |
|---|---|---|
| Khởi tạo máy | [EC2](../../docs/aws/ec2-launch.md) | [Running](../AWS-02/01-ec2-running.png), [SSH](../AWS-02/03-ssh-success.png) |
| Chuẩn bị môi trường | [Ubuntu, Node và PostgreSQL](../../docs/aws/ec2-web-environment.md) | [Phiên bản và trạng thái](../AWS-03/README.md) |
| Build và chạy ứng dụng | [Quy trình website](../../website/README.md), [triển khai đầu](../../docs/aws/ec2-deployment-review.md) | [Trang chủ](../WEB-04/07-browser-home.png), [kích hoạt bản tháng 10](../UI-01/ec2-checkout-phone-20261019/README.md) |
| Nginx, TLS và systemd | [HTTPS](../../docs/aws/ec2-eip-https.md), [unit](../../docs/aws/pbl4-backend.service) | [Nginx](../AWS-02/05-nginx-status.png), [dịch vụ và reboot](../LINUX-02/README.md) |
| Đối chiếu 23/12 | [Máy web và máy giám sát](../TEST-02/issue-86/README.md) | [Biên bản log](../LINUX-03/README.md) |

Môi trường web hiện dùng Nginx phục vụ frontend và proxy /api/ về backend
trên loopback. Sau thay đổi, đối chiếu đúng bản triển khai, kiểm tra Nginx,
dịch vụ, HTTPS và health trước khi xác nhận. Các bước lịch sử không phải lệnh
triển khai lại tự động.
