import os
import sys
from dotenv import load_dotenv
from google import genai

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

prompt = ""
try:
    prompt = sys.argv[1]
    if not prompt:
        raise ValueError("Prompt can't be empty.\nUsage: python script.py <prompt>")
    if len(sys.argv) != 2:
            raise ValueError("Expected exactly one prompt.\nUsage: python script.py <prompt>")
except IndexError:
    print("Expected exactly one prompt.\nUsage: uv run main.py <prompt>\nPlease provide exactly one prompt.")
    sys.exit(1)
except ValueError as ve:
    print(ve)
    sys.exit(1)


response = client.models.generate_content(
    model='gemini-2.0-flash-001', 
    contents=prompt)

print(response.text)
print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

