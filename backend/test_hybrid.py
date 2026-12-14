
from app.rag.hybrid_search import hybrid_search

questions = [
    "What are the education loan processing charges?",
    "విద్యా రుణం ప్రాసెసింగ్ ఛార్జీలు ఎంత?",
    "एजुकेशन लोन की प्रोसेसिंग फीस कितनी है?"
]

for question in questions:

    print("\n" + "=" * 75)
    print("QUESTION:", question)

    results = hybrid_search.search(question, top_k=5)

    if not results:
        print("NO RESULTS FOUND")
        continue

    for index, result in enumerate(results, start=1):

        metadata = result["metadata"]

        print(f"\nResult {index}")
        print("Source:", metadata.get("source"))
        print("Page:", metadata.get("page"))
        print("Score:", round(result["score"], 5))
        print("Content:", result["text"][:300])
