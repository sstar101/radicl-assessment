from dataclasses import dataclass
from typing import Optional


@dataclass
class NormalizedRecord:
    timestamp: str
    event_type: str
    event_category: str
    event_outcome: str
    message: str
    source_ip: Optional[str] = None
    user_name: Optional[str] = None
    host_name: Optional[str] = None
    log_level: Optional[str] = None
