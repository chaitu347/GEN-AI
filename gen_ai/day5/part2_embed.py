import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

response = client.models.embed_content(
    model="gemini-embedding-001",
    contents=["Refunds are credited to your original payment method within 5 business days."],
)

vector = response.embeddings[0].values

print("How many numbers:", len(vector))
print("First 5 numbers:", vector[:5])