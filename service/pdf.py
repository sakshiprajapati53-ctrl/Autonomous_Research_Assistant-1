from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader

def load_pdf(path: str):
    """Load a PDF and extract page-wise text with metadata."""
    pdf_path = Path(path)

    # Check file existence
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")
    # Check file extension
    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported.")

    # Check empty file
    if pdf_path.stat().st_size == 0:
        raise ValueError("The uploaded PDF file is empty.")

    try:
        loader = PyPDFLoader(str(pdf_path))
        documents = loader.load()
        if not documents:
            raise ValueError("No pages could be extracted from the PDF.")

        # Preserve useful metadata
        for document in documents:
            document.metadata["source"] = pdf_path.name

        print(f"[PDF] File: {pdf_path.name}")
        print(f"[PDF] Pages extracted: {len(documents)}")

        return documents

    except Exception as e:
        print(f"[PDF ERROR] {e}")
        raise RuntimeError(
            f"Unable to process PDF '{pdf_path.name}': {e}"
        ) from e
