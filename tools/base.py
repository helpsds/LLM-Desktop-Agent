"""Tool contract used by RemoteDesk-Agent."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable

from security.policy import RiskLevel


@dataclass(frozen=True)
class ToolResult:
    status: str
    message: str
    data: dict[str, Any] | None = None

    @classmethod
    def success(cls, message: str, **data: Any) -> "ToolResult":
        return cls("success", message, data or None)

    @classmethod
    def error(cls, message: str, **data: Any) -> "ToolResult":
        return cls("error", message, data or None)


@dataclass(frozen=True)
class ToolSpec:
    name: str
    description: str
    risk: RiskLevel
    parameters: dict[str, Any]
    handler: Callable[..., ToolResult]

    def to_openai_schema(self) -> dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters,
            },
        }

