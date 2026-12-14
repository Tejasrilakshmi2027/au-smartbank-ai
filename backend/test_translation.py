
from app.rag.query_translation import (
    detect_language_script,
    translate_query_for_retrieval
)

questions = [
    "What are the education loan processing charges?",
    "విద్యా రుణం ప్రాసెసింగ్ ఛార్జీలు ఎంత?",
    "एजुकेशन लोन की प्रोसेसिंग फीस कितनी है?"
]

for question in questions:

    print("\n" + "=" * 65)
    print("Original:", question)
    print("Detected language:", detect_language_script(question))

    try:
        translated = translate_query_for_retrieval(question)
        print("Retrieval query:", translated)

    except Exception as error:
        print("ERROR:", error)
