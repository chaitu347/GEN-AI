import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

temp = 1.5
for i in range(5):
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents="Pick a random number between 1 and 20. Reply with only the number.",
        config = types.GenerateContentConfig(temperature=temp)
    )
    print("temperature =", temp, "-> run", i + 1, ":", response.text.strip())