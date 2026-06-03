"""Desktop-facing tool placeholders with explicit risk levels.

These handlers are intentionally conservative. They define the product shape
without copying QQBot's high-privilege behavior before the approval path exists.
"""
from __future__ import annotations

import tempfile
from datetime import datetime
from pathlib import Path
import os

from agent.runtime_context import runtime_context
from security.policy import RiskLevel
from tools.base import ToolResult, ToolSpec
from tools.registry import ToolRegistry
from tools.qq_tools import send_file_to_qq


def request_screenshot() -> ToolResult:
    try:
        from PIL import ImageGrab
    except Exception as exc:
        return ToolResult.error(f"Screenshot dependency is missing: {exc}")

    filename = f"screenshot-{datetime.now().strftime('%Y%m%d-%H%M%S')}.png"
    target = Path("data/screenshots") / filename
    fallback = Path(tempfile.gettempdir()) / "remotedesk-agent" / "screenshots" / filename

    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        save_path = target
    except PermissionError:
        fallback.parent.mkdir(parents=True, exist_ok=True)
        save_path = fallback

    try:
        screenshot = ImageGrab.grab()
        try:
            screenshot.save(save_path)
        except PermissionError:
            fallback.parent.mkdir(parents=True, exist_ok=True)
            save_path = fallback
            screenshot.save(save_path)

        resolved_path = str(save_path.resolve())
        if runtime_context.qq_api and runtime_context.qq_user_openid and runtime_context.event_loop:
            send_result = send_file_to_qq(path=resolved_path)
            if send_result.status == "success":
                return ToolResult.success("Screenshot captured and sent to QQ.", path=resolved_path)
            return ToolResult.error(
                "Screenshot captured, but QQ send failed.",
                path=resolved_path,
                send_error=send_result.message,
                send_data=send_result.data,
            )

        return ToolResult.success("Screenshot captured.", path=resolved_path)
    except Exception as exc:
        return ToolResult.error(f"Screenshot capture failed: {exc}")


def open_local_path(path: str) -> ToolResult:
    target = Path(path).expanduser().resolve()
    if not target.exists():
        return ToolResult.error("Path does not exist.", path=str(target))
    try:
        os.startfile(str(target))
        return ToolResult.success("Path opened.", path=str(target))
    except AttributeError:
        return ToolResult.error("Opening local paths is only implemented on Windows.", path=str(target))
    except Exception as exc:
        return ToolResult.error(f"Failed to open path: {exc}", path=str(target))


def register_desktop_tools(registry: ToolRegistry) -> None:
    registry.register(
        ToolSpec(
            name="request_screenshot",
            description="Capture the local desktop screenshot after user confirmation.",
            risk=RiskLevel.MEDIUM,
            parameters={"type": "object", "properties": {}, "required": []},
            handler=request_screenshot,
        )
    )
    registry.register(
        ToolSpec(
            name="open_local_path",
            description="Open a local file or folder in Windows. Requires confirmation.",
            risk=RiskLevel.HIGH,
            parameters={
                "type": "object",
                "properties": {"path": {"type": "string"}},
                "required": ["path"],
            },
            handler=open_local_path,
        )
    )
