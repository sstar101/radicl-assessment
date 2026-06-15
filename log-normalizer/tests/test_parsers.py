import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from parsers.cef import CefMessage  # noqa: E402
from parsers.syslog import SyslogMessage  # noqa: E402
from parsers.win_event import WinEvent  # noqa: E402
from utils import ParseError  # noqa: E402


class TestSyslogParser(unittest.TestCase):
    def test_parse_rfc3164(self):
        line = "<134>Dec 05 10:30:45 192.168.1.1 CEF:0|Microsoft|Windows|10.0|4624|An account was successfully logged on|1|src=10.0.50.42"
        msg = SyslogMessage.parse(line)
        self.assertEqual(msg.priority, 134)
        self.assertEqual(msg.timestamp_str, "Dec 05 10:30:45")
        self.assertEqual(msg.hostname, "192.168.1.1")
        self.assertTrue(msg.message.startswith("CEF:"))

    def test_invalid_syslog_raises(self):
        with self.assertRaises(ParseError):
            SyslogMessage.parse("not syslog")


class TestCefParser(unittest.TestCase):
    def test_parse_extensions(self):
        cef = CefMessage.parse(
            "CEF:0|Microsoft|Windows|10.0|4624|An account was successfully logged on|1|"
            "src=10.0.50.42 suser=jsmith msg=An account was successfully logged on act=allow outcome=success"
        )
        self.assertIsNotNone(cef)
        assert cef is not None
        self.assertEqual(cef.signature_id, "4624")
        self.assertEqual(cef.get("src"), "10.0.50.42")
        self.assertEqual(cef.get("suser"), "jsmith")
        self.assertEqual(cef.get("act"), "allow")
        self.assertEqual(cef.get("outcome"), "success")


class TestWinEventParser(unittest.TestCase):
    def test_parse_valid_json(self):
        event = WinEvent.parse('{"System":{"EventID":4624,"TimeCreated":"2026-02-14T14:22:10.8831200Z","Computer":"dc01.contoso.local"},"EventData":{"TargetUserName":"jsmith"},"RenderingInfo":{"Keywords":["Audit Success"]}}')
        self.assertEqual(event.event_id, 4624)
        self.assertEqual(event.computer, "dc01.contoso.local")
        self.assertEqual(event.keywords, ["Audit Success"])

    def test_invalid_json_raises(self):
        with self.assertRaises(ParseError):
            WinEvent.parse("{invalid")


if __name__ == "__main__":
    unittest.main()
