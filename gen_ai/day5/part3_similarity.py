import math

cat = [9, 1]
kitten = [9, 2]
car = [1, 9]


def similarity(a, b):
    dot = 0
    len_a = 0
    len_b = 0
    for x, y in zip(a, b):
        dot += x * y
        len_a += x * x
        len_b += y * y
    return dot / (math.sqrt(len_a) * math.sqrt(len_b))


print("cat and kitten:", round(similarity(cat, kitten), 3))
print("cat and car:", round(similarity(cat, car), 3))