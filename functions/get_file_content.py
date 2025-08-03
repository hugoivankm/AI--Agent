from functions.utilities import get_parent_child_paths
from configs.configs import MAX_CHARS
import os


def get_file_content(working_directory, file_path):
    paths = get_parent_child_paths(working_directory, file_path)

    if not paths:
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
    _, child_path = paths.values()

    content = ""
    if not os.path.isfile(child_path):
        return f'Error: File not found or is not a regular file: "{file_path}"'
    try:
        with open(child_path) as file:
            content = file.read()
        if len(content) >= MAX_CHARS:
            content = (
                content[:MAX_CHARS]
                + f'[...File "{file_path}" truncated at 10000 characters].'
            )
        return content
    except FileNotFoundError:
        return f"Error: The file {file_path} was not found."
    except PermissionError:
        return "Error: You don't have permission to access the file."
    except Exception:
        return f"Error: Unable to read file: {file_path}"
