import unittest
import os
import tempfile
from pathlib import Path
from functions.get_files_info import get_files_info


class TestGetFilesInfo(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        self.subdir = self.root / "mydir"
        self.subdir.mkdir()
        (self.subdir / "nested").mkdir()
        (self.subdir / "file1.txt").write_text("Hello World")

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_list_current_directory(self):
        result = get_files_info(self.subdir, ".")
        self.assertIn("file1.txt", result)
        self.assertIn("nested", result)

    def test_list_named_subdirectory(self):
        result = get_files_info(self.root, "mydir")
        self.assertIn("file1.txt", result)
        self.assertIn("nested", result)

    def test_invalid_directory_outside_sandbox(self):
        result = get_files_info(self.subdir, "../")
        self.assertTrue(result.startswith("Error:"))

    def test_non_directory_target(self):
        result = get_files_info(self.subdir, "file1.txt")
        self.assertTrue(result.startswith('Error:'))

    def test_empty_directory(self):
        empty_subdir = self.subdir / "empty"
        empty_subdir.mkdir()
        result = get_files_info(self.subdir, "empty")
        self.assertEqual(result.strip(), "")

   
    def test_default_directory_argument(self):
        original_cwd = Path.cwd()
        try:
            os.chdir(self.subdir)
            result = get_files_info(".")
            self.assertIn("file1.txt", result)
        finally:
            os.chdir(original_cwd)

    def test_missing_working_directory(self):
        result = get_files_info("", "mydir")
        self.assertTrue(result.startswith("Error:"))

    def test_missing_target_directory(self):
        result = get_files_info(self.subdir, "")
        self.assertTrue(result.startswith("Error:"))

if __name__ == "__main__":
    unittest.main()
