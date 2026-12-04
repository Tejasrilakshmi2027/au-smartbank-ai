from app.rag.hybrid_search import hybrid_search

questions = [
    "What is the AMB requirement for AU Value Savings Account?",
    "What are the debit card annual charges?",
    "What are the education loan processing charges?"
]

for question in questions:

    print("\n" + "=" * 70)
    print("QUESTION:", question)

    results = hybrid_search.search(question, top_k=5)

    for index, result in enumerate(results, start=1):

        metadata = result["metadata"]

        print(f"\nResult {index}")
        print("Source:", metadata.get("source"))
        print("Page:", metadata.get("page"))
        print("RRF Score:", round(result["score"], 5))
        print("Content:", result["text"][:350])