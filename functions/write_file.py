from functions.utilities import get_parent_child_paths
from google.genai import types
import os


def write_file(working_directory, file_path, content):
    paths = get_parent_child_paths(working_directory, file_path)

    if not paths:
        return f'Error: Cannot write "{file_path}" as it is outside the permitted working directory'
    child_path = paths.get("child", None)

    try:
        child_parent_dir = os.path.dirname(child_path)
        if child_parent_dir and not os.path.exists(child_path):
            os.makedirs(child_parent_dir, exist_ok=True)
            with open(child_path, "x") as f:
                f.write("")
    except OSError as ose:
        return f"Error: Could not create parent directories for or file for '{file_path}': {ose}"
    except Exception:
        return "Error: Invalid paths returned"

    try:
        with open(child_path, "w", encoding="utf-8") as f:
            f.write(content)
        return (
            f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
        )
    except Exception as e:
        return (
            f"Error: An unexpected exception occurred while writing file content '{e}'"
        )



schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Write file contents specified by a file path, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file path to read contents from, relative to the working directory. If not provided an error is expected",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="Contents to be written in the file"
            )
        },
        required=["file_path", "content"]
    ),
)