from service.pdf import load_pdf
from service.splitter import split_documents
from service.vector_store import create_vector_store

documents = load_pdf("uploads/Machine Learning for Satellite.pdf")

chunks = split_documents(documents)
db = create_vector_store(chunks)

print("Vector Store Created Successfully")