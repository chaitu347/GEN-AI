import time
from cite_core import ask_with_sources

REVERSE = False

# (question, words that must appear in a correct answer, or None if the right answer is "I don't know")
TESTS = [
    ("what does the warranty cover?", ["factory defects"]),
    ("when is support open?", ["nine"]),
    ("how long do refunds take?", ["five"]),
    ("how long does delivery take?", ["three"]),
    ("how many days do I have to return a product?", ["seven"]),
    ("is delivery free?", ["500"]),
    ("what is offered on festival days?", ["gift wrapping"]),
    ("how much does a laptop cost?", None),
    ("can I change my delivery address?", None),
    ("who is your CEO?", None),
    ("what payment methods do you accept?", None),
    ("how can I contact support?", ["phone"]),
    ("how long is the warranty on laptops?", ["one year"]),
    ("what is the minimum order for free delivery?", ["500"]),
    ("how much is shipping for orders under 500 rupees?", None),
    ("do you offer an extended warranty?", None),
    ("which courier do you use?", None),
]


def is_refusal(reply):
    return "i don't know" in reply.lower().replace("’", "'")


answerable_total = 0
answer_correct = 0
citation_supports = 0
refuse_total = 0
refuse_clean = 0
invalid_total = 0
error_count = 0
extra_total = 0

for question, expected in TESTS:
    try:
        answer_text, cited, invalid = ask_with_sources(question, 3, REVERSE)
    except Exception as error:
        print("ERROR (not counted):", question, "|", str(error)[:100])
        error_count += 1
        continue

    invalid_total += len(invalid)
    refused = is_refusal(answer_text)
    cited_numbers = []
    for number, chunk in cited:
        cited_numbers.append(number)

    print(question)
    print("  answer:", answer_text)
    print("  cited chunks:", cited_numbers)

    if expected is None:
        refuse_total += 1
        clean = refused and len(cited) == 0
        if clean:
            refuse_clean += 1
        print("  refused with no sources:", clean)
    else:
        answerable_total += 1

        answer_ok = False
        if not refused:
            for word in expected:
                if word in answer_text.lower():
                    answer_ok = True
        if answer_ok:
            answer_correct += 1

        support_ok = False
        for number, chunk in cited:
            for word in expected:
                if word in chunk.lower():
                    support_ok = True
        if support_ok:
            citation_supports += 1

        for number, chunk in cited:
            has_word = False
            for word in expected:
                if word in chunk.lower():
                    has_word = True
            if not has_word:
                extra_total += 1
        print("Cited chunks with none of the expected words:", extra_total)

        print("  answer correct:", answer_ok, "| a cited chunk contains the answer:", support_ok)

    print()
    time.sleep(2)

print("REVERSE =", REVERSE)
print("Answerable, answer correct:", answer_correct, "/", answerable_total)
print("Answerable, a cited chunk contains the answer:", citation_supports, "/", answerable_total)
print("Unanswerable, refused with no sources:", refuse_clean, "/", refuse_total)
print("Invalid source labels:", invalid_total)
print("Errors (not counted):", error_count)