
from main import generate_embedding

text = "Coral reefs are threatened by rising ocean temperatures."

print("Generating embedding...")

embedding = generate_embedding(
    text,
    "RETRIEVAL_DOCUMENT"
)

print("\nEmbedding generated successfully!")
print(f"Number of dimensions: {len(embedding)}")
print(f"First 10 values: {embedding[:10]}")
print(f"Data type: {type(embedding)}")
