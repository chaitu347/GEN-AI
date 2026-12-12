import re
from google.genai import types
from rag_core import client, MODEL, retrieve


def build_cite_prompt(question, texts):
    context = ""
    for number, text in enumerate(texts, start=1):
        context += f"[{number}] {text}\n"

    return f"""Answer the question using ONLY the text below.
After your answer, add a new line that starts with "Sources:" and lists ONLY the numbers of the pieces that contain the information you used, for example: Sources: [2]
If the text does not contain the answer, reply exactly: I don't know. and do not add a Sources line.

Text:
{context}
Question: {question}
Answer:"""


def split_reply(reply):
    answer_lines = []
    sources_line = ""
    for line in reply.split("\n"):
        if line.strip().lower().startswith("sources:"):
            sources_line = line
        else:
            answer_lines.append(line)

    answer_text = "\n".join(answer_lines).strip()

    labels = []
    for n in re.findall(r"\d+", sources_line):
        labels.append(int(n))
    return answer_text, labels


def ask_with_sources(question, k=3, reverse=False):
    found = retrieve(question, k)
    if reverse:
        found = found[::-1]

    texts = []
    for score, number, chunk in found:
        texts.append(chunk)

    response = client.models.generate_content(
        model=MODEL,
        contents=build_cite_prompt(question, texts),
        config=types.GenerateContentConfig(temperature=0),
    )
    answer_text, labels = split_reply(response.text.strip())

    cited = []
    invalid = []
    for label in labels:
        if 1 <= label <= len(found):
            score, number, chunk = found[label - 1]
            cited.append((number, chunk))
        else:
            invalid.append(label)

    return answer_text, cited, invalid