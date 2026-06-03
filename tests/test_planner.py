import unittest

from agent.config import AppConfig
from agent.planner import Planner
from agent.bootstrap import build_default_registry


class PlannerTests(unittest.TestCase):
    def _planner(self):
        config = AppConfig(
            openai_base_url="",
            openai_api_key="",
            openai_model="",
            audit_log_path="",
            allow_high_risk_without_confirmation=False,
            allow_critical_without_confirmation=False,
        )
        return Planner(build_default_registry(), config)

    def test_rule_planner_maps_current_directory(self):
        result = self._planner().plan("current directory")

        self.assertEqual(result.kind, "tool_call")
        self.assertEqual(result.tool_call.name, "get_working_directory")

    def test_rule_planner_maps_list_directory(self):
        result = self._planner().plan("list directory path:.")

        self.assertEqual(result.kind, "tool_call")
        self.assertEqual(result.tool_call.name, "list_directory")

    def test_rule_planner_maps_read_file(self):
        result = self._planner().plan("read file path:README.md")

        self.assertEqual(result.kind, "tool_call")
        self.assertEqual(result.tool_call.name, "read_text_file")
        self.assertEqual(result.tool_call.arguments["path"], "README.md")

    def test_rule_planner_maps_write_file(self):
        result = self._planner().plan("write file path:notes.txt content:hello")

        self.assertEqual(result.kind, "tool_call")
        self.assertEqual(result.tool_call.name, "write_text_file")
        self.assertEqual(result.tool_call.arguments["content"], "hello")

    def test_rule_planner_maps_find_file(self):
        result = self._planner().plan("find file filename:README.md root:.")

        self.assertEqual(result.kind, "tool_call")
        self.assertEqual(result.tool_call.name, "find_file")

    def test_rule_planner_maps_send_file_to_qq(self):
        result = self._planner().plan("send file filename:test.png root:desktop")

        self.assertEqual(result.kind, "tool_call")
        self.assertEqual(result.tool_call.name, "send_file_to_qq")
        self.assertEqual(result.tool_call.arguments["filename"], "test.png")

    def test_rule_planner_maps_clipboard(self):
        read_result = self._planner().plan("read clipboard")
        write_result = self._planner().plan("write clipboard content:hello")

        self.assertEqual(read_result.tool_call.name, "read_clipboard")
        self.assertEqual(write_result.tool_call.name, "write_clipboard")

    def test_rule_planner_maps_open_website(self):
        result = self._planner().plan("open website example.com")

        self.assertEqual(result.kind, "tool_call")
        self.assertEqual(result.tool_call.name, "open_website")
        self.assertEqual(result.tool_call.arguments["url"], "example.com")

    def test_rule_planner_maps_screenshot(self):
        result = self._planner().plan("take a screenshot")

        self.assertEqual(result.kind, "tool_call")
        self.assertEqual(result.tool_call.name, "request_screenshot")


if __name__ == "__main__":
    unittest.main()
