from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
import os

embedding_model = None
def get_embedding_model():
    global embedding_model

    if embedding_model is None:
        embedding_model = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )
    return embedding_model

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "..", "vector_db")
os.makedirs(DB_PATH, exist_ok=True)

def create_vector_store(chunks):
    """
    Create FAISS index from document chunks
    """

    db = FAISS.from_documents(
        documents=chunks,
        embedding=get_embedding_model()
    )

    db.save_local(DB_PATH)

    return db


def load_vector_store():
    """
    Load existing FAISS index
    """

    index_file = os.path.join(DB_PATH, "index.faiss")
    if not os.path.exists(DB_PATH):
        return None

    db = FAISS.load_local(
        DB_PATH,
        get_embedding_model(),
        allow_dangerous_deserialization=True
    )

    return db

def add_documents(chunks):
    db = load_vector_store()

    if db is None:
        db = FAISS.from_documents(chunks, get_embedding_model())
    else:
        db.add_documents(chunks)

    db.save_local(DB_PATH)

    return db

def get_retriever():

    db = load_vector_store()

    if db is None:
        return None
    
    TOP_K = 5
    FETCH_K = 20

    retriever = db.as_retriever(
        search_type="mmr",
        search_kwargs={
        "k": TOP_K,
        "fetch_k": FETCH_K
        }
    )

    return retriever