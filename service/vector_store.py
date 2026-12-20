import os
from pathlib import Path
from langchain_community.vectorstores import FAISS
from service.embedding import get_embedding_model

# Project directory and FAISS database location
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "vector_db"
DB_PATH.mkdir(parents=True, exist_ok=True)

# Embedding model
embedding_model = None

def create_vector_store(chunks):
    """Create a new FAISS vector database."""

    if not chunks:
        raise ValueError("Cannot create vector store with empty chunks.")

    db = FAISS.from_documents(
        documents=chunks,
        embedding=get_embedding_model()
    )

    db.save_local(str(DB_PATH))
    print(f"[VECTOR STORE] Created database with {len(chunks)} chunks")
    return db

def load_vector_store():
    """Load an existing FAISS database."""

    index_file = DB_PATH / "index.faiss"
    metadata_file = DB_PATH / "index.pkl"

    # No database exists yet
    if not index_file.exists() and not metadata_file.exists():
        print("[VECTOR STORE] No existing database found.")
        return None

    # Detect incomplete or corrupted database files
    if not index_file.exists() or not metadata_file.exists():
        raise RuntimeError(
            "FAISS database is incomplete. Both index.faiss "
            "and index.pkl are required."
        )

    try:
        db = FAISS.load_local(
            str(DB_PATH),
            get_embedding_model(),
            allow_dangerous_deserialization=True
        )

        print("[VECTOR STORE] Database loaded successfully.")

        return db

    except Exception as e:
        raise RuntimeError(
            f"Failed to load FAISS database: {e}"
        ) from e

def add_documents(chunks):
    """Add new document chunks without deleting existing documents."""

    if not chunks:
        raise ValueError("No document chunks provided.")

    db = load_vector_store()

    if db is None:
        db = FAISS.from_documents(
            documents=chunks,
            embedding=get_embedding_model()
        )
    else:
        db.add_documents(chunks)

    db.save_local(str(DB_PATH))
    print(f"[VECTOR STORE] Added {len(chunks)} chunks successfully.")

    return db

def get_retriever():
    """Return an MMR-based retriever."""
    db = load_vector_store()
    if db is None:
        return None

    retriever = db.as_retriever(
        search_type="mmr",
        search_kwargs={
            "k": 5,
            "fetch_k": 20
        }
    )
    return retriever
