import json
from pathlib import Path
import ssl
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import transport


class CheckoutTransportTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(directory.cleanup)
        cls.cert, cls.key = transport.make_certificate(Path(directory.name))

    def test_same_order_crosses_verified_tls(self):
        headers, body = transport.sample_request().split(b'\r\n\r\n', 1)
        self.assertIn(f'Content-Length: {len(body)}'.encode(), headers)
        self.assertEqual(json.loads(body), transport.ORDER)
        version, record = transport.compare_transport(self.cert, self.key)
        self.assertIn(version, ('TLSv1.2', 'TLSv1.3'))
        self.assertNotIn(transport.ADDRESS.encode(), record)

    def test_wrong_hostname_is_rejected(self):
        with self.assertRaises(ssl.SSLCertVerificationError):
            transport.compare_transport(self.cert, self.key, hostname='other.invalid')
