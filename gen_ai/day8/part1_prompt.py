question = "how much does a laptop cost?"

chunks = [
    "year manufacturer warranty, which covers factory defects but not accidental damage. Customer support is available from nine in the morning",
    "after the returned product is checked. Laptops carry a one year manufacturer warranty, which covers factory defects but not accidental",
    "yes"
]

context = ""
for number, chunk in enumerate(chunks, start=1):
    context += f"[{number}] {chunk}\n"

prompt = f"""Answer the question using ONLY the text below.
If the text does not contain the answer, reply exactly: I don't know.

Text:
{context}
Question: {question}
Answer:"""

print(prompt)