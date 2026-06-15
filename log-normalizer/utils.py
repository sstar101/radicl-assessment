import json
from datetime import datetime, timezone
from typing import Any, Optional

from schema import NormalizedRecord

SENTINEL_VALUES = frozenset({"-", "S-1-0-0"})


def omit_sentinel(val: Any) -> Optional[str]:
    if val is None:
        return None
    s = str(val).strip()
    if not s or s in SENTINEL_VALUES:
        return None
    return s


def normalize_timestamp(iso_str: str) -> str:
    """Parse ISO 8601 timestamp and emit millisecond UTC."""
    s = iso_str.strip()
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    dt = datetime.fromisoformat(s)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    else:
        dt = dt.astimezone(timezone.utc)
    ms = int(dt.microsecond / 1000)
    return dt.strftime("%Y-%m-%dT%H:%M:%S") + f".{ms:03d}Z"


def parse_syslog_timestamp(ts_str: str) -> str:
    """Parse RFC 3164 timestamp (MMM dd HH:mm:ss) assuming current year."""
    try:
        now = datetime.now(timezone.utc)
        dt = datetime.strptime(ts_str.strip(), "%b %d %H:%M:%S")
        dt = dt.replace(year=now.year, tzinfo=timezone.utc)
        return dt.strftime("%Y-%m-%dT%H:%M:%S.000Z")
    except ValueError:
        return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")


def map_log_level(level: Any) -> Optional[str]:
    if level is None:
        return None
    if isinstance(level, int):
        return map_syslog_priority(level)
    s = str(level).strip().lower()
    mapping = {
        "information": "info",
        "info": "info",
        "warning": "warning",
        "warn": "warning",
        "error": "error",
        "critical": "error",
    }
    return mapping.get(s, s if s in ("info", "warning", "error") else "info")


def map_syslog_priority(pri: int) -> str:
    """Map syslog PRI severity (lower 3 bits) to log level string."""
    severity = pri & 0x07
    if severity <= 2:
        return "error"
    if severity <= 4:
        return "warning"
    return "info"


def map_cef_severity(severity: Any) -> Optional[str]:
    try:
        sev = int(severity)
    except (TypeError, ValueError):
        return "info"
    if sev <= 3:
        return "error"
    if sev <= 5:
        return "warning"
    return "info"


def serialize_record(record: NormalizedRecord) -> str:
    data: dict[str, str] = {
        "@timestamp": record.timestamp,
        "event.type": record.event_type,
        "event.category": record.event_category,
        "event.outcome": record.event_outcome,
        "message": record.message,
    }
    if record.source_ip:
        data["source.ip"] = record.source_ip
    if record.user_name:
        data["user.name"] = record.user_name
    if record.host_name:
        data["host.name"] = record.host_name
    if record.log_level:
        data["log.level"] = record.log_level
    return json.dumps(data, separators=(",", ":"))


class ParseError(Exception):
    pass
