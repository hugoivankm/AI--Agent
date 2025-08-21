from functions.get_files_info import schema_get_files_info
from functions.get_file_content import schema_get_file_content
from functions.run_python import schema_run_python_file
from functions.write_file import schema_write_file
from functions.call_function import call_function

import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

user_prompt = ""
flags = []
usage = "Usage: python script.py <prompt> [--verbose]"

try:
    user_prompt = sys.argv[1]
    try:
        flags = sys.argv[2:]
    except IndexError:
        pass

    if not user_prompt:
        raise ValueError(f"Prompt can't be empty.\n{usage}")
    if len(sys.argv) > 3:
        raise ValueError(f"Expected exactly one prompt and optionally flags\n{usage}")
except IndexError:
    print(f"Expected exactly one prompt and optionally flags.\n{usage}")
    sys.exit(1)
except ValueError as ve:
    print(ve)
    sys.exit(1)

available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_content,
        schema_run_python_file,
        schema_write_file,
    ]
)

system_prompt = """
You are a helpful AI coding agent.

When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

- List files and directories
- Read file contents
- Execute Python files with optional arguments
- Write or overwrite files

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
"""

messages = [types.Content(role="user", parts=[types.Part(text=user_prompt)])]

CONFIG = types.GenerateContentConfig(
    tools=[available_functions], system_instruction=system_prompt
)

try:
    is_done = False
    for _ in range(20):
        response = client.models.generate_content(
            model="gemini-2.0-flash-001", contents=messages, config=CONFIG
        )

        for candidate in response.candidates:
            messages.append(candidate.content)
            if response.function_calls is None or len(response.function_calls) == 0:
                for part in candidate.content.parts:
                    if hasattr(part, "text") and part.text:
                        print(part.text)
                        is_done = True
                        break
        
        if is_done:
            break
        for function_call_part in response.function_calls:
            verbose = False
            if flags and flags[0] == "--verbose":
                verbose = True

            function_call_result = call_function(function_call_part, verbose)
            try:
                function_result = function_call_result.parts[0].function_response.response
            except Exception:
                raise ValueError("Response does not contain the expected fields.")

            messages.append(
                types.Content(role="user", parts=[types.Part(text=function_result['result'])])
            )
except Exception as e:
    print(f"An unexpected exception occcured: {e}")
