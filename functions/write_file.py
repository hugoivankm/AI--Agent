from functions.utilities import get_parent_child_paths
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
    except Exception as e:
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
