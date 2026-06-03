"""Approval request model used between transports and the agent runner."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import uuid4


@dataclass(frozen=True)
class ApprovalRequest:
    tool_name: str
    arguments: dict
    risk: str
    reason: str
    request_id: str = field(default_factory=lambda: uuid4().hex)
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

