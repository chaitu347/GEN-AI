import os
import math
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

text = """Our store offers free delivery on orders above 500 rupees. Delivery usually takes three to five working days across India. Returns are accepted within seven days of delivery if the product is unused and in its original packaging. Refunds are credited to the original payment method within five business days after the returned product is checked. Laptops carry a one year manufacturer warranty, which covers factory defects but not accidental damage. Customer support is available from nine in the morning to six in the evening, Monday to Saturday, by phone or email."""


def chunk_text(text, chunk_size, overlap):
    words = text.split()
    step = chunk_size - overlap
    chunks = []
    for start in range(0, len(words), step):
        piece = words[start:start + chunk_size]
        chunks.append(" ".join(piece))
        if start + chunk_size >= len(words):
            break
    return chunks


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


chunks = chunk_text(text, 20, 10)
chunk_vectors = embed(chunks)
print("Chunks:", len(chunks))

question = "can I return a used product?"
q_vector = embed([question])[0]

scored = []
for i in range(len(chunks)):
    score = similarity(q_vector, chunk_vectors[i])
    scored.append((score, i + 1, chunks[i]))

scored.sort(reverse=True)

print("Question:", question)
for score, number, chunk in scored[:3]:
    print(f"{score:.3f} chunk {number}: {chunk}")
    print()