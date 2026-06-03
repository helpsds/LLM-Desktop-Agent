"""Runtime context shared by transports and tools."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class RuntimeContext:
    qq_api: Any | None = None
    qq_user_openid: str | None = None
    event_loop: Any | None = None

    def clear_qq(self) -> None:
        self.qq_api = None
        self.qq_user_openid = None
        self.event_loop = None


runtime_context = RuntimeContext()

