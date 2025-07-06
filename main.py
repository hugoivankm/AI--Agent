import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

user_prompt = ""
flags=[]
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

messages = [
    types.Content(role="user", parts=[types.Part(text=user_prompt)])
]

response = client.models.generate_content(model="gemini-2.0-flash-001", contents=messages)

if flags and flags[0] == "--verbose":
    print(f"User prompt: {user_prompt}")
    print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
    print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

print(response.text)

