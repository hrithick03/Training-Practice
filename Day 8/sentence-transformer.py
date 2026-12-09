from sentence_transformers import SentenceTransformer

model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

sentence = "I love Python"
embedding = model.encode(sentence)

print("Number of values:", len(embedding))
print("Embedding Shape :", embedding.shape)
print("Embedding values:", embedding)
