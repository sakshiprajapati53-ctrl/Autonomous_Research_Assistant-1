from service.vector_store import get_retriever

retriever = get_retriever()
docs = retriever.invoke("Artificial Intelligence")
print(f"Total Documents: {len(docs)}")
for i, doc in enumerate(docs, start=1):
    print("=" * 40)
    print(f"Chunk {i}")
    print(doc.page_content[:300])