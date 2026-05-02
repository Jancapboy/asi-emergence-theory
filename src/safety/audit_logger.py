"""不可篡改审计日志（简化版）."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass
class AuditRecord:
    """审计记录."""
    event_id: str
    timestamp: str
    event_type: str
    details: dict[str, Any]
    previous_hash: str

    def compute_hash(self) -> str:
        data = f"{self.event_id}|{self.timestamp}|{self.event_type}|{json.dumps(self.details, sort_keys=True)}|{self.previous_hash}"
        return hashlib.sha256(data.encode()).hexdigest()


class AuditLogger:
    """审计日志."""

    def __init__(self) -> None:
        self._records: list[AuditRecord] = []
        self._last_hash = "0" * 64

    def log(self, event_type: str, details: dict[str, Any]) -> str:
        record = AuditRecord(
            event_id=f"audit_{len(self._records)}",
            timestamp=datetime.utcnow().isoformat(),
            event_type=event_type,
            details=details,
            previous_hash=self._last_hash,
        )
        self._last_hash = record.compute_hash()
        self._records.append(record)
        return self._last_hash
