"""Conversation-level service that connects planner, approvals, and runner."""
from __future__ import annotations

from dataclasses import dataclass

from agent.approval_store import ApprovalStore, parse_approval_reply
from agent.planner import Planner
from agent.runner import AgentResponse, AgentRunner, ToolCall


@dataclass(frozen=True)
class ChatResponse:
    status: str
    message: str
    agent_response: AgentResponse | None = None


class AgentService:
    def __init__(self, planner: Planner, runner: AgentRunner, approvals: ApprovalStore):
        self.planner = planner
        self.runner = runner
        self.approvals = approvals

    def handle_text(self, user_text: str) -> ChatResponse:
        pending = self.approvals.latest()
        approval_reply = parse_approval_reply(user_text)
        if pending and approval_reply:
            if approval_reply == "cancel":
                self.approvals.clear_latest()
                return ChatResponse("cancelled", "Cancelled the pending operation.")

            request = self.approvals.pop_latest()
            response = self.runner.execute_tool(
                ToolCall(name=request.tool_name, arguments=request.arguments, confirmed=True)
            )
            return self._format_agent_response(response)

        plan = self.planner.plan(user_text)
        if plan.kind != "tool_call" or plan.tool_call is None:
            return ChatResponse("message", plan.message)

        response = self.runner.execute_tool(plan.tool_call)
        if response.approval_request:
            self.approvals.add(response.approval_request)
        return self._format_agent_response(response)

    def _format_agent_response(self, response: AgentResponse) -> ChatResponse:
        if response.status == "approval_required" and response.approval_request:
            req = response.approval_request
            return ChatResponse(
                "approval_required",
                (
                    f"Confirmation required: {req.tool_name}, risk={req.risk}.\n"
                    f"Reason: {req.reason}\n"
                    'Reply "confirm" to continue or "cancel" to abort.'
                ),
                response,
            )
        if response.result and response.result.data:
            return ChatResponse(response.status, f"{response.message}\n{response.result.data}", response)
        return ChatResponse(response.status, response.message, response)

