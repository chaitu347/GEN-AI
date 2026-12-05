
import os
import math
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

documents = [
    "You can return any product within 7 days of delivery.",
    "We deliver across India in 3 to 5 working days.",
    "Payment can be made by UPI, credit card, or cash on delivery.",
    "To reset your password, click Forgot Password on the login page.",
    "Our customer support is available from 9 AM to 6 PM, Monday to Saturday.",
    "Refunds are credited to your original payment method within 5 business days.",
    "Laptops come with a one year manufacturer warranty.",
    "You can track your order using the tracking link sent to your email.",
    "Gift wrapping is available for a small extra fee.",
    "We do not ship to addresses outside India.",
]


def embed(texts):
    response = client.models.embed_content(
        model="gemini-embedding-001",
        contents=texts,
    )
    vectors = []
    for item in response.embeddings:
        vectors.append(item.values)
    return vectors


def similarity(a, b):
    dot = 0
    len_a = 0
    len_b = 0
    for x, y in zip(a, b):
        dot += x * y
        len_a += x * x
        len_b += y * y
    return dot / (math.sqrt(len_a) * math.sqrt(len_b))


doc_vectors = embed(documents)

question = "how do I get my money back?"
question_vector = embed([question])[0]

scored = []
for doc, vector in zip(documents, doc_vectors):
    score = similarity(question_vector, vector)
    scored.append((score, doc))

scored.sort(reverse=True)

print("Question:", question)
for score, doc in scored[:3]:
    print(round(score, 3), "-", doc)