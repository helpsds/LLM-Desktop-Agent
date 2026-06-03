import unittest

from agent.approval_store import ApprovalStore
from agent.audit import AuditLogger
from agent.config import AppConfig
from agent.planner import Planner
from agent.runner import AgentRunner
from agent.service import AgentService
from security.policy import SecurityPolicy
from tools.base import ToolResult
from tools.desktop_tools import register_desktop_tools
from tools.registry import ToolRegistry
from tools.safe_tools import register_safe_tools


class AgentServiceTests(unittest.TestCase):
    def _service(self):
        registry = ToolRegistry()
        register_safe_tools(registry)
        register_desktop_tools(registry)

        screenshot = registry.get("request_screenshot")
        object.__setattr__(screenshot, "handler", lambda: ToolResult.success("Screenshot test OK.", path="test.png"))

        config = AppConfig(
            openai_base_url="",
            openai_api_key="",
            openai_model="",
            audit_log_path="",
            allow_high_risk_without_confirmation=False,
            allow_critical_without_confirmation=False,
        )
        return AgentService(
            planner=Planner(registry, config),
            runner=AgentRunner(registry, SecurityPolicy(), AuditLogger("logs/test-service-audit.jsonl")),
            approvals=ApprovalStore(),
        )

    def test_read_only_request_executes_immediately(self):
        response = self._service().handle_text("current directory")

        self.assertEqual(response.status, "success")
        self.assertIn("cwd", response.message)

    def test_medium_risk_request_requires_confirmation_then_executes(self):
        service = self._service()

        first = service.handle_text("take a screenshot")
        second = service.handle_text("confirm")

        self.assertEqual(first.status, "approval_required")
        self.assertEqual(second.status, "success")
        self.assertIn("test.png", second.message)

    def test_pending_request_can_be_cancelled(self):
        service = self._service()

        first = service.handle_text("take a screenshot")
        second = service.handle_text("cancel")

        self.assertEqual(first.status, "approval_required")
        self.assertEqual(second.status, "cancelled")


if __name__ == "__main__":
    unittest.main()

