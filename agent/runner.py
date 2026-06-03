"""Agent runner that executes declared tools through a security policy."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from agent.audit import AuditLogger
from security.approval import ApprovalRequest
from security.policy import SecurityPolicy
from tools.base import ToolResult
from tools.registry import ToolRegistry


@dataclass(frozen=True)
class ToolCall:
    name: str
    arguments: dict[str, Any]
    confirmed: bool = False


@dataclass(frozen=True)
class AgentResponse:
    status: str
    message: str
    result: ToolResult | None = None
    approval_request: ApprovalRequest | None = None


class AgentRunner:
    def __init__(self, registry: ToolRegistry, policy: SecurityPolicy, audit: AuditLogger):
        self.registry = registry
        self.policy = policy
        self.audit = audit

    def execute_tool(self, call: ToolCall) -> AgentResponse:
        self.audit.record("tool.requested", name=call.name, arguments=call.arguments, confirmed=call.confirmed)

        try:
            spec = self.registry.get(call.name)
        except KeyError as exc:
            self.audit.record("tool.rejected", name=call.name, reason=str(exc))
            return AgentResponse("error", str(exc))

        decision = self.policy.evaluate(spec.risk, confirmed=call.confirmed)
        if not decision.allowed:
            approval = ApprovalRequest(
                tool_name=spec.name,
                arguments=call.arguments,
                risk=spec.risk.value,
                reason=decision.reason,
            )
            self.audit.record("tool.awaiting_approval", **asdict(approval))
            return AgentResponse("approval_required", decision.reason, approval_request=approval)

        try:
            result = spec.handler(**call.arguments)
        except TypeError as exc:
            result = ToolResult.error(f"Invalid tool arguments: {exc}")
        except Exception as exc:
            result = ToolResult.error(f"Tool execution failed: {exc}")

        self.audit.record("tool.completed", name=call.name, result=asdict(result))
        return AgentResponse(result.status, result.message, result=result)

