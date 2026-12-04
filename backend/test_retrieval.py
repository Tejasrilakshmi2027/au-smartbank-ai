from app.rag.vector_store import search_documents


query = "What information is available about savings accounts?"

results = search_documents(query)

for index, document in enumerate(
    results["documents"][0]
):

    metadata = results["metadatas"][0][index]

    print("\nResult:", index + 1)
    print("Source:", metadata["source"])
    print("Page:", metadata["page"])
    print("Content:", document[:300])