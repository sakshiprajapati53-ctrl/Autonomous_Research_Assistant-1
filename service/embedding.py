from langchain_huggingface import HuggingFaceEmbeddings
# Model configuration
EMBEDDING_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

# Singleton embedding model
_embedding_model = None

def get_embedding_model():
    """Load and return the shared embedding model"""
    global _embedding_model
    if _embedding_model is None:
        print("[EMBEDDING] Loading embedding model")
        _embedding_model = HuggingFaceEmbeddings(
            model_name=EMBEDDING_MODEL_NAME
        )

        print("[EMBEDDING] Model loaded successfully")
    return _embedding_model

def generate_embeddings(texts):
    """Generate embeddings for a list of text strings"""
    if not texts:
        return []

    model = get_embedding_model()
    return model.embed_documents(texts)

def generate_query_embedding(text: str):
    """Generate embedding for a single search query."""

    if not text or not text.strip():
        raise ValueError("Query text cannot be empty.")

    model = get_embedding_model()
    return model.embed_query(text)
