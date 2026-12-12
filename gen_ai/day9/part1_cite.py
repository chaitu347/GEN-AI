from google.genai import types
from rag_core import client, MODEL, retrieve


def build_cite_prompt(question, texts):
    context = ""
    for number, text in enumerate(texts, start=1):
        context += f"[{number}] {text}\n"

    return f"""Answer the question using ONLY the text below.
After your answer, add a new line that starts with "Sources:" and lists the numbers of the pieces you used, like this: Sources: [1], [3]
If the text does not contain the answer, reply exactly: I don't know.

Text:
{context}
Question: {question}
Answer:"""


question = "what does the warranty cover?"

found = retrieve(question, 3)
texts = []
for score, number, chunk in found:
    texts.append(chunk)

response = client.models.generate_content(
    model=MODEL,
    contents=build_cite_prompt(question, texts),
    config=types.GenerateContentConfig(temperature=0),
)

print(response.text)