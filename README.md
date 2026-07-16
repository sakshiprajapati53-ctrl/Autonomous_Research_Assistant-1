# Autonomous Research Assistant

An AI-powered Autonomous Research Assistant that analyzes multiple PDF documents, retrieves relevant information using Retrieval-Augmented Generation (RAG), and generates structured research reports.

## Features

- User Authentication (JWT)
- Upload Multiple PDFs
- PDF Text Extraction
- Document Chunking
- Hugging Face Embeddings
- FAISS Vector Database
- Retrieval-Augmented Generation (RAG)
- Multi-Agent Workflow
- AI Report Generation
- Download Report as PDF
- Docker Support

---

## Tech Stack

### Backend
- FastAPI
- Python
- LangChain
- LangGraph
- JWT Authentication

### AI
- Ollama
- Hugging Face
- FAISS
- Sentence Transformers

### Frontend
- Streamlit

### Deployment
- Docker

---

## Project Structure

```text
backend/
frontend/
uploads/
generated_reports/
Dockerfile
README.md
requirements.txt
```

---

## Installation

Clone the repository

```bash
git clone <https://github.com/sakshiprajapati53-ctrl/Autonomous_Research_Assistant-1.git>
```

Create a virtual environment

```bash
python -m venv venv
```

Activate the virtual environment

Windows

```bash
venv\Scripts\activate
```

Install dependencies

```bash
pip install -r requirements.txt
```

Run FastAPI

```bash
uvicorn main:app --reload
```

Run Streamlit

```bash
streamlit run app.py
```

---

## Future Improvements

- Web Search Integration
- Research Memory
- PostgreSQL Database
- Redis Cache
- Multi-LLM Support
- Advanced Report Templates
- Source Citations

---

## Author

Sakshi Prajapati