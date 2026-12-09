import os
import json
import math
import time
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

MODEL = "gemini-3.5-flash-lite"
EMBED_MODEL = "gemini-embedding-001"
CACHE_FILE = os.path.join("..", "day7", "chunks_cache.json")
TOP_K = 3

if not os.path.exists(CACHE_FILE):
    print("Cache file not found. Run part4_cache.py in the day7 folder first.")
    raise SystemExit

with open(CACHE_FILE, "r", encoding="utf-8") as f:
    data = json.load(f)

chunks = data["chunks"]
chunk_vectors = data["vectors"]


def embed(texts):
    response = client.models.embed_content(model=EMBED_MODEL, contents=texts)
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


def retrieve(question, k):
    q_vector = embed([question])[0]
    scored = []
    for i in range(len(chunks)):
        score = similarity(q_vector, chunk_vectors[i])
        scored.append((score, i + 1, chunks[i]))
    scored.sort(reverse=True)
    return scored[:k]


def build_prompt(question, texts):
    context = ""
    for number, text in enumerate(texts, start=1):
        context += f"[{number}] {text}\n"

    return f"""Answer the question using ONLY the text below.
If the text does not contain the answer, reply exactly: I don't know.

Text:
{context}
Question: {question}
Answer:"""


def answer(question, texts):
    response = client.models.generate_content(
        model=MODEL,
        contents=build_prompt(question, texts),
        config=types.GenerateContentConfig(temperature=0),
    )
    return response.text.strip()


questions = [
    "what does the warranty cover?",
    "when is support open?",
    "how long do refunds take?",
    "what is offered on festival days?",
    "how much does a laptop cost?",
    "can I change my delivery address?",
    "who is your CEO?",
]

for question in questions:
    found = retrieve(question, TOP_K)

    texts = []
    for score, number, chunk in found:
        texts.append(chunk)

    print("Question:", question)
    for score, number, chunk in found:
        print(f"  chunk {number} ({score:.3f})")
    print("Answer:  ", answer(question, texts))
    print()
    time.sleep(2)