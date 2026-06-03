"""Clipboard tools."""
from __future__ import annotations

from security.policy import RiskLevel
from tools.base import ToolResult, ToolSpec
from tools.registry import ToolRegistry


def read_clipboard() -> ToolResult:
    try:
        import pyperclip
    except Exception as exc:
        return ToolResult.error(f"Clipboard dependency is missing: {exc}")
    text = pyperclip.paste()
    return ToolResult.success("Clipboard read.", text=text)


def write_clipboard(text: str) -> ToolResult:
    try:
        import pyperclip
    except Exception as exc:
        return ToolResult.error(f"Clipboard dependency is missing: {exc}")
    pyperclip.copy(text)
    return ToolResult.success("Clipboard updated.", chars=len(text))


def register_clipboard_tools(registry: ToolRegistry) -> None:
    registry.register(
        ToolSpec(
            name="read_clipboard",
            description="Read the current text clipboard.",
            risk=RiskLevel.READ_ONLY,
            parameters={"type": "object", "properties": {}, "required": []},
            handler=read_clipboard,
        )
    )
    registry.register(
        ToolSpec(
            name="write_clipboard",
            description="Write text to the clipboard. Requires confirmation.",
            risk=RiskLevel.MEDIUM,
            parameters={
                "type": "object",
                "properties": {"text": {"type": "string"}},
                "required": ["text"],
            },
            handler=write_clipboard,
        )
    )

