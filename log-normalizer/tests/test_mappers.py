import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJECT_ROOT = ROOT.parent
sys.path.insert(0, str(ROOT))

from detector import detect_format, map_line  # noqa: E402
from mappers.json_mapper import map_json_line  # noqa: E402
from mappers.syslog_mapper import map_syslog_line  # noqa: E402
from utils import serialize_record  # noqa: E402


def load_sample(relative: str) -> str:
    path = PROJECT_ROOT / relative
    text = path.read_text(encoding="utf-8").strip()
    if relative.endswith(".json"):
        return json.dumps(json.loads(text), separators=(",", ":"))
    return text


def record_dict(line: str) -> dict:
    record = map_line(line)
    return json.loads(serialize_record(record))


class TestJsonMapper(unittest.TestCase):
    def test_sample_1_matches_expected(self):
        line = load_sample("samples/json/sample-1.json")
        result = record_dict(line)
        self.assertEqual(result["@timestamp"], "2026-02-14T14:22:10.883Z")
        self.assertEqual(result["event.type"], "start")
        self.assertEqual(result["event.category"], "authentication")
        self.assertEqual(result["event.outcome"], "success")
        self.assertEqual(result["source.ip"], "10.0.50.42")
        self.assertEqual(result["user.name"], "jsmith")
        self.assertEqual(result["host.name"], "dc01.contoso.local")
        self.assertEqual(result["log.level"], "info")
        self.assertEqual(result["message"], "An account was successfully logged on.")

    def test_sample_2_matches_expected(self):
        line = load_sample("samples/json/sample-2.json")
        result = record_dict(line)
        self.assertEqual(result["@timestamp"], "2026-02-14T15:45:33.221Z")
        self.assertEqual(result["event.type"], "start")
        self.assertEqual(result["event.category"], "authentication")
        self.assertEqual(result["event.outcome"], "failure")
        self.assertEqual(result["source.ip"], "10.99.0.55")
        self.assertEqual(result["user.name"], "admin")
        self.assertEqual(result["host.name"], "dc01.contoso.local")
        self.assertEqual(result["message"], "An account failed to log on.")

    def test_sample_3_process_creation(self):
        line = load_sample("samples/json/sample-3.json")
        result = record_dict(line)
        self.assertEqual(result["@timestamp"], "2026-02-14T16:06:51.064Z")
        self.assertEqual(result["event.type"], "start")
        self.assertEqual(result["event.category"], "process")
        self.assertEqual(result["event.outcome"], "success")
        self.assertEqual(result["user.name"], "DC01$")
        self.assertEqual(result["host.name"], "dc01.contoso.local")
        self.assertEqual(result["message"], "A new process has been created.")


class TestSyslogMapper(unittest.TestCase):
    def test_sample_1_auth_success(self):
        line = load_sample("samples/syslog/sample-1.log")
        result = record_dict(line)
        self.assertEqual(result["event.type"], "start")
        self.assertEqual(result["event.category"], "authentication")
        self.assertEqual(result["event.outcome"], "success")
        self.assertEqual(result["source.ip"], "10.0.50.42")
        self.assertEqual(result["user.name"], "jsmith")
        self.assertEqual(result["host.name"], "192.168.1.1")
        self.assertEqual(
            result["message"], "An account was successfully logged on"
        )

    def test_sample_2_auth_failure(self):
        line = load_sample("samples/syslog/sample-2.log")
        result = record_dict(line)
        self.assertEqual(result["event.type"], "start")
        self.assertEqual(result["event.category"], "authentication")
        self.assertEqual(result["event.outcome"], "failure")
        self.assertEqual(result["source.ip"], "10.99.0.55")
        self.assertEqual(result["user.name"], "admin")
        self.assertEqual(result["message"], "An account failed to log on")

    def test_sample_3_network_traffic(self):
        line = load_sample("samples/syslog/sample-3.log")
        result = record_dict(line)
        self.assertEqual(result["event.type"], "allowed")
        self.assertEqual(result["event.category"], "network")
        self.assertEqual(result["event.outcome"], "success")
        self.assertEqual(result["source.ip"], "192.168.1.100")
        self.assertEqual(result["user.name"], "jdoe")
        self.assertEqual(result["message"], "Connection allowed")


class TestExpectedOutput(unittest.TestCase):
    def test_expected_ndjson_lines(self):
        expected_path = PROJECT_ROOT / "expected" / "sample-output.ndjson"
        expected_lines = [
            json.loads(line)
            for line in expected_path.read_text(encoding="utf-8").strip().splitlines()
        ]
        sample_lines = [
            load_sample("samples/json/sample-1.json"),
            load_sample("samples/json/sample-2.json"),
        ]
        for expected, sample in zip(expected_lines, sample_lines):
            self.assertEqual(record_dict(sample), expected)


class TestFormatDetection(unittest.TestCase):
    def test_detect_json(self):
        self.assertEqual(detect_format('{"System":{}}'), "json")

    def test_detect_syslog(self):
        self.assertEqual(detect_format("<134>Dec 05 10:30:45 host msg"), "syslog")


if __name__ == "__main__":
    unittest.main()
