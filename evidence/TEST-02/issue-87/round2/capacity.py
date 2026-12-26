"""One local worker and one waiting job. No external endpoints or messages."""
from concurrent.futures import ThreadPoolExecutor
import datetime
import http.client
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import threading
import time

capacity = threading.BoundedSemaphore(1)
occupied = threading.Event()
release = threading.Event()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        if not capacity.acquire(blocking=False):
            self.send_error(503, "Worker busy")
            return
        try:
            if self.path == "/work":
                occupied.set()
                if not release.wait(5):
                    raise RuntimeError("Test job timeout")
            self.send_response(200)
            self.end_headers()
        finally:
            capacity.release()


def request(server, path):
    client = http.client.HTTPConnection(*server.server_address, timeout=6)
    try:
        client.request("GET", path)
        response = client.getresponse()
        response.read()
        return response.status
    finally:
        client.close()


def main():
    print(datetime.datetime.now().astimezone().isoformat())
    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            with ThreadPoolExecutor(max_workers=1) as pool:
                for trial in range(3):
                    release.clear()
                    occupied.clear()
                    before = request(server, "/health")
                    job = pool.submit(request, server, "/work")
                    try:
                        assert occupied.wait(2)
                        start = time.perf_counter_ns()
                        busy = request(server, "/health")
                        elapsed = time.perf_counter_ns() - start
                    finally:
                        release.set()
                    assert job.result() == 200
                    after = request(server, "/health")
                    assert (before, busy, after) == (200, 503, 200)
                    print(json.dumps(dict(trial=trial+1, capacity=1, active_jobs=1,
                                          statuses=[before, busy, after], busy_request_ns=elapsed)))
        finally:
            server.shutdown()


if __name__ == "__main__":
    main()
