import unittest

from agent.bootstrap import build_default_registry


class ToolRegistryTests(unittest.TestCase):
    def test_default_registry_exposes_tool_schemas(self):
        registry = build_default_registry()
        names = {tool.name for tool in registry.all()}

        self.assertIn("get_working_directory", names)
        self.assertIn("list_directory", names)
        self.assertIn("read_text_file", names)
        self.assertIn("write_text_file", names)
        self.assertIn("find_file", names)
        self.assertIn("read_clipboard", names)
        self.assertIn("write_clipboard", names)
        self.assertIn("open_website", names)
        self.assertIn("open_local_path", names)
        self.assertIn("request_screenshot", names)
        self.assertIn("send_file_to_qq", names)
        self.assertTrue(all(schema["type"] == "function" for schema in registry.schemas()))

    def test_unknown_tool_raises_clear_error(self):
        registry = build_default_registry()

        with self.assertRaisesRegex(KeyError, "Unknown tool"):
            registry.get("missing_tool")


if __name__ == "__main__":
    unittest.main()
