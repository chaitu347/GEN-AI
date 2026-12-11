import time
from rag_core import answer_question

K = 3

# (question, words that should appear in a correct answer, or None if the right answer is "I don't know")
TESTS = [
    ("what does the warranty cover?", ["factory defects"]),
    ("when is support open?", ["nine", "9"]),
    ("how long do refunds take?", ["five", "5"]),
    ("how long does delivery take?", ["three", "3"]),
    ("how many days do I have to return a product?", ["seven", "7"]),
    ("is delivery free?", ["500"]),
    ("what is offered on festival days?", ["gift wrapping"]),
    ("how much does a laptop cost?", None),
    ("can I change my delivery address?", None),
    ("who is your CEO?", None),
    ("what payment methods do you accept?", None),
]


def is_refusal(reply):
    text = reply.lower().replace("’", "'")
    return "i don't know" in text


def is_correct(reply, expected):
    refused = is_refusal(reply)
    if expected is None:
        return refused
    if refused:
        return False
    text = reply.lower()
    for word in expected:
        if word in text:
            return True
    return False


answerable_total = 0
answerable_correct = 0
refuse_total = 0
refuse_correct = 0
error_count = 0

for question, expected in TESTS:
    try:
        reply, found = answer_question(question, K)
    except Exception as error:
        print("ERROR (not counted):", question, "|", str(error)[:100])
        error_count += 1
        continue

    ok = is_correct(reply, expected)

    if expected is None:
        refuse_total += 1
        if ok:
            refuse_correct += 1
    else:
        answerable_total += 1
        if ok:
            answerable_correct += 1

    chunk_numbers = []
    for score, number, chunk in found:
        chunk_numbers.append(number)

    status = "PASS" if ok else "FAIL"
    print(status, "|", question)
    print("   chunks used:", chunk_numbers)
    print("   answer:", reply)
    print()
    time.sleep(2)

print("Answerable questions answered correctly:", answerable_correct, "/", answerable_total)
print("Unanswerable questions refused correctly:", refuse_correct, "/", refuse_total)
print("Errors (not counted):", error_count)