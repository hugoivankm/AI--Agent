import unittest
import tempfile
from pathlib import Path
from functions.utilities import normalize_path, is_in_dir, get_parent_child_paths

class TestUtilities(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        self.test_root = self.root / "sandbox_test_dir"
        self.test_root.mkdir(exist_ok=True)
        self.subdir = self.root / "mydir"
        self.subdir.mkdir(exist_ok=True)
            
    def tearDown(self):
        self.temp_dir.cleanup()

    # --- normalize_path ---
    def test_normalize_valid_path(self):
        self.assertTrue(isinstance(normalize_path(str(self.test_root)), Path))

    def test_normalize_none(self):
        self.assertIsNone(normalize_path(None))

    def test_normalize_empty_string(self):
        self.assertIsNone(normalize_path(""))

    def test_normalize_whitespace_only(self):
        self.assertIsNone(normalize_path("   "))

    def test_normalize_path_object(self):
        self.assertEqual(normalize_path(self.test_root), self.test_root.resolve())

    # --- is_in_dir ---
    def test_is_in_dir_same_path(self):
        path = self.test_root
        self.assertTrue(is_in_dir(path, path))

    def test_is_in_dir_child_directory(self):
        child = self.test_root / "child"
        self.assertTrue(is_in_dir(self.test_root, child))

    def test_is_in_dir_outside_directory(self):
        self.assertFalse(is_in_dir(self.test_root, Path("/")))

    def test_is_in_dir_invalid_inputs(self):
        self.assertFalse(is_in_dir("", "child"))

    # --- get_parent_child_paths ---
    def test_get_parent_child_paths_valid(self):
        result = get_parent_child_paths(self.test_root, "child")
        self.assertEqual(result["parent"], self.test_root.resolve())
        self.assertEqual(result["child"], (self.test_root / "child").resolve())

    def test_get_parent_child_paths_same_directory(self):
        result = get_parent_child_paths(self.test_root, ".")
        self.assertEqual(result["parent"], result["child"])

    def test_get_parent_child_paths_invalid(self):
        result = get_parent_child_paths(self.test_root, "../")
        self.assertIsNone(result)

    def test_get_parent_child_paths_empty_inputs(self):
        self.assertIsNone(get_parent_child_paths("", ""))

if __name__ == "__main__":
    unittest.main()