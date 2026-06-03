import unittest

from agent.approval_store import ApprovalStore, parse_approval_reply
from security.approval import ApprovalRequest


class ApprovalStoreTests(unittest.TestCase):
    def test_parse_approval_reply(self):
        self.assertEqual(parse_approval_reply("confirm"), "confirm")
        self.assertEqual(parse_approval_reply("cancel"), "cancel")
        self.assertEqual(parse_approval_reply("确认"), "confirm")
        self.assertEqual(parse_approval_reply("取消"), "cancel")
        self.assertIsNone(parse_approval_reply("something else"))

    def test_latest_request_round_trip(self):
        store = ApprovalStore()
        request = ApprovalRequest(
            tool_name="request_screenshot",
            arguments={},
            risk="medium",
            reason="needs approval",
        )

        store.add(request)

        self.assertEqual(store.latest(), request)
        self.assertEqual(store.pop_latest(), request)
        self.assertIsNone(store.latest())


if __name__ == "__main__":
    unittest.main()

