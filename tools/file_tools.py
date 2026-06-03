"""File-system tools with bounded behavior and explicit risk levels."""
from __future__ import annotations

import os
from pathlib import Path

from security.policy import RiskLevel
from tools.base import ToolResult, ToolSpec
from tools.registry import ToolRegistry


TEXT_EXTENSIONS = {
    ".txt", ".md", ".py", ".json", ".yaml", ".yml", ".toml", ".ini", ".cfg",
    ".csv", ".log", ".html", ".css", ".js", ".ts", ".tsx", ".jsx",
}


def read_text_file(path: str, max_chars: int = 4000) -> ToolResult:
    target = Path(path).expanduser().resolve()
    if not target.exists():
        return ToolResult.error("File does not exist.", path=str(target))
    if not target.is_file():
        return ToolResult.error("Path is not a file.", path=str(target))
    if target.suffix.lower() not in TEXT_EXTENSIONS:
        return ToolResult.error("Refusing to read unsupported file type.", path=str(target))
    if target.stat().st_size > 1024 * 1024:
        return ToolResult.error("File is too large to read safely.", path=str(target))

    try:
        content = target.read_text(encoding="utf-8", errors="replace")
    except PermissionError:
        return ToolResult.error("Permission denied while reading file.", path=str(target))
    truncated = len(content) > max_chars
    if truncated:
        content = content[:max_chars]
    return ToolResult.success("File read.", path=str(target), content=content, truncated=truncated)


def write_text_file(path: str, content: str, overwrite: bool = False) -> ToolResult:
    target = Path(path).expanduser().resolve()
    if target.suffix.lower() not in TEXT_EXTENSIONS:
        return ToolResult.error("Refusing to write unsupported file type.", path=str(target))
    if target.exists() and not overwrite:
        return ToolResult.error("File already exists. Pass overwrite=true after confirmation.", path=str(target))

    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
    except PermissionError:
        return ToolResult.error("Permission denied while writing file.", path=str(target))
    return ToolResult.success("File written.", path=str(target), bytes=len(content.encode("utf-8")))


def find_file(filename: str, root: str = ".", limit: int = 20) -> ToolResult:
    if not filename.strip():
        return ToolResult.error("Filename is required.")

    base = Path(root).expanduser().resolve()
    if not base.exists() or not base.is_dir():
        return ToolResult.error("Search root is not a directory.", root=str(base))

    matches = []
    needle = filename.lower()
    skipped = {".git", "__pycache__", "node_modules", ".venv", "venv", "dist", "build"}
    for current_root, dirs, files in os.walk(base):
        dirs[:] = [d for d in dirs if d not in skipped]
        for file_name in files:
            if needle in file_name.lower():
                matches.append(str(Path(current_root, file_name).resolve()))
                if len(matches) >= limit:
                    return ToolResult.success("File search completed.", matches=matches, truncated=True)

    return ToolResult.success("File search completed.", matches=matches, truncated=False)


def register_file_tools(registry: ToolRegistry) -> None:
    registry.register(
        ToolSpec(
            name="read_text_file",
            description="Read a small text file. Refuses binary and large files.",
            risk=RiskLevel.READ_ONLY,
            parameters={
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                    "max_chars": {"type": "integer", "default": 4000},
                },
                "required": ["path"],
            },
            handler=read_text_file,
        )
    )
    registry.register(
        ToolSpec(
            name="write_text_file",
            description="Create or overwrite a text file. Requires confirmation.",
            risk=RiskLevel.HIGH,
            parameters={
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                    "content": {"type": "string"},
                    "overwrite": {"type": "boolean", "default": False},
                },
                "required": ["path", "content"],
            },
            handler=write_text_file,
        )
    )
    registry.register(
        ToolSpec(
            name="find_file",
            description="Search for files by name under a bounded root directory.",
            risk=RiskLevel.READ_ONLY,
            parameters={
                "type": "object",
                "properties": {
                    "filename": {"type": "string"},
                    "root": {"type": "string", "default": "."},
                    "limit": {"type": "integer", "default": 20},
                },
                "required": ["filename"],
            },
            handler=find_file,
        )
    )
