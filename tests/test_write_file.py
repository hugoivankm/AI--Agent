# tests/test_write_file.py
import unittest
import tempfile
import shutil
import os
from unittest.mock import patch

from functions.write_file import write_file


class TestWriteFile(unittest.TestCase):
    def setUp(self):
        """Set up test fixtures before each test method."""
        self.test_dir = tempfile.mkdtemp()
        self.working_directory = self.test_dir

    def tearDown(self):
        """Clean up after each test method."""
        shutil.rmtree(self.test_dir)

    @patch("functions.write_file.get_parent_child_paths")
    def test_successful_write_new_file(self, mock_get_paths):
        """Test successful writing to a new file."""
        file_path = "test/new_file.txt"
        content = "Hello, World!"
        child_path = os.path.join(self.test_dir, "test", "new_file.txt")

        mock_get_paths.return_value = {"parent": self.test_dir, "child": child_path}

        result = write_file(self.working_directory, file_path, content)

        self.assertIn("Successfully wrote", result)
        self.assertIn("13 characters written", result)
        mock_get_paths.assert_called_once_with(self.working_directory, file_path)

    @patch("functions.write_file.get_parent_child_paths")
    def test_path_outside_working_directory(self, mock_get_paths):
        """Test error when file path is outside working directory."""
        mock_get_paths.return_value = None

        result = write_file(self.working_directory, "../outside.txt", "content")

        self.assertIn("Error: Cannot write", result)
        self.assertIn("outside the permitted working directory", result)
        mock_get_paths.assert_called_once_with(self.working_directory, "../outside.txt")

    @patch("functions.write_file.get_parent_child_paths")
    def test_invalid_paths_returned(self, mock_get_paths):
        """Test error when utility returns invalid paths."""
        mock_get_paths.return_value = {"invalid": "structure"}

        result = write_file(self.working_directory, "test.txt", "content")

        self.assertIn("Error: Invalid paths returned", result)

    # Mock os.makedirs in the write_file module
    @patch("functions.write_file.os.makedirs")
    @patch("functions.write_file.get_parent_child_paths")
    def test_directory_creation_error(self, mock_get_paths, mock_makedirs):
        """Test error when parent directory creation fails."""
        file_path = "deep/nested/file.txt"
        child_path = os.path.join(self.test_dir, "deep", "nested", "file.txt")

        mock_get_paths.return_value = {"parent": self.test_dir, "child": child_path}
        mock_makedirs.side_effect = OSError("Permission denied")

        result = write_file(self.working_directory, file_path, "content")

        self.assertIn("Error: Could not create parent directories", result)
        self.assertIn("Permission denied", result)

    # Mock the built-in open function
    @patch("builtins.open")
    @patch("functions.write_file.get_parent_child_paths")
    def test_file_write_error(self, mock_get_paths, mock_open):
        """Test error during file writing."""
        file_path = "test.txt"
        child_path = os.path.join(self.test_dir, "test.txt")

        mock_get_paths.return_value = {"parent": self.test_dir, "child": child_path}
        mock_open.side_effect = IOError("Disk full")

        result = write_file(self.working_directory, file_path, "content")

        self.assertIn(
            "Error: Could not create parent directories for or file for", result
        )
        self.assertIn("Disk full", result)

    @patch("functions.write_file.get_parent_child_paths")
    def test_empty_content(self, mock_get_paths):
        """Test writing empty content."""
        file_path = "empty.txt"
        content = ""
        child_path = os.path.join(self.test_dir, "empty.txt")

        mock_get_paths.return_value = {"parent": self.test_dir, "child": child_path}

        result = write_file(self.working_directory, file_path, content)

        self.assertIn("Successfully wrote", result)
        self.assertIn("0 characters written", result)

    @patch("functions.write_file.get_parent_child_paths")
    def test_unicode_content(self, mock_get_paths):
        """Test writing unicode content."""
        file_path = "unicode.txt"
        content = "Hello 世界! 🌍"
        child_path = os.path.join(self.test_dir, "unicode.txt")

        mock_get_paths.return_value = {"parent": self.test_dir, "child": child_path}

        result = write_file(self.working_directory, file_path, content)

        self.assertIn("Successfully wrote", result)

        # Verify we can actually write unicode content
        # (This test will actually create and check the file)
        with patch(
            "functions.write_file.get_parent_child_paths",
            return_value={"parent": self.test_dir, "child": child_path},
        ):
            # Test without mocking open() to verify actual unicode handling
            # result_real = write_file(self.working_directory, file_path, content)
            self.assertTrue(os.path.exists(child_path))

            with open(child_path, "r", encoding="utf-8") as f:
                written_content = f.read()
                self.assertEqual(written_content, content)

    @patch("functions.write_file.get_parent_child_paths")
    def test_nested_directory_creation(self, mock_get_paths):
        """Test creating nested directories."""
        file_path = "level1/level2/level3/deep_file.txt"
        content = "Deep content"
        child_path = os.path.join(
            self.test_dir, "level1", "level2", "level3", "deep_file.txt"
        )

        mock_get_paths.return_value = {"parent": self.test_dir, "child": child_path}

        # Test actual directory creation (don't mock os.makedirs for this test)
        result = write_file(self.working_directory, file_path, content)

        self.assertIn("Successfully wrote", result)
        self.assertTrue(os.path.exists(child_path))

        with open(child_path, "r", encoding="utf-8") as f:
            self.assertEqual(f.read(), content)


if __name__ == "__main__":
    unittest.main()
