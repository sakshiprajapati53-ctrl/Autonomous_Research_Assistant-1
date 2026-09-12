from service.pdf import load_pdf
from service.splitter import split_documents

documents = load_pdf("uploads/Machine Learning for Satellite.pdf")

chunks = split_documents(documents)

print(f"Total Documents: {len(documents)}")
print(f"Total Chunks: {len(chunks)}")

print(chunks[0].page_content)