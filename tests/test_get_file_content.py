import unittest
import sys
import tempfile
from pathlib import Path
from functions.get_file_content import get_file_content


class TestGetFilesContent(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        self.subdir = self.root / "mydir"
        self.subdir.mkdir()
        (self.subdir / "nested").mkdir()
        try:
            with open("tests/test_data/lorem.txt") as file:
                small_lorem = []
                large_lorem = []
                LARGE_FILE_WORD_COUNT = 11000
                for line in file:
                    for word in line.split():
                        small_lorem.append(word.strip())
                while(len(large_lorem) < LARGE_FILE_WORD_COUNT):
                    for word in small_lorem:
                        large_lorem.append(word.strip())
            (self.subdir / "small.txt").write_text(" ".join(small_lorem))
            (self.subdir / "large.txt").write_text(" ".join(large_lorem))
        except FileNotFoundError:
            print("Error: The file test_data/lorem.txt was not found.")
            sys.exit(1)
        except Exception as e:
            print(f"An error occurred: {e}")
            sys.exit(1)          

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_file_reads_correctly(self):
        working_dir = self.root
        file_path = self.subdir /  "small.txt"
        expected_content = "..."
        
        expected_file = self.subdir / "small.txt"
        try:
            with open(expected_file, 'r') as file:
                expected_content = file.read()
        except FileNotFoundError:
            print("Error: The file test_data/lorem.txt was not found.")
            sys.exit(1)
        except Exception as e:
            print(f"An error occurred: {e}")
            sys.exit(1)
        
        actual_content = get_file_content(str(working_dir), str(file_path))

        self.assertEqual(actual_content, expected_content)

    def test_errors_on_file_outside_workdir(self):
        working_dir = self.root
        file_path = "/outside.txt"
        expected_error_message = f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

        actual_result = get_file_content(working_dir, file_path)

        self.assertEqual(actual_result, expected_error_message)
        
    def test_errors_on_not_a_file(self):
        working_dir = self.root
        file_path = "test_dir/not_a_file/"
        expected_error_message = f'Error: File not found or is not a regular file: "{file_path}"'
        
        actual_result = get_file_content(working_dir, file_path)

        self.assertEqual(actual_result, expected_error_message)
        
    def test_truncates_on_large_file(self):
        working_dir = self.root
        file_path = self.subdir / "large.txt"
        expected_footer_message = f'[...File "{file_path}" truncated at 10000 characters].' 
        
        actual_result = get_file_content(working_dir, file_path)
        
        if not actual_result:
            self.fail("Error: no content from get_file_content")
        
        self.assertTrue(len(actual_result) > 10000 and expected_footer_message in actual_result)

if __name__ == "__main__":
    unittest.main()