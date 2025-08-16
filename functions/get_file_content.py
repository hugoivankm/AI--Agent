from functions.utilities import get_parent_child_paths
from configs.configs import MAX_CHARS
from google.genai import types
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


schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Read file contents specified by a file path, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file path to read contents from, relative to the working directory. If not provided an error is expected",
            ),
        },
        required=["file_path"]
    ),
)