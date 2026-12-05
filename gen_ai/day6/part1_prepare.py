import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

documents = [
    "You can return any product within 7 days of delivery.",
    "We deliver across India in 3 to 5 working days.",
    "Payment can be made by UPI, credit card, or cash on delivery.",
    "To reset your password, click Forgot Password on the login page.",
    "Our customer support is available from 9 AM to 6 PM, Monday to Saturday.",
    "Refunds are credited to your original payment method within 5 business days.",
    "Laptops come with a one year manufacturer warranty.",
    "You can track your order using the tracking link sent to your email.",
    "Gift wrapping is available for a small extra fee.",
    "We do not ship to addresses outside India.",
]

response = client.models.embed_content(
    model="gemini-embedding-001",
    contents=documents,
)

doc_vectors = []
for item in response.embeddings:
    doc_vectors.append(item.values)

print("Documents:", len(documents))
print("Vectors:", len(doc_vectors))
print("Numbers in each vector:", len(doc_vectors[0]))