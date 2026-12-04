cat = [9, 1]
kitten = [9, 2]
car = [1, 9]


def gap(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


print("cat and kitten:", gap(cat, kitten))
print("cat and car:", gap(cat, car))