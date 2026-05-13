from __future__ import annotations

from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from urllib.request import urlopen
import json
import unittest


@dataclass(frozen=True)
class HealthPayload:
    service: str
    status: str
    version: str


class HealthHandler(BaseHTTPRequestHandler):
    service_name = "container-health-service"
    service_version = "0.1.0"

    def do_GET(self) -> None:
        if self.path != "/health":
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"not found\n")
            return
        payload = HealthPayload(self.service_name, "ok", self.service_version)
        body = json.dumps(payload.__dict__, sort_keys=True).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: object) -> None:
        return


def fetch_health(port: int, timeout_seconds: float = 2.0) -> dict[str, str]:
    with urlopen(f"http://127.0.0.1:{port}/health", timeout=timeout_seconds) as response:
        return json.loads(response.read().decode("utf-8"))


class HealthServiceTests(unittest.TestCase):
    def test_health_endpoint_answers_on_ephemeral_port(self) -> None:
        server = ThreadingHTTPServer(("127.0.0.1", 0), HealthHandler)
        port = int(server.server_address[1])
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            payload = fetch_health(port)
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)
        self.assertEqual(payload["status"], "ok")
        self.assertEqual(payload["service"], "container-health-service")
        self.assertNotIn("secret", payload)


if __name__ == "__main__":
    unittest.main()