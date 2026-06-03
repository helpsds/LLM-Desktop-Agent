import unittest

from tools.file_tools import find_file, read_text_file, write_text_file


class FileToolsTests(unittest.TestCase):
    def test_read_text_file_reads_small_file(self):
        result = read_text_file("README.md", max_chars=100)

        self.assertEqual(result.status, "success")
        self.assertIn("content", result.data)

    def test_write_text_file_requires_overwrite_for_existing_file(self):
        result = write_text_file("README.md", "nope", overwrite=False)

        self.assertEqual(result.status, "error")

    def test_find_file_finds_readme(self):
        result = find_file("README", root=".", limit=5)

        self.assertEqual(result.status, "success")
        self.assertTrue(any("README" in path for path in result.data["matches"]))


if __name__ == "__main__":
    unittest.main()

