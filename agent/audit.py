"""Structured audit log for agent decisions and tool execution."""
from __future__ import annotations

import json
import tempfile
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class AuditEvent:
    event_type: str
    data: dict[str, Any]
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class AuditLogger:
    def __init__(self, path: str | Path = "logs/audit.jsonl"):
        self.path = Path(path)
        self.fallback_path = Path(tempfile.gettempdir()) / "remotedesk-agent" / self.path.name
        self._ensure_parent(self.path)

    def _ensure_parent(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)

    def record(self, event_type: str, **data: Any) -> None:
        event = AuditEvent(event_type=event_type, data=data)
        line = json.dumps(asdict(event), ensure_ascii=False, default=str) + "\n"
        try:
            with self.path.open("a", encoding="utf-8") as f:
                f.write(line)
        except PermissionError:
            self._ensure_parent(self.fallback_path)
            with self.fallback_path.open("a", encoding="utf-8") as f:
                f.write(line)
