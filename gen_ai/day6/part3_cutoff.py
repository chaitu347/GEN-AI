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

# (question, does the FAQ contain the answer?)
questions = [
    ("how do I get my money back?", True),
    ("can I pay when the parcel arrives?", True),
    ("I forgot my login", True),
    ("is my computer covered if it breaks?", True),
    ("do you send things abroad?", True),
    ("when will my order reach me?", True),
    ("what time can I call someone for help?", True),
    ("what is the capital of France?", False),
    ("how do I cook biryani?", False),
    ("who won the cricket match yesterday?", False),
    ("can I get a job at your company?", False),
    ("what is your CEO's name?", False),
        ("how much does a laptop cost?", False),
    ("can I change my delivery address?", False),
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

texts = []
for question, has_answer in questions:
    texts.append(question)
question_vectors = embed(texts)

with_answer = []
without_answer = []

for i in range(len(questions)):
    question, has_answer = questions[i]
    q_vector = question_vectors[i]

    best_score = 0
    best_doc = ""
    for doc, d_vector in zip(documents, doc_vectors):
        score = similarity(q_vector, d_vector)
        if score > best_score:
            best_score = score
            best_doc = doc

    print(has_answer, round(best_score, 3), "|", question, "->", best_doc[:35])

    if has_answer:
        with_answer.append(best_score)
    else:
        without_answer.append(best_score)

print()
print("Lowest best-score among answerable questions:   ", round(min(with_answer), 3))
print("Highest best-score among unanswerable questions:", round(max(without_answer), 3))