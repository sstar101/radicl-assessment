import json
import socket
import subprocess
import sys
import time
import unittest
from io import StringIO
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJECT_ROOT = ROOT.parent
sys.path.insert(0, str(ROOT))

from server import handle_connection  # noqa: E402
from utils import ParseError  # noqa: E402
from detector import map_line  # noqa: E402


def load_sample(relative: str) -> str:
    path = PROJECT_ROOT / relative
    text = path.read_text(encoding="utf-8").strip()
    if relative.endswith(".json"):
        return json.dumps(json.loads(text), separators=(",", ":"))
    return text


class TestMalformedInput(unittest.TestCase):
    def test_truncated_json_raises(self):
        with self.assertRaises(ParseError):
            map_line("{")

    def test_garbage_syslog_raises(self):
        with self.assertRaises(ParseError):
            map_line("not valid input at all")


class TestTcpRoundTrip(unittest.TestCase):
    def test_handle_connection_writes_ndjson(self):
        sample = load_sample("samples/json/sample-1.json") + "\n"
        server_sock, client_sock = socket.socketpair()
        try:
            client_sock.sendall(sample.encode("utf-8"))
            client_sock.close()
            out = StringIO()
            handle_connection(server_sock, out)
            result = json.loads(out.getvalue().strip())
            self.assertEqual(result["user.name"], "jsmith")
            self.assertEqual(result["event.outcome"], "success")
        finally:
            server_sock.close()


class TestLiveServer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.port = 15044
        cls.proc = subprocess.Popen(
            [sys.executable, str(ROOT / "main.py"), "--port", str(cls.port)],
            cwd=str(ROOT),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
        )
        time.sleep(0.5)

    @classmethod
    def tearDownClass(cls):
        cls.proc.terminate()
        cls.proc.wait(timeout=5)

    def _send(self, payload: str) -> dict:
        with socket.create_connection(("127.0.0.1", self.port), timeout=5) as sock:
            sock.sendall((payload + "\n").encode("utf-8"))
            sock.shutdown(socket.SHUT_WR)
        line = self.proc.stdout.readline()
        self.assertTrue(line.strip(), "no output written to stdout")
        return json.loads(line.strip())

    def test_json_over_tcp(self):
        line = load_sample("samples/json/sample-1.json")
        result = self._send(line)
        self.assertEqual(result["user.name"], "jsmith")

    def test_syslog_over_tcp(self):
        line = load_sample("samples/syslog/sample-3.log")
        result = self._send(line)
        self.assertEqual(result["event.type"], "allowed")
        self.assertEqual(result["event.category"], "network")


if __name__ == "__main__":
    unittest.main()
