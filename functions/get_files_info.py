from functions.utilities import get_parent_child_paths
import os


def get_files_info(working_directory, directory=None):
    if directory is None:
        directory = "."

    paths = get_parent_child_paths(working_directory, directory)
    if paths:
        _, child = paths.values()

    if not paths:
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory\n'

    if not os.path.isdir(child):
        return f'Error: "{directory}" is not a directory\n'

    dir_list: str = ""
    try:
        for element in os.listdir(child):
            element_path = os.path.join(child, element)
            element_size = os.path.getsize(element_path)
            is_dir = os.path.isdir(element_path)
            dir_list += (
                f"- {element}: file_size={element_size} bytes, is_dir={is_dir}\n"
            )
        return dir_list
    except Exception as e:
        return f"Error: {e}"
