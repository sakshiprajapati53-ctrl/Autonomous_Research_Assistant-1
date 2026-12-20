from langchain_text_splitters import RecursiveCharacterTextSplitter

def split_documents(
    documents,
    chunk_size: int = 1000,
    chunk_overlap: int = 200
):
    """Split documents into smaller chunks while preserving metadata."""
    if not documents:
        raise ValueError("No documents provided for splitting")
    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than zero")
    if chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise ValueError("Chunk overlap must be non-negative and smaller than chunk size")

    # Remove documents with empty content
    valid_documents = [
        doc for doc in documents
        if doc.page_content and doc.page_content.strip()
    ]

    if not valid_documents:
        raise ValueError("No readable text found in the documents")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
        add_start_index=True
    )

    chunks = splitter.split_documents(valid_documents)
    print(f"[SPLITTER] Original documents: {len(documents)}")
    print(f"[SPLITTER] Valid documents: {len(valid_documents)}")
    print(f"[SPLITTER] Generated chunks: {len(chunks)}")

    return chunks
