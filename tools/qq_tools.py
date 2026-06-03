"""QQ transport tools."""
from __future__ import annotations

import asyncio
import base64
import os
from pathlib import Path

from agent.runtime_context import runtime_context
from security.policy import RiskLevel
from tools.base import ToolResult, ToolSpec
from tools.registry import ToolRegistry


IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp"}
VIDEO_EXTENSIONS = {".mp4", ".avi", ".mov", ".wmv"}
AUDIO_EXTENSIONS = {".mp3", ".wav", ".aac", ".silk"}


def _desktop_dir() -> Path:
    return Path.home() / "Desktop"


def _resolve_file(path: str = "", filename: str = "", root: str = "desktop") -> Path | None:
    if path:
        target = Path(path).expanduser().resolve()
        if target.exists() and target.is_file():
            return target

    if not filename:
        return None

    if root.lower() == "desktop":
        base = _desktop_dir()
    else:
        base = Path(root).expanduser().resolve()

    if not base.exists() or not base.is_dir():
        return None

    needle = filename.lower()
    for item in base.rglob("*"):
        if item.is_file() and needle in item.name.lower():
            return item.resolve()
    return None


def _file_type(path: Path) -> int | None:
    ext = path.suffix.lower()
    if ext in IMAGE_EXTENSIONS:
        return 1
    if ext in VIDEO_EXTENSIONS:
        return 2
    if ext in AUDIO_EXTENSIONS:
        return 3
    return None


def send_file_to_qq(path: str = "", filename: str = "", root: str = "desktop") -> ToolResult:
    target = _resolve_file(path=path, filename=filename, root=root)
    if target is None:
        return ToolResult.error("File not found.", path=path, filename=filename, root=root)

    size_mb = target.stat().st_size / (1024 * 1024)
    if size_mb > 5:
        return ToolResult.error("QQ file is larger than the 5 MB bot upload limit.", path=str(target), size_mb=round(size_mb, 2))

    qq_type = _file_type(target)
    if qq_type is None:
        return ToolResult.error(
            "QQ bot upload currently supports images, videos, and audio only.",
            path=str(target),
            extension=target.suffix.lower(),
        )

    if not runtime_context.qq_api or not runtime_context.qq_user_openid or not runtime_context.event_loop:
        return ToolResult.error("QQ runtime context is not available. This tool only works from QQ messages.")

    try:
        from botpy.http import Route
    except Exception as exc:
        return ToolResult.error(f"qq-botpy Route import failed: {exc}")

    try:
        file_data = base64.b64encode(target.read_bytes()).decode("utf-8")
    except PermissionError:
        return ToolResult.error("Permission denied while reading file.", path=str(target))

    async def _send() -> None:
        route = Route("POST", "/v2/users/{openid}/files", openid=runtime_context.qq_user_openid)
        await runtime_context.qq_api._http.request(
            route,
            json={
                "file_type": qq_type,
                "file_data": file_data,
                "srv_send_msg": True,
            },
        )

    try:
        future = asyncio.run_coroutine_threadsafe(_send(), runtime_context.event_loop)
        future.add_done_callback(lambda fut: fut.exception())
    except Exception as exc:
        return ToolResult.error(f"Failed to schedule QQ file send: {exc}", path=str(target))

    return ToolResult.success("QQ file send scheduled.", path=str(target), size_mb=round(size_mb, 2))


def register_qq_tools(registry: ToolRegistry) -> None:
    registry.register(
        ToolSpec(
            name="send_file_to_qq",
            description=(
                "Send a desktop/local file to the current QQ user. "
                "Supports images, videos, and audio up to 5 MB. Requires confirmation."
            ),
            risk=RiskLevel.HIGH,
            parameters={
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Exact local file path, if known."},
                    "filename": {"type": "string", "description": "File name or partial name to search for."},
                    "root": {"type": "string", "description": "Search root. Use desktop for the Windows desktop."},
                },
                "required": [],
            },
            handler=send_file_to_qq,
        )
    )

