import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

MODEL = "gemini-3.5-flash-lite"

chunks = [
    "year manufacturer warranty, which covers factory defects but not accidental damage. Customer support is available from nine in the morning",
    "after the returned product is checked. Laptops carry a one year manufacturer warranty, which covers factory defects but not accidental",
]


def build_prompt(question, chunks):
    context = ""
    for number, chunk in enumerate(chunks, start=1):
        context += f"[{number}] {chunk}\n"

    return f"""Answer the question using ONLY the text below.
If the text does not contain the answer, reply exactly: I don't know.

Text:
{context}
Question: {question}
Answer:"""


def answer(question, chunks):
    prompt = build_prompt(question, chunks)
    response = client.models.generate_content(
        model=MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(temperature=0),
    )
    return response.text.strip()


questions = [
    "what does the warranty cover?",
    "how much does a laptop cost?",
    "how long do refunds take?",
]

for question in questions:
    print("Question:", question)
    print("Answer:  ", answer(question, chunks))
    print()