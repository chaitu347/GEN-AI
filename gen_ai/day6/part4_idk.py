import os
import math
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

CUTOFF = 0.60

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


def search(question, doc_vectors):
    q_vector = embed([question])[0]
    best_score = 0
    best_doc = ""
    for doc, d_vector in zip(documents, doc_vectors):
        score = similarity(q_vector, d_vector)
        if score > best_score:
            best_score = score
            best_doc = doc
    return best_score, best_doc


doc_vectors = embed(documents)
print("Ready. Type a question, or type quit.\n")

while True:
    question = input("Question: ")
    if question.strip().lower() == "quit":
        break
    if not question.strip():
        continue

    score, doc = search(question, doc_vectors)

    if score >= CUTOFF:
        print(f"  Answer ({score:.3f}): {doc}\n")
    else:
        print(f"  I don't know. (best score {score:.3f}, below {CUTOFF})\n")