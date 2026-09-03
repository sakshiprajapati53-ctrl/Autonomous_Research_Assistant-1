from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings

embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

db = FAISS.load_local(
    "vector_db",
    embedding_model,
    allow_dangerous_deserialization=True
)

print("Vector DB successfully loaded!")
print("Total chunks:", len(db.docstore._dict))

for i, (doc_id, doc) in enumerate(db.docstore._dict.items(), 1):
    print("\n" + "=" * 70)
    print(f"CHUNK {i}")
    print("=" * 70)

    print("\nTEXT:")
    print(doc.page_content)

    print("\nMETADATA:")
    print(doc.metadata)

# for index.pkl
import pickle

with open("vector_db/index.pkl", "rb") as f:
    data = pickle.load(f)

print(data)