import os
import math
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

sentences = [
    "Refunds are credited to your original payment method within 5 business days.",
    "how do I get my money back?",
    "Gift wrapping is available for a small extra fee.",
    "Your money will be returned to the card you paid with in about a week.",
    "It is going to rain in Hyderabad tomorrow.",
]

response = client.models.embed_content(
    model="gemini-embedding-001",
    contents=sentences,
)

vectors = []
for item in response.embeddings:
    vectors.append(item.values)


def similarity(a, b):
    dot = 0
    len_a = 0
    len_b = 0
    for x, y in zip(a, b):
        dot += x * y
        len_a += x * x
        len_b += y * y
    return dot / (math.sqrt(len_a) * math.sqrt(len_b))


print("refund vs money back:   ", round(similarity(vectors[0], vectors[1]), 3))
print("refund vs gift wrap:    ", round(similarity(vectors[0], vectors[2]), 3))
print("money back vs gift wrap:", round(similarity(vectors[1], vectors[2]), 3))
print("refund vs reworded:", round(similarity(vectors[0], vectors[3]), 3))
print("refund vs weather: ", round(similarity(vectors[0], vectors[4]), 3))