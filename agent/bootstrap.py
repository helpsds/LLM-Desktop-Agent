"""Factory helpers for the default local agent."""
from __future__ import annotations

from pathlib import Path

from agent.audit import AuditLogger
from agent.approval_store import ApprovalStore
from agent.config import load_config
from agent.planner import Planner
from agent.runner import AgentRunner
from agent.service import AgentService
from security.policy import SecurityPolicy
from tools.clipboard_tools import register_clipboard_tools
from tools.desktop_tools import register_desktop_tools
from tools.file_tools import register_file_tools
from tools.qq_tools import register_qq_tools
from tools.registry import ToolRegistry
from tools.safe_tools import register_safe_tools
from tools.web_tools import register_web_tools


def build_default_registry() -> ToolRegistry:
    registry = ToolRegistry()
    register_safe_tools(registry)
    register_file_tools(registry)
    register_clipboard_tools(registry)
    register_web_tools(registry)
    register_desktop_tools(registry)
    register_qq_tools(registry)
    return registry


def build_agent(audit_path: str | Path = "logs/audit.jsonl") -> AgentRunner:
    config = load_config()
    return AgentRunner(
        registry=build_default_registry(),
        policy=SecurityPolicy(
            allow_high_risk_without_confirmation=config.allow_high_risk_without_confirmation,
            allow_critical_without_confirmation=config.allow_critical_without_confirmation,
        ),
        audit=AuditLogger(audit_path),
    )


def build_service() -> AgentService:
    config = load_config()
    registry = build_default_registry()
    runner = AgentRunner(
        registry=registry,
        policy=SecurityPolicy(
            allow_high_risk_without_confirmation=config.allow_high_risk_without_confirmation,
            allow_critical_without_confirmation=config.allow_critical_without_confirmation,
        ),
        audit=AuditLogger(config.audit_log_path),
    )
    return AgentService(
        planner=Planner(registry=registry, config=config),
        runner=runner,
        approvals=ApprovalStore(),
    )
