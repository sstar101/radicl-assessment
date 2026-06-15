from parsers.win_event import WinEvent
from schema import NormalizedRecord
from utils import map_log_level, normalize_timestamp, omit_sentinel


def map_event_type(event_id: int | None) -> str:
    if event_id is None:
        return "info"
    if event_id in (4624, 4648, 4625, 4688):
        return "start"
    if event_id in (4634, 4647, 4689):
        return "end"
    if 4720 <= event_id <= 4767:
        return "info"
    return "info"


def map_event_category(event_id: int | None) -> str:
    if event_id is None:
        return "host"
    if event_id in (4624, 4625, 4634, 4647, 4648):
        return "authentication"
    if event_id in (4688, 4689):
        return "process"
    if 4720 <= event_id <= 4767:
        return "host"
    return "host"


def map_event_outcome(keywords: list[str]) -> str:
    joined = " ".join(keywords).lower()
    if "audit success" in joined:
        return "success"
    if "audit failure" in joined:
        return "failure"
    return "unknown"


def map_win_event(event: WinEvent) -> NormalizedRecord:
    event_id = event.event_id
    event_data = event.event_data

    timestamp = normalize_timestamp(event.time_created or "")
    source_ip = omit_sentinel(event_data.get("IpAddress")) or omit_sentinel(
        event.openwec_ip
    )
    user_name = omit_sentinel(event_data.get("TargetUserName")) or omit_sentinel(
        event_data.get("SubjectUserName")
    )
    host_name = omit_sentinel(event.computer)
    log_level = map_log_level(event.rendering_level)
    message = event.rendering_message or "Windows event"

    return NormalizedRecord(
        timestamp=timestamp,
        event_type=map_event_type(event_id),
        event_category=map_event_category(event_id),
        event_outcome=map_event_outcome(event.keywords),
        message=message,
        source_ip=source_ip,
        user_name=user_name,
        host_name=host_name,
        log_level=log_level,
    )


def map_json_line(line: str) -> NormalizedRecord:
    event = WinEvent.parse(line)
    return map_win_event(event)
