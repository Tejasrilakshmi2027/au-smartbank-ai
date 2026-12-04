import pymupdf
from pathlib import Path


def load_pdf(file_path: str):

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(file_path)

    document = pymupdf.open(file_path)

    extracted_pages = []

    for page_number, page in enumerate(document):

        text = page.get_text("text")

        if text.strip():

            extracted_pages.append({
                "text": text,
                "page": page_number + 1,
                "source": path.name
            })

    document.close()

    return extracted_pages