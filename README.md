# Autonomous Research Assistant

An AI-powered Autonomous Research Assistant that helps users research a topic, generate structured research reports, provide citations, and interact with the generated research through an intelligent chatbot.

The system uses a multi-agent architecture with LangGraph, Gemini, FastAPI, Streamlit, and SQLite-based conversation memory.

## Features

- User Authentication (JWT)
- Upload Multiple PDFs
- PDF Text Extraction
- Document Chunking
- FAISS Vector Database
- Retrieval-Augmented Generation (RAG)
- Multi-Agent Workflow
- AI Report Generation
- AI Chatbot 
- Download Report as PDF
- Docker Support

---

## Tech Stack

### Backend
- FastAPI
- Python
- LangChain
- LangGraph
- LangSmith
- JWT Authentication

### AI
- Google Gemini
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
- LLM Support
- Advanced Report Templates
- Source Citations

---

## Author

Sakshi Prajapati