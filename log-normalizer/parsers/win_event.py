import json
import re
from dataclasses import dataclass
from typing import Any, Optional

from utils import ParseError


@dataclass
class WinEvent:
    raw: dict[str, Any]

    @classmethod
    def parse(cls, line: str) -> "WinEvent":
        line = line.strip()
        if not line:
            raise ParseError("empty JSON line")
        try:
            data = json.loads(line)
        except json.JSONDecodeError as e:
            raise ParseError(f"invalid JSON: {e}") from e
        if not isinstance(data, dict):
            raise ParseError("JSON root must be an object")
        return cls(raw=data)

    def _get(self, *keys: str) -> Any:
        cur: Any = self.raw
        for key in keys:
            if not isinstance(cur, dict):
                return None
            cur = cur.get(key)
        return cur

    @property
    def event_id(self) -> Optional[int]:
        val = self._get("System", "EventID")
        if val is None:
            return None
        try:
            return int(val)
        except (TypeError, ValueError):
            return None

    @property
    def time_created(self) -> Optional[str]:
        val = self._get("System", "TimeCreated")
        return str(val) if val is not None else None

    @property
    def computer(self) -> Optional[str]:
        val = self._get("System", "Computer")
        return str(val) if val is not None else None

    @property
    def event_data(self) -> dict[str, Any]:
        data = self._get("EventData")
        return data if isinstance(data, dict) else {}

    @property
    def rendering_message(self) -> Optional[str]:
        val = self._get("RenderingInfo", "Message")
        return str(val) if val is not None else None

    @property
    def rendering_level(self) -> Optional[str]:
        val = self._get("RenderingInfo", "Level")
        return str(val) if val is not None else None

    @property
    def keywords(self) -> list[str]:
        val = self._get("RenderingInfo", "Keywords")
        if isinstance(val, list):
            return [str(k) for k in val]
        if isinstance(val, str):
            return [val]
        return []

    @property
    def openwec_ip(self) -> Optional[str]:
        val = self._get("OpenWEC", "IpAddress")
        return str(val) if val is not None else None
