import re
from dataclasses import dataclass
from typing import Optional

from utils import ParseError, parse_syslog_timestamp

RFC3164_RE = re.compile(
    r"^<(\d+)>"
    r"(\w{3}\s+\d{1,2}\s+\d{2}:\d{2}:\d{2})\s+"
    r"(\S+)\s+"
    r"(.+)$"
)


@dataclass
class SyslogMessage:
    priority: int
    timestamp_str: str
    hostname: str
    message: str

    @classmethod
    def parse(cls, line: str) -> "SyslogMessage":
        line = line.strip()
        if not line:
            raise ParseError("empty syslog line")
        match = RFC3164_RE.match(line)
        if not match:
            raise ParseError(f"invalid RFC 3164 syslog: {line[:80]}")
        pri = int(match.group(1))
        return cls(
            priority=pri,
            timestamp_str=match.group(2),
            hostname=match.group(3),
            message=match.group(4),
        )

    @property
    def timestamp_iso(self) -> str:
        return parse_syslog_timestamp(self.timestamp_str)
