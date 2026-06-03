"""Initial low-risk tools used to verify the agent pipeline."""
from __future__ import annotations

import os
from pathlib import Path

from security.policy import RiskLevel
from tools.base import ToolResult, ToolSpec
from tools.registry import ToolRegistry


def get_working_directory() -> ToolResult:
    return ToolResult.success("Current working directory collected.", cwd=os.getcwd())


def list_directory(path: str = ".") -> ToolResult:
    target = Path(path).expanduser().resolve()
    if not target.exists():
        return ToolResult.error("Path does not exist.", path=str(target))
    if not target.is_dir():
        return ToolResult.error("Path is not a directory.", path=str(target))

    entries = [
        {"name": item.name, "type": "directory" if item.is_dir() else "file"}
        for item in sorted(target.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower()))[:100]
    ]
    return ToolResult.success("Directory listed.", path=str(target), entries=entries)


def register_safe_tools(registry: ToolRegistry) -> None:
    registry.register(
        ToolSpec(
            name="get_working_directory",
            description="Return the current working directory. This is read-only.",
            risk=RiskLevel.READ_ONLY,
            parameters={"type": "object", "properties": {}, "required": []},
            handler=get_working_directory,
        )
    )
    registry.register(
        ToolSpec(
            name="list_directory",
            description="List files and folders under a directory. This is read-only.",
            risk=RiskLevel.READ_ONLY,
            parameters={
                "type": "object",
                "properties": {"path": {"type": "string", "description": "Directory path to list."}},
                "required": [],
            },
            handler=list_directory,
        )
    )

