import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

candidates = [
    "gemini-3.7-flash",
    "gemini-3.6-flash",
    "gemini-3.5-flash",
    "gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite",
    "gemma-4-26b-a4b-it",
    "gemma-4-31b-it",
]

for name in candidates:
    try:
        r = client.models.generate_content(model=name, contents="Say hi in 3 words.")
        print("WORKS:", name, "->", r.text.strip())
    except Exception as e:
        print("FAILED:", name, "->", str(e)[:90])