
from pathlib import Path

from app.rag.document_loader import load_pdf
from app.rag.chunking import create_chunks
from app.rag.vector_store import store_chunks

RAW_FOLDER = Path("data/raw")

def ingest_document(file_path):
    print(f"\nLoading: {file_path.name}")

    pages = load_pdf(str(file_path))
    print("Extracted pages:", len(pages))

    chunks = create_chunks(pages)
    print("Created chunks:", len(chunks))

    total = store_chunks(chunks)
    print("Total indexed chunks:", total)


if __name__ == "__main__":
    pdf_files = sorted(RAW_FOLDER.glob("*.pdf"))

    if not pdf_files:
        print("No PDF files found!")
    else:
        print("Found", len(pdf_files), "PDF files")

        for pdf_file in pdf_files:
            if pdf_file.stem.lower() == "sample":
                print("Skipping old sample PDF:", pdf_file.name)
                continue

            try:
                ingest_document(pdf_file)
            except Exception as error:
                print(f"Failed: {pdf_file.name}")
                print("Error:", error)
