import os
import csv
import json
import time
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

MODEL = "gemini-3.5-flash-lite"


def extract(text):
    prompt = f"""Extract the details from the text below.
If the text mentions several items, return a JSON list with one object per item.
If it mentions one item, return a list with one object.
Each object must have exactly these keys:
- name: the customer's personal name, or null if no person's name is given. Never put an item or the message text here.
- item: text, singular form, or null if not mentioned
- quantity: whole number, or null if not mentioned
- price_each: whole number in rupees, digits only, or null if not mentioned
- date: text, or null if not mentioned
- email: text, or null if not given
If only a total price is given for several items, divide it to get price_each.

Text: {text}"""

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0,
            response_mime_type="application/json",
        ),
    )
    return json.loads(response.text)


def read_messages(path):
    messages = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                messages.append(line)
    return messages


messages = read_messages("messages.txt")
rows = []

for number, text in enumerate(messages, start=1):
    print(f"Processing {number} of {len(messages)}...")

    try:
        result = extract(text)
    except Exception as error:
        print("  Failed:", error)
        continue

    if isinstance(result, dict):
        result = [result]

    for data in result:
        total = None
        if data["quantity"] and data["price_each"]:
            total = data["quantity"] * data["price_each"]

        rows.append({
            "message": text,
            "name": data["name"],
            "item": data["item"],
            "quantity": data["quantity"],
            "price_each": data["price_each"],
            "date": data["date"],
            "email": data["email"],
            "total": total,
        })

    time.sleep(1)

columns = ["message", "name", "item", "quantity", "price_each", "date", "email", "total"]

with open("results.csv", "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=columns)
    writer.writeheader()
    writer.writerows(rows)

print(f"Done. Saved {len(rows)} rows to results.csv")

expected = [
    (2, 45000),
    (3, 20000),
    (1, 12500),
    (None, None),
    (2, 2500),
    (3, 40000),
    (4, 350),
    (2, 1800),
    (10, 60),
    (1, 15000),
]
print("rows:", len(rows), "expected:", len(expected))
if len(rows) != len(expected):
    print("Row count does not match expected, so check the rows by hand.")
else:
    correct = 0
    for row, (exp_quantity, exp_price) in zip(rows, expected):
        if row["quantity"] == exp_quantity and row["price_each"] == exp_price:
            correct += 1
        else:
            print("MISMATCH:", row["message"])
            print("  got:", row["quantity"], row["price_each"], "expected:", exp_quantity, exp_price)
    print(f"Accuracy: {correct}/{len(expected)}")