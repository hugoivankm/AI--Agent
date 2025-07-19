from functions.utilities import get_parent_child_paths

def get_file_content(working_directory, file_path):
   paths = get_parent_child_paths(working_directory, file_path)
   
   if not paths:
       return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
   _, child_path = paths.values()
   content = ""
   try:
       with open(child_path) as file:
           content = file.read()
       return content
   except Exception:
       return  f"Unable to read file: {file_path}"