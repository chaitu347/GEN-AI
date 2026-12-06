text = """Our store offers free delivery on orders above 500 rupees. Delivery usually takes three to five working days across India. Returns are accepted within seven days of delivery if the product is unused and in its original packaging. Refunds are credited to the original payment method within five business days after the returned product is checked. Laptops carry a one year manufacturer warranty, which covers factory defects but not accidental damage. Customer support is available from nine in the morning to six in the evening, Monday to Saturday, by phone or email."""
words = text.split()
chunk_size = 20
overlap = 5
step = chunk_size - overlap

chunks = []
for start in range(0, len(words), step):
    piece = words[start:start + chunk_size]
    chunks.append(" ".join(piece))
    if start + chunk_size >= len(words):
        break

print("Total words:", len(words))
print("Number of chunks:", len(chunks))
print()

for number, chunk in enumerate(chunks, start=1):
    print(number, "-", chunk)
    print()