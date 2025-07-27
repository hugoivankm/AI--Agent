from functions.utilities import get_parent_child_paths
import os

def write_file(working_directory, file_path, content):
   paths = get_parent_child_paths(working_directory, file_path)
   
   if not paths:
      return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
   _, child_path = paths.values()
    
   if not os.path.exists(child_path):
      os.makedirs(child_path)
      
   if not os.path.isfile(child_path):
      return f'Error: File not found or is not a regular file: "{file_path}"'
   
   try:
    with open(child_path, 'w') as f:
      f.write(content)
      return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
   except Exception as e:
      return f"Error: An unexpected exeception occurred while writing file content '{e}'"