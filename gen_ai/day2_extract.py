import os
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types

# load_dotenv()
# client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# text = "I want a refund!!"

# prompt = f"""Extract the details from the text below.
# Reply with only JSON using exactly these keys:
# - name: text
# - item: text, singular form (for example "laptop")
# - quantity: whole number
# - price_each: whole number in rupees, digits only, no currency words
# - date: text
# - email: text, or null if not given

# Text: {text}"""

# response = client.models.generate_content(
#     model="gemini-3.5-flash-lite",
#     contents=prompt,
#     config=types.GenerateContentConfig(
#         temperature=0,
#         response_mime_type="application/json",
#     ),
# )

# print("Raw reply from the model:")
# print(response.text)

# data = json.loads(response.text)

# print("\nNow as a Python dictionary:")
# print("Name:", data["name"])
# print("Quantity:", data["quantity"])
# print("Email:", data["email"])
# print(data["item"])
# print(data["price_each"])
# print(data["date"])
# total = data["quantity"] * data["price_each"]
# print("Total bill:", total)

import os
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

messages = [
    "Hi, I'm Ravi Kumar. I bought 2 laptops on 12 March for 45000 rupees each. My email is ravi@example.com",
    "yo this is Priya, got 3 phones last friday at 20k each",
    "Order for Anil Reddy: one monitor, 12,500 rupees, delivered 5th Jan. Contact anil@mail.com",
    "I want a refund!!",
    "chaitu have five cars which are worth of fourty five crore",
    "Paid 5000 total for 2 pens",
"I bought a phone for 20k and a case for 500",
"Ravi ne 3 laptops liye 40000 each pe",
]


def extract(text):
    prompt = f"""Extract the details from the text below.
Reply with only JSON using exactly these keys:
- name: the customer's personal name, or null if no person's name is given. Never put an item or the message text here.
- item: text, singular form
- quantity: whole number, or null if not mentioned
- price_each: whole number in rupees, digits only, or null if not mentioned
- date: text
- email: text, or null if not given
-If the text mentions several items, return a JSON list with one object per item. If it mentions one item, return a list with one object.

Text: {text}"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0,
            response_mime_type="application/json",
        ),
    )
    return json.loads(response.text)


for text in messages:
    result = extract(text)

    if isinstance(result, dict):
        result = [result]

    for data in result:
        print(data)
        if not data["quantity"] or not data["price_each"]:
            print("-> missing details")
        else:
            print(data["item"], "->", data["quantity"] * data["price_each"])
        