import unittest

from tools.qq_tools import send_file_to_qq


class QQToolsTests(unittest.TestCase):
    def test_send_file_to_qq_reports_missing_file(self):
        result = send_file_to_qq(filename="definitely-missing-file.png", root="desktop")

        self.assertEqual(result.status, "error")
        self.assertEqual(result.message, "File not found.")


if __name__ == "__main__":
    unittest.main()

