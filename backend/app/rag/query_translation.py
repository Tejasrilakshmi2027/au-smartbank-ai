
import json
import re
import time

from google import genai
from google.genai import types

from app.config import settings


client = genai.Client(api_key=settings.GEMINI_API_KEY)


LOCAL_TRANSLATIONS = {
    # Telugu
    "విద్యా రుణం": "education loan",
    "ప్రాసెసింగ్ ఛార్జీలు": "processing charges",
    "ప్రాసెసింగ్ ఫీజు": "processing fee",
    "ఎంత": "what is the amount",

    # Hindi
    "एजुकेशन लोन": "education loan",
    "शिक्षा ऋण": "education loan",
    "प्रोसेसिंग फीस": "processing fee",
    "प्रोसेसिंग शुल्क": "processing charges",
    "कितनी है": "what is the amount",
    "कितना है": "what is the amount",
}


def detect_language_script(text: str) -> str:

    if re.search(r"[\u0C00-\u0C7F]", text):
        return "Telugu"

    if re.search(r"[\u0900-\u097F]", text):
        return "Hindi"

    return "English"


def local_translate_query(question: str) -> str:
    """Translate known banking phrases without an API call."""

    translated = question

    for original, english in sorted(
        LOCAL_TRANSLATIONS.items(),
        key=lambda item: len(item[0]),
        reverse=True
    ):
        translated = translated.replace(original, english)

    # Remove punctuation left from the original query.
    translated = re.sub(r"[^\w\s₹%.-]", " ", translated)
    translated = re.sub(r"\s+", " ", translated).strip()

    return translated


def translate_query_for_retrieval(question: str) -> str:

    language = detect_language_script(question)

    if language == "English":
        return question

    prompt = f"""
Translate this banking question into English.

Only translate the question. Do not answer it.
Preserve product names and financial terminology.
Return JSON only:

{{
    "translated_query": "English translation"
}}

Question:
{question}
"""

    # Try Gemini twice.
    for attempt in range(2):

        try:
            response = client.models.generate_content(
                model=settings.GEMINI_MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0
                )
            )

            result = json.loads(response.text or "{}")
            translated = result.get("translated_query")

            if isinstance(translated, str) and translated.strip():
                return translated.strip()

        except Exception as error:
            print(
                f"Translation attempt {attempt + 1} failed: {error}"
            )

            if attempt == 0:
                time.sleep(2)

    # Use local vocabulary when Gemini is unavailable.
    fallback = local_translate_query(question)

    if fallback != question:
        print("Using local banking translation fallback.")
        return fallback

    raise ValueError(
        "Unable to translate this question. "
        "Please retry or rephrase it."
    )
