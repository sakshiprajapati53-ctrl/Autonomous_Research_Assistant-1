# Autonomous Research Assistant

An AI-powered research application that helps users investigate a topic, generate structured research reports, view citations, and ask follow-up questions about their research through an AI chatbot.

The application uses a multi-agent workflow orchestrated with **LangGraph**. The project is also being upgraded with a **Data Control Harness**: a control and evaluation layer intended to make research runs more reliable, traceable, bounded, and measurable.

> **Project status:** The existing research assistant features and the Data Control Harness should be treated separately. The harness is under implementation; planned controls described below are not claims that every feature is already complete.

---

## Features

### Existing application capabilities

- User authentication using JWT
- Upload multiple PDF documents
- PDF text extraction
- Document chunking
- FAISS vector database
- Retrieval-Augmented Generation (RAG)
- Multi-agent research workflow
- AI-generated structured research reports
- AI chatbot for interacting with research
- Download generated reports as PDF
- Docker support

### Data Control Harness — in progress

The harness is being developed to control and evaluate the research workflow around the existing agents.

Its intended responsibilities include:

- **Input and run control:** validate research requests and initialize a traceable run context.
- **Workflow orchestration:** coordinate execution of the research graph and track run status.
- **Context management:** prepare and manage the context passed into research steps.
- **Tool-use control:** define and enforce which tools can be used during a run.
- **Data and evidence validation:** check source metadata, duplicate documents, evidence quality, and traceability.
- **Quality gates:** identify missing research objectives, weak evidence, unsupported claims, and citation issues.
- **Iteration control:** limit retries and additional research iterations.
- **Observability:** record useful run metadata, node activity, errors, and execution time.
- **Evaluation:** measure output quality against a fixed set of research questions.

The harness is intended to control the research workflow; it does not replace the specialist agents that perform planning, retrieval, research, critique, gap analysis, citation processing, or report writing.

---

## High-Level Architecture

```text
User
 |
 v
Frontend (Streamlit)
 |
 v
Backend API (FastAPI)
 |
 +--> Authentication
 |
 +--> Research request
       |
       v
   Data Control Harness (under implementation)
       |
       +--> Input validation and run initialization
       +--> Context and execution controls
       +--> Workflow monitoring
       |
       v
   LangGraph Research Workflow
       |
       +--> Planning
       +--> Document retrieval (RAG / FAISS)
       +--> Research agents
       +--> Evidence and source evaluation
       +--> Critic and gap analysis
       +--> Citation processing
       +--> Report writing
       |
       v
   Harness quality checks and iteration decision
       |
       v
   Research report and run metadata

User <--> AI Chatbot <--> Research interaction
```

*This is a conceptual overview. The actual node names, routes, and execution order should follow the current implementation.*

---

## Data Control Harness

### Why introduce a harness?

A multi-agent workflow can generate a report, but successful execution alone does not guarantee that the research is complete, evidence-backed, or reproducible.

The Data Control Harness is intended to add a control layer around the research workflow. It will monitor execution, validate intermediate data, apply quality checks, and decide whether another research iteration is needed within configured limits.

### Intended execution lifecycle

1. **Validate input** — check that the research request is usable and meets configured constraints.
2. **Initialize a run** — create a run identifier and initialize research state and metadata.
3. **Prepare context** — provide relevant context to the research workflow.
4. **Execute the graph** — run the LangGraph workflow and track progress and failures.
5. **Validate data and evidence** — check source metadata, duplicates, evidence quality, and citation traceability.
6. **Apply quality gates** — assess research-objective coverage and identify unsupported or weakly supported claims.
7. **Control iterations** — continue research when gaps remain and configured limits allow it.
8. **Finalize the run** — return the report with appropriate status and diagnostic metadata.

### Planned control areas

| Control area | Intended purpose |
|---|---|
| Input validation | Reject or handle invalid research requests |
| Run management | Track each research execution with a unique run ID |
| Context management | Manage context supplied to workflow nodes |
| Tool control | Restrict and track tool access |
| Evidence validation | Check evidence quality and source metadata |
| Citation validation | Check whether report claims can be traced to evidence and citations |
| Quality gates | Detect missing objectives and research weaknesses |
| Iteration limits | Prevent unbounded research loops |
| Observability | Track status, errors, node activity, and latency |
| Evaluation | Measure quality and reliability across a repeatable test set |

### Evaluation plan

The planned evaluation will use a fixed set of approximately **20–30 representative research questions**. The system can be assessed before and after harness controls using consistent prompts and configuration.

Potential metrics:

- Citation correctness and claim-to-source support
- Evidence coverage of research objectives
- Relevance of retrieved sources
- Completeness of the final report
- Successful run rate
- Execution latency
- Token or API usage, where measurable

Evaluation results should be recorded rather than assuming that the harness improves quality. Any improvement claims should be supported by measured results.

---

## Tech Stack

### Backend
- FastAPI
- Python
- LangChain
- LangGraph
- LangSmith
- JWT authentication

### AI and Retrieval
- Google Gemini
- FAISS
- Sentence Transformers
- Retrieval-Augmented Generation (RAG)

### Frontend
- Streamlit

### Data and Storage
- SQLite (where used by the current application)
- FAISS vector store

### Deployment
- Docker

*The exact dependencies and configured services may vary by branch or deployment. Refer to `requirements.txt`, environment configuration, and the source code for the current setup.*

---

## Project Structure

```text
.
├── backend/
├── frontend/
├── generated_reports/
├── Dockerfile
├── requirements.txt
└── README.md
```

The structure above is a high-level overview. Refer to the repository for the complete directory and module layout.

---

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/sakshiprajapati53-ctrl/Autonomous_Research_Assistant-1.git
cd Autonomous_Research_Assistant-1
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

**Windows PowerShell**

```powershell
.\venv\Scripts\Activate.ps1
```

**Windows Command Prompt**

```bat
venv\Scripts\activate.bat
```

**macOS / Linux**

```bash
source venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create and configure the environment variables required by your local setup, such as model-provider API keys and application authentication settings.

Do not commit `.env` files, API keys, JWT secrets, or other credentials to GitHub.

### 6. Run the application

Run the commands from the directories that contain the corresponding entry-point files.

**FastAPI backend**

```bash
uvicorn main:app --reload
```

**Streamlit frontend**

```bash
streamlit run app.py
```

> If `main.py` or `app.py` is inside a subdirectory, adjust the working directory or module path to match the repository. Use the actual entry points in your current branch.

---

## Future Improvements

Potential future work includes:

- More robust research memory and conversation-state management
- PostgreSQL for production-oriented relational storage
- Redis caching where it provides a measurable benefit
- Additional LLM provider support
- Advanced report templates
- Stronger source and citation verification
- More comprehensive automated tests
- Production deployment and monitoring

Web and academic research integrations should be listed here only if they are not already implemented in the current branch.

---

## Current Development Roadmap

- [ ] Complete Data Control Harness input validation
- [ ] Add run IDs and run-context management
- [ ] Implement context and tool-use controls
- [ ] Add evidence and source validation
- [ ] Add citation-support and quality checks
- [ ] Enforce bounded research iterations
- [ ] Add structured run logging and error tracking
- [ ] Build a repeatable evaluation set of 20–30 research questions
- [ ] Compare baseline and harness-enabled results

Update this checklist as features are implemented and tested.

---

## Design Principle

**Research agents do the research; the Data Control Harness controls, validates, and evaluates the research process.**

The objective is to improve the reliability, traceability, and measurable quality of the existing multi-agent system without adding agents or complexity unnecessarily.

---

# Autonomous Research Assistant

<sub>**UNDER ACTIVE DEVELOPMENT — Autonomous Research Assistant 1**</sub>

An AI-powered Autonomous Research Assistant designed to conduct multi-step research, retrieve relevant information, generate structured reports, and provide evidence-backed answers.

The project is currently undergoing architectural improvements with a focus on implementing a **Data Control Harness** to improve research execution control, data validation, observability, reliability, and evaluation.

**Current focus:** Designing and implementing the Data Control Harness around the existing LangGraph multi-agent research workflow.

## Author

**Sakshi Prajapati**
