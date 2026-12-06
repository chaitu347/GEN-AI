import os
import chromadb
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

text = """PASTE YOUR TEXT BLOCK HERE"""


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


db = chromadb.PersistentClient(path="chroma_db")
collection = db.get_or_create_collection(
    name="store_policy",
    metadata={"hnsw:space": "cosine"},
)

if collection.count() == 0:
    chunks = chunk_text(text, 20, 10)
    vectors = embed(chunks)
    ids = []
    for i in range(len(chunks)):
        ids.append("chunk_" + str(i + 1))
    collection.add(ids=ids, documents=chunks, embeddings=vectors)
    print("Embedded and stored", len(chunks), "chunks")
else:
    print("Already stored:", collection.count(), "chunks (no request for chunks)")

question = "what does the warranty cover?"
q_vector = embed([question])[0]

results = collection.query(query_embeddings=[q_vector], n_results=3)

print("Question:", question)
for i in range(len(results["ids"][0])):
    chunk_id = results["ids"][0][i]
    distance = results["distances"][0][i]
    doc = results["documents"][0][i]
    print(f"{1 - distance:.3f} {chunk_id}: {doc}")
    print()