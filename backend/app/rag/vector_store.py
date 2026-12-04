
import chromadb
from app.rag.embeddings import (
    generate_embedding,
    generate_embeddings
)

client = chromadb.PersistentClient(path="./chroma_db")

collection = client.get_or_create_collection(
    name="au_bank_knowledge"
)


def store_chunks(chunks, batch_size=32):
    for start in range(0, len(chunks), batch_size):
        batch = chunks[start:start + batch_size]

        texts = [chunk["text"] for chunk in batch]
        embeddings = generate_embeddings(texts)

        ids = [
            f"{chunk['source']}_{chunk['page']}_{start + i}"
            for i, chunk in enumerate(batch)
        ]

        metadatas = [
            {
                "source": chunk["source"],
                "page": chunk["page"]
            }
            for chunk in batch
        ]

        collection.upsert(
            ids=ids,
            documents=texts,
            embeddings=embeddings,
            metadatas=metadatas
        )

        print(
            f"Indexed {min(start + batch_size, len(chunks))}"
            f"/{len(chunks)} chunks"
        )

    return collection.count()


def search_documents(query, top_k=5):
    query_embedding = generate_embedding(query)

    return collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, collection.count())
    )
