import re

from parsers.cef import CefMessage
from parsers.syslog import SyslogMessage
from schema import NormalizedRecord
from utils import map_cef_severity, map_syslog_priority, omit_sentinel

AUTH_TYPE_KEYWORDS = re.compile(
    r"logon|login|logged on|failed to log on|authentication",
    re.IGNORECASE,
)
AUTH_CATEGORY_KEYWORDS = re.compile(
    r"logon|login|auth|authentication",
    re.IGNORECASE,
)
NETWORK_KEYWORDS = re.compile(
    r"connection|traffic|TRAFFIC",
    re.IGNORECASE,
)


def _is_auth_related(text: str, cef: CefMessage | None) -> bool:
    if AUTH_TYPE_KEYWORDS.search(text):
        return True
    if cef and cef.signature_id in ("4624", "4625", "4634", "4647", "4648"):
        return True
    if cef and cef.extensions.get("class", "").lower() == "authentication":
        return True
    return False


def map_event_type(text: str, cef: CefMessage | None) -> str:
    if _is_auth_related(text, cef):
        return "start"
    if cef:
        act = (cef.get("act") or "").lower()
        if act == "allow":
            return "allowed"
        if act in ("deny", "denied"):
            return "denied"
    return "info"


def map_event_category(text: str, cef: CefMessage | None) -> str:
    if cef and cef.signature_id in ("4624", "4625", "4634", "4647", "4648"):
        return "authentication"
    if AUTH_CATEGORY_KEYWORDS.search(text):
        return "authentication"
    if cef and cef.signature_id.upper() == "TRAFFIC":
        return "network"
    if cef and cef.extensions.get("class", "").lower() == "traffic":
        return "network"
    if NETWORK_KEYWORDS.search(text):
        return "network"
    return "host"


def map_event_outcome(text: str, cef: CefMessage | None) -> str:
    if cef and cef.get("outcome"):
        outcome = (cef.get("outcome") or "").lower()
        if outcome == "success":
            return "success"
        if outcome == "failure":
            return "failure"
    lower = text.lower()
    if any(k in lower for k in ("success", "allow", "audit success", "allowed")):
        return "success"
    if any(k in lower for k in ("failure", "deny", "denied", "audit failure", "failed")):
        return "failure"
    return "unknown"


def map_syslog_line(line: str) -> NormalizedRecord:
    syslog = SyslogMessage.parse(line)
    cef = CefMessage.parse(syslog.message)

    text = syslog.message
    if cef:
        text = " ".join(
            filter(
                None,
                [cef.name, cef.get("msg"), syslog.message],
            )
        )

    source_ip = omit_sentinel(cef.get("src") if cef else None)
    user_name = omit_sentinel(cef.get("suser") if cef else None)
    host_name = omit_sentinel(syslog.hostname)

    if cef:
        log_level = map_cef_severity(cef.severity) or map_syslog_priority(syslog.priority)
        message = cef.get("msg") or cef.name or syslog.message
    else:
        log_level = map_syslog_priority(syslog.priority)
        message = syslog.message

    return NormalizedRecord(
        timestamp=syslog.timestamp_iso,
        event_type=map_event_type(text, cef),
        event_category=map_event_category(text, cef),
        event_outcome=map_event_outcome(text, cef),
        message=message,
        source_ip=source_ip,
        user_name=user_name,
        host_name=host_name,
        log_level=log_level,
    )
