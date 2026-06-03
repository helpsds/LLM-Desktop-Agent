"""Conservative web tools."""
from __future__ import annotations

import webbrowser

from security.policy import RiskLevel
from tools.base import ToolResult, ToolSpec
from tools.registry import ToolRegistry


def open_website(url: str) -> ToolResult:
    cleaned = url.strip()
    if not cleaned:
        return ToolResult.error("URL is required.")
    if not cleaned.startswith(("http://", "https://")):
        cleaned = "https://" + cleaned
    if "." not in cleaned:
        return ToolResult.error("URL does not look valid.", url=cleaned)
    opened = webbrowser.open(cleaned)
    if not opened:
        return ToolResult.error("Browser refused to open URL.", url=cleaned)
    return ToolResult.success("Website opened.", url=cleaned)


def register_web_tools(registry: ToolRegistry) -> None:
    registry.register(
        ToolSpec(
            name="open_website",
            description="Open a website in the default browser. Requires confirmation.",
            risk=RiskLevel.MEDIUM,
            parameters={
                "type": "object",
                "properties": {"url": {"type": "string"}},
                "required": ["url"],
            },
            handler=open_website,
        )
    )

