"""Review priorities for the group's public web policy, not vulnerability scores."""
from typing import NamedTuple


class RiskProfile(NamedTuple):
    severity: str
    recommendation: str


DATABASE = RiskProfile("CRITICAL", "Đối chiếu quyền truy cập dữ liệu và giới hạn nguồn kết nối.")
BACKEND = RiskProfile("HIGH", "Kiểm tra dịch vụ nội bộ và cấu hình reverse proxy.")
LEGACY = RiskProfile("HIGH", "Xác minh giao thức và yêu cầu mã hóa.")
ADMIN = RiskProfile("MEDIUM", "Kiểm tra giới hạn nguồn truy cập quản trị.")
WEB = RiskProfile("INFO", "Đối chiếu chính sách web, chuyển hướng HTTPS và chứng chỉ riêng.")
UNKNOWN = RiskProfile("LOW", "Đối chiếu tiến trình bằng `netstat -tlpn` hoặc `ss -tlpn` trên máy chủ.")

PORT_RISK_MAP = {
    **dict.fromkeys((5432, 3306, 6379, 27017), DATABASE),
    **dict.fromkeys((3000, 8000, 8080), BACKEND),
    **dict.fromkeys((21, 23), LEGACY),
    **dict.fromkeys((22, 3389), ADMIN),
    **dict.fromkeys((80, 443), WEB),
}


def assess_port(port: int, banner: str | None = None) -> RiskProfile:
    """A banner is untrusted evidence, not confirmation of access policy."""
    return PORT_RISK_MAP.get(port, UNKNOWN)
