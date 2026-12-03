import os
import json
import time
from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai import errors

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

MODEL = "gemini-3.5-flash-lite"

# (message, expected quantity, expected price_each)
TESTS = [
    ("Hi, I'm Ravi Kumar. I bought 2 laptops on 12 March for 45000 rupees each.", 2, 45000),
    ("yo this is Priya, got 3 phones last friday at 20k each", 3, 20000),
    ("I want a refund!!", None, None),
    ("Paid 5000 total for 2 pens", 2, 2500),
    ("bought a dozen eggs at 6 rupees each", 12, 6),
    ("Anil here, ordered 2 sofas at 1.5 lakh each", 2, 150000),
    ("3 chairs for 4500 in total", 3, 1500),
    ("Ravi ne 3 laptops liye 40000 each pe", 3, 40000),
    ("half dozen mangoes at 30 each", 6, 30),
    ("two bikes, 90k each, Kiran", 2, 90000),
    ("I paid 2 lakh for 4 bikes", 4, 50000),
    ("Order: 5 cars, 2 crore each", 5, 20000000),
    ("one and a half dozen bananas at 4 each", 18, 4),
    ("10 chairs 25k total", 10, 2500),
    ("bought 7 pens for ₹3.5k", 7, 500),
    ("2 laptops, 45 thousand each", 2, 45000),
    ("5 pens @ Rs.12/-", 5, 12),
    ("Hi! when will my order arrive?", None, None),
    ("కిరణ్ 4 కుర్చీలు ఒక్కొక్కటి 2500", 4, 2500),
    ("3 dozen bananas at 6 each", 36, 6),
    ("two laptops, twenty five thousand each", 2, 25000),
    ("4 shirts at 1.2k each", 4, 1200),
    ("a couple of chairs at 3000 each", 2, 3000),
    ("8 mugs, 2 thousand 400 in total", 8, 300),

]

# ---------- Version A: the basic prompt from Day 3 ----------
BASIC_PROMPT = """Extract the details from the text below.
Return a JSON list with one object per item.
Each object must have exactly these keys:
- name: the customer's personal name, or null if no person's name is given
- item: text, singular form, or null if not mentioned
- quantity: whole number, or null if not mentioned
- price_each: whole number in rupees, digits only, or null if not mentioned
If only a total price is given for several items, divide it to get price_each."""

# ---------- Version B: system instruction + few-shot examples ----------
SYSTEM_TEXT = """You are a careful data-extraction assistant for an Indian online store.
You read short customer messages and return JSON only.
You never guess. If a detail is not in the message, use null.
Number rules:
- 1k = 1,000. 1 lakh = 100,000. 1 crore = 10,000,000.
- A dozen = 12. Half a dozen = 6.
- price_each is the price of ONE item. If only a total is given, divide it by the quantity.
- Numbers are plain whole numbers with no commas and no currency words."""

EXAMPLES = """Return a JSON list with one object per item, using the keys: name, item, quantity, price_each.

Text: Meena: 4 lamps at 2k each
Output: [{"name": "Meena", "item": "lamp", "quantity": 4, "price_each": 2000}]

Text: bought 6 notebooks for 300 total
Output: [{"name": null, "item": "notebook", "quantity": 6, "price_each": 50}]

Text: Where is my parcel?
Output: [{"name": null, "item": null, "quantity": null, "price_each": null}]"""


def extract(text, version):
    if version == "A":
        prompt = f"{BASIC_PROMPT}\n\nText: {text}"
        system = None
    else:
        prompt = f"{EXAMPLES}\n\nText: {text}\nOutput:"
        system = SYSTEM_TEXT

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0,
            response_mime_type="application/json",
            system_instruction=system,
        ),
    )
    reply = response.text
    if not reply:
        raise ValueError("Empty reply from model")
    return json.loads(reply)

def get_pair(result):
    if isinstance(result, dict):
        result = [result]
    if not result:
        return (None, None)
    first = result[0]
    return (first.get("quantity"), first.get("price_each"))

def extract_with_retry(text, version, tries=4):
    for attempt in range(tries):
        try:
            return extract(text, version)
        except errors.ClientError as e:
            if e.code in (429,503) and attempt < tries - 1:
                wait = 10 * (attempt + 1)
                print(f"  Rate limit, waiting {wait}s...")
                time.sleep(wait)
            else:
                raise
        except ValueError:
            if attempt < tries - 1:
                print("  Bad reply, trying again...")
                time.sleep(3)
            else:
                raise

def run_version(version):
    correct = 0
    errors_count = 0
    for message, exp_quantity, exp_price in TESTS:
        try:
            got = get_pair(extract_with_retry(message, version))
        except Exception as error:
            print("  ERROR (not counted):", message[:50], "|", str(error)[:100])
            errors_count += 1
            continue

        if got == (exp_quantity, exp_price):
            correct += 1
        else:
            print("  MISMATCH:", message)
            print("    got:", got, " expected:", (exp_quantity, exp_price))
        time.sleep(5)
    return correct, errors_count


for version in ["A", "B"]:
    print(f"Running version {version}...")
    correct, error_count = run_version(version)
    answered = len(TESTS) - error_count
    print(f"Version {version}: {correct}/{answered} answered correctly, {error_count} errors\n")