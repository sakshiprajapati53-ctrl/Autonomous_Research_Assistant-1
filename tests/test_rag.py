from service.rag import generate_report
from service.vector_store import get_retriever

retriever = get_retriever()

report = generate_report(
    retriever,
    "Generate a report on artificial intelligence in space industary"
)

print(report)