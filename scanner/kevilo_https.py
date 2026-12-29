"""Fixed KEVILO HTTPS check shared by the bounded study and continuous monitor."""
import http.client
import json
import ssl

HOST = "52.221.157.206"


def health():
    # HTTPSConnection checks the certificate and never follows redirects.
    conn = http.client.HTTPSConnection(HOST, timeout=8, context=ssl.create_default_context())
    try:
        conn.request("GET", "/api/health")
        response = conn.getresponse()
        if response.status != 200:
            return f"http_{response.status}"
        body = json.loads(response.read(4097))
        data = body.get("data") if isinstance(body, dict) else None
        if isinstance(data, dict) and data.get("status") == "ok" and data.get("database") == "connected":
            return "ok"
        return "unexpected_body"
    except ssl.SSLCertVerificationError:
        return "certificate_error"
    except ssl.SSLError:
        return "tls_error"
    except (OSError, http.client.HTTPException):
        return "connection_error"
    except (ValueError, RecursionError):
        return "invalid_json"
    finally:
        conn.close()
