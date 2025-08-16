from functions.utilities import get_parent_child_paths
import subprocess
from pathlib import Path
from google.genai import types
import os


def run_python_file(working_directory, file_path, args=[]):
    paths = get_parent_child_paths(working_directory, file_path)
    if not paths:
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    child_path: Path = paths.get("child", None)
    parent_path: Path = paths.get("parent", None)
    
    if not parent_path:
        return 'Error: Unable to access working directory'
    if not child_path or not child_path.exists():
        return f'Error: File "{file_path}" not found.'
    if not os.path.basename(child_path).endswith(".py"):
        return f'Error: "{file_path}" is not a Python file.'
    
    try:
        result = subprocess.run(
            ["python", str(child_path), *args],
            check=False,
            capture_output=True,
            text=True,
            timeout=30,
            cwd=parent_path,
        )

        if not result.stdout and not result.stderr:
            return "No output produced."

        result_string = f"STDOUT:\n{result.stdout}\nSTDERR:\n{result.stderr}\n"
        if result.returncode != 0:
            result_string += f"Process exited with code {result.returncode}\n"
        return result_string

    except Exception as e:
        return f"Error: executing Python file: {e}"



schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Run file specified by a file path, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file path for specified file to run, path is relative to the working directory. If not provided an error is expected",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING),
                description="Optional command-line arguments as a list of strings"
            )
        },
        required=["file_path"]
    ),
)