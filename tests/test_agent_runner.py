import unittest

from agent.audit import AuditLogger
from agent.bootstrap import build_default_registry
from agent.runner import AgentRunner, ToolCall
from security.policy import SecurityPolicy


class AgentRunnerTests(unittest.TestCase):
    def test_runner_executes_read_only_tool(self):
        agent = AgentRunner(
            registry=build_default_registry(),
            policy=SecurityPolicy(),
            audit=AuditLogger("logs/test-audit.jsonl"),
        )

        response = agent.execute_tool(ToolCall("get_working_directory", {}))

        self.assertEqual(response.status, "success")
        self.assertIsNotNone(response.result)
        self.assertIsNotNone(response.result.data)
        self.assertIn("cwd", response.result.data)

    def test_runner_returns_approval_request_for_medium_risk_tool(self):
        agent = AgentRunner(
            registry=build_default_registry(),
            policy=SecurityPolicy(),
            audit=AuditLogger("logs/test-audit.jsonl"),
        )

        response = agent.execute_tool(ToolCall("request_screenshot", {}))

        self.assertEqual(response.status, "approval_required")
        self.assertIsNotNone(response.approval_request)
        self.assertEqual(response.approval_request.tool_name, "request_screenshot")


if __name__ == "__main__":
    unittest.main()
