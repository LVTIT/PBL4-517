"""Compare one synthetic checkout request before and after TLS in memory."""
import json
from pathlib import Path
import ssl
import subprocess
import tempfile


HOST = 'localhost'
ADDRESS = '123 Đường Demo'
ORDER = {
    'items': [{'productId': '10000000-0000-4000-8000-000000000001', 'quantity': 1}],
    'shippingAddress': ADDRESS,
    'guestInfo': {'name': 'Khách Demo', 'email': 'a02@example.invalid', 'phone': '0000000000'},
}


def sample_request():
    body = json.dumps(ORDER, ensure_ascii=False).encode('utf-8')
    headers = (f'POST /api/orders HTTP/1.1\r\nHost: {HOST}\r\n'
               f'Content-Type: application/json\r\nContent-Length: {len(body)}\r\n\r\n')
    return headers.encode('ascii') + body


def make_certificate(directory):
    """The demo client trusts this ephemeral local certificate for one run."""
    cert, key = directory / 'cert.pem', directory / 'key.pem'
    subprocess.run([
        'openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-days', '1',
        '-subj', f'/CN={HOST}', '-addext', f'subjectAltName=DNS:{HOST}',
        '-addext', 'basicConstraints=critical,CA:FALSE',
        '-addext', 'keyUsage=critical,digitalSignature',
        '-addext', 'extendedKeyUsage=serverAuth',
        '-keyout', str(key), '-out', str(cert),
    ], check=True, capture_output=True, timeout=30)
    return cert, key


def compare_transport(cert, key, hostname=HOST):
    client_context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    client_context.load_verify_locations(cafile=str(cert))
    server_context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    server_context.load_cert_chain(cert, key)
    client_in, client_out = ssl.MemoryBIO(), ssl.MemoryBIO()
    server_in, server_out = ssl.MemoryBIO(), ssl.MemoryBIO()
    client = client_context.wrap_bio(client_in, client_out, server_hostname=hostname)
    server = server_context.wrap_bio(server_in, server_out, server_side=True)

    # Move handshake records between these two endpoints only.
    while True:
        for endpoint in (client, server):
            try:
                endpoint.do_handshake()
            except ssl.SSLWantReadError:
                pass
        if not client_out.pending and not server_out.pending:
            break
        server_in.write(client_out.read())
        client_in.write(server_out.read())

    request = sample_request()
    client.write(request)
    record = client_out.read()
    server_in.write(record)
    received = server.read()
    marker = ADDRESS.encode('utf-8')
    if not record or marker not in request or marker in record or received != request:
        raise ValueError('Dữ liệu quan sát hoặc đối chứng đầu nhận không khớp.')
    return client.version(), record


def main():
    try:
        with tempfile.TemporaryDirectory() as temp:
            cert, key = make_certificate(Path(temp))
            version, record = compare_transport(cert, key)
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        print(f'Chưa xác minh được TLS ({type(exc).__name__}). Kiểm tra Python và lệnh openssl (1.1.1+).')
        return 2
    print(f'HTTP (mẫu giả lập): POST /api/orders, shippingAddress = {ADDRESS}')
    print(f'HTTPS (TLS thật trong bộ nhớ): {version}; chứng chỉ khớp {HOST}.')
    print(f'Bản ghi TLS ({len(record)} byte), mẫu dạng hex: {record[:20].hex(" ")} …')
    print('Đã kiểm tra toàn bộ bản ghi: không thấy địa chỉ dạng văn bản.')
    print(f'Phía nhận giải mã đúng toàn bộ yêu cầu, gồm địa chỉ: {ADDRESS}.')
    print('Đối chứng đặt đơn trên KEVILO: xem evidence/A02-78/README.md.')
    return 0
