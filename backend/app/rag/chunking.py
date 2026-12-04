def create_chunks(
    pages,
    chunk_size=800,
    overlap=120
):

    chunks = []

    for page in pages:

        words = page["text"].split()

        start = 0

        while start < len(words):

            end = min(
                start + chunk_size,
                len(words)
            )

            chunk_text = " ".join(
                words[start:end]
            )

            if chunk_text.strip():

                chunks.append({
                    "text": chunk_text,
                    "page": page["page"],
                    "source": page["source"]
                })

            if end == len(words):
                break

            start = end - overlap

    return chunks