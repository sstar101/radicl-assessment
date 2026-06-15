import re
from dataclasses import dataclass, field
from typing import Optional

from utils import ParseError

CEF_HEADER_RE = re.compile(
    r"^CEF:(\d+)\|([^|]*)\|([^|]*)\|([^|]*)\|([^|]*)\|([^|]*)\|([^|]*)\|(.*)$"
)
CEF_EXT_RE = re.compile(r"(\w+)=((?:\\.|[^\\=])+?)(?=\s+\w+=|$)")


@dataclass
class CefMessage:
    version: str
    vendor: str
    product: str
    device_version: str
    signature_id: str
    name: str
    severity: str
    extensions: dict[str, str] = field(default_factory=dict)

    @classmethod
    def parse(cls, message: str) -> Optional["CefMessage"]:
        message = message.strip()
        if not message.startswith("CEF:"):
            return None
        match = CEF_HEADER_RE.match(message)
        if not match:
            raise ParseError(f"invalid CEF header: {message[:80]}")
        ext_str = match.group(8)
        extensions: dict[str, str] = {}
        for key, value in CEF_EXT_RE.findall(ext_str):
            extensions[key] = value.replace("\\=", "=").replace("\\\\", "\\")
        return cls(
            version=match.group(1),
            vendor=match.group(2),
            product=match.group(3),
            device_version=match.group(4),
            signature_id=match.group(5),
            name=match.group(6),
            severity=match.group(7),
            extensions=extensions,
        )

    def get(self, key: str) -> Optional[str]:
        return self.extensions.get(key)
