
from sentence_transformers import SentenceTransformer

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

print("Loading local embedding model...")
model = SentenceTransformer(MODEL_NAME)
print("Embedding model ready.")

def generate_embedding(text: str):
    embedding = model.encode(
        text,
        normalize_embeddings=True
    )
    return embedding.tolist()


def generate_embeddings(texts: list[str]):
    embeddings = model.encode(
        texts,
        normalize_embeddings=True,
        batch_size=32,
        show_progress_bar=False
    )
    return embeddings.tolist()
