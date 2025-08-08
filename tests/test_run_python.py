import unittest
import tempfile
import os
from pathlib import Path
from unittest.mock import patch, MagicMock
import subprocess

from functions.run_python import run_python_file


class TestRunPythonFile(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures before each test method."""
        self.temp_dir = tempfile.mkdtemp()
        self.working_dir = self.temp_dir
        
        # Create a simple Python file for testing
        self.test_py_file = Path(self.temp_dir) / "test_script.py"
        with open(self.test_py_file, 'w') as f:
            f.write('print("Hello, World!")\n')
        
        # Create a non-Python file
        self.test_txt_file = Path(self.temp_dir) / "test_file.txt"
        with open(self.test_txt_file, 'w') as f:
            f.write('This is not a Python file\n')
    
    def tearDown(self):
        """Clean up after each test method."""
        import shutil
        shutil.rmtree(self.temp_dir)
    
    @patch('functions.run_python.get_parent_child_paths')
    def test_file_outside_working_directory(self, mock_get_paths):
        """Test error when file is outside working directory."""
        mock_get_paths.return_value = None
        
        result = run_python_file("some_dir", "../outside.py")
        expected = 'Error: Cannot execute "../outside.py" as it is outside the permitted working directory'
        self.assertEqual(result, expected)
    
    @patch('functions.run_python.get_parent_child_paths')
    def test_file_not_found(self, mock_get_paths):
        """Test error when file doesn't exist."""
        non_existent_path = Path(self.temp_dir) / "nonexistent.py"
        mock_get_paths.return_value = {"child": non_existent_path, "parent": Path(self.temp_dir)}
        
        result = run_python_file(self.working_dir, "nonexistent.py")
        expected = 'Error: File "nonexistent.py" not found.'
        self.assertEqual(result, expected)
    
    @patch('functions.run_python.get_parent_child_paths')
    def test_not_python_file(self, mock_get_paths):
        """Test error when file is not a Python file."""
        mock_get_paths.return_value = {"child": self.test_txt_file, "parent": Path(self.temp_dir)}
        
        result = run_python_file(self.working_dir, "test_file.txt")
        expected = 'Error: "test_file.txt" is not a Python file.'
        self.assertEqual(result, expected)
    
    @patch('functions.run_python.get_parent_child_paths')
    @patch('functions.run_python.subprocess.run')
    def test_successful_execution_with_output(self, mock_subprocess, mock_get_paths):
        """Test successful execution with stdout output."""
        mock_get_paths.return_value = {"child": self.test_py_file, "parent": Path(self.temp_dir)}
        
        mock_result = MagicMock()
        mock_result.stdout = "Hello, World!\n"
        mock_result.stderr = ""
        mock_result.returncode = 0
        mock_subprocess.return_value = mock_result
        
        result = run_python_file(self.working_dir, "test_script.py")
        self.assertIn("STDOUT:", result)
        self.assertIn("Hello, World!", result)
    
    @patch('functions.run_python.get_parent_child_paths')
    @patch('functions.run_python.subprocess.run')
    def test_successful_execution_with_stderr(self, mock_subprocess, mock_get_paths):
        """Test execution with stderr output."""
        mock_get_paths.return_value = {"child": self.test_py_file, "parent": Path(self.temp_dir)}
        
        mock_result = MagicMock()
        mock_result.stdout = ""
        mock_result.stderr = "Warning: something happened\n"
        mock_result.returncode = 0
        mock_subprocess.return_value = mock_result
        
        result = run_python_file(self.working_dir, "test_script.py")
        self.assertIn("STDERR:", result)
        self.assertIn("Warning: something happened", result)
    
    @patch('functions.run_python.get_parent_child_paths')
    @patch('functions.run_python.subprocess.run')
    def test_execution_with_non_zero_exit_code(self, mock_subprocess, mock_get_paths):
        """Test execution that exits with non-zero code."""
        mock_get_paths.return_value = {"child": self.test_py_file, "parent": Path(self.temp_dir)}
        
        mock_result = MagicMock()
        mock_result.stdout = "Some output\n"
        mock_result.stderr = "Error occurred\n"
        mock_result.returncode = 1
        mock_subprocess.return_value = mock_result
        
        result = run_python_file(self.working_dir, "test_script.py")
        self.assertIn("STDOUT:", result)
        self.assertIn("STDERR:", result)
        self.assertIn("Process exited with code 1", result)
    
    @patch('functions.run_python.get_parent_child_paths')
    @patch('functions.run_python.subprocess.run')
    def test_no_output_produced(self, mock_subprocess, mock_get_paths):
        """Test execution with no output."""
        mock_get_paths.return_value = {"child": self.test_py_file, "parent": Path(self.temp_dir)}
        
        mock_result = MagicMock()
        mock_result.stdout = ""
        mock_result.stderr = ""
        mock_result.returncode = 0
        mock_subprocess.return_value = mock_result
        
        result = run_python_file(self.working_dir, "test_script.py")
        expected = "No output produced."
        self.assertEqual(result, expected)
    
    @patch('functions.run_python.get_parent_child_paths')
    @patch('functions.run_python.subprocess.run')
    def test_execution_with_args(self, mock_subprocess, mock_get_paths):
        """Test execution with command line arguments."""
        mock_get_paths.return_value = {"child": self.test_py_file, "parent": self.test_py_file.parent}
        
        mock_result = MagicMock()
        mock_result.stdout = "Arguments received\n"
        mock_result.stderr = ""
        mock_result.returncode = 0
        mock_subprocess.return_value = mock_result
        
        result = run_python_file(self.working_dir, "test_script.py", ["arg1", "arg2"])
        
        # Verify subprocess was called with correct arguments
        mock_subprocess.assert_called_once_with(
            ["python", str(self.test_py_file), "arg1", "arg2"],
            check=False,
            capture_output=True,
            text=True,
            timeout=30,
            cwd=Path(self.temp_dir)
        )
        
        self.assertIn("STDOUT:", result)
        self.assertIn("Arguments received", result)
    
    @patch('functions.run_python.get_parent_child_paths')
    @patch('functions.run_python.subprocess.run')
    def test_timeout_exception(self, mock_subprocess, mock_get_paths):
        """Test timeout exception handling."""
        mock_get_paths.return_value = {"child": self.test_py_file, "parent": Path(self.temp_dir)}
        mock_subprocess.side_effect = subprocess.TimeoutExpired("python", 30)
        
        result = run_python_file(self.working_dir, "test_script.py")
        self.assertIn("Error: executing Python file:", result)
    
    @patch('functions.run_python.get_parent_child_paths')
    @patch('functions.run_python.subprocess.run')
    def test_general_exception(self, mock_subprocess, mock_get_paths):
        """Test general exception handling."""
        mock_get_paths.return_value = {"child": self.test_py_file, "parent": Path(self.temp_dir)}
        mock_subprocess.side_effect = Exception("Something went wrong")
        
        result = run_python_file(self.working_dir, "test_script.py")
        expected = "Error: executing Python file: Something went wrong"
        self.assertEqual(result, expected)


class TestAssignmentCases(unittest.TestCase):
    """Test the specific cases mentioned in the assignment."""
    
    def test_assignment_cases(self):
        """Run the specific test cases from the assignment."""
        print("\n=== Assignment Test Cases ===")
        
        # Test case 1: run_python_file("calculator", "main.py")
        print("Test 1: run_python_file('calculator', 'main.py')")
        result1 = run_python_file("calculator", "main.py")
        print(f"Result: {result1}\n")
        
        # Test case 2: run_python_file("calculator", "main.py", ["3 + 5"])
        print("Test 2: run_python_file('calculator', 'main.py', ['3 + 5'])")
        result2 = run_python_file("calculator", "main.py", ["3 + 5"])
        print(f"Result: {result2}\n")
        
        # Test case 3: run_python_file("calculator", "tests.py")
        print("Test 3: run_python_file('calculator', 'tests.py')")
        result3 = run_python_file("calculator", "tests.py")
        print(f"Result: {result3}\n")
        
        # Test case 4: run_python_file("calculator", "../main.py") - should error
        print("Test 4: run_python_file('calculator', '../main.py')")
        result4 = run_python_file("calculator", "../main.py")
        print(f"Result: {result4}\n")
        
        # Test case 5: run_python_file("calculator", "nonexistent.py") - should error
        print("Test 5: run_python_file('calculator', 'nonexistent.py')")
        result5 = run_python_file("calculator", "nonexistent.py")
        print(f"Result: {result5}\n")


if __name__ == '__main__':
    unittest.main()