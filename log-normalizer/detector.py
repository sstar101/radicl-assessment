from mappers.json_mapper import map_json_line
from mappers.syslog_mapper import map_syslog_line
from utils import ParseError

FORMAT_JSON = "json"
FORMAT_SYSLOG = "syslog"


def detect_format(line: str) -> str:
    stripped = line.strip()
    if not stripped:
        raise ParseError("empty line")
    if stripped.startswith("{"):
        return FORMAT_JSON
    return FORMAT_SYSLOG


def map_line(line: str) -> "NormalizedRecord":
    from schema import NormalizedRecord

    fmt = detect_format(line)
    if fmt == FORMAT_JSON:
        return map_json_line(line)
    return map_syslog_line(line)
