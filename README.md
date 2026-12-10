# Enterprise RAG

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white) ![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black) ![FastAPI](https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi&logoColor=white) ![Qdrant](https://img.shields.io/badge/Vector%20DB-Qdrant-DC244C) ![Ollama](https://img.shields.io/badge/Inference-Ollama-black)

Enterprise RAG is a local-first document question-answering application. It turns uploaded files into a searchable knowledge base and uses retrieved passages to generate cited answers. The project demonstrates an end-to-end retrieval-augmented generation system, from document ingestion and vector search to a persistent conversational interface.

## Overview

Documents often contain useful information spread across pages and sections, making manual search slow. Enterprise RAG provides a conversational interface for asking questions across selected documents while keeping inference and core data services self-hosted locally.

## Proposed solution and features

- Ingest PDF, DOCX, TXT, Markdown, CSV, and HTML files.
- Extract text, retain page/section metadata when available, chunk content, and generate a document summary.
- Create dense embeddings and index chunks in Qdrant for semantic retrieval.
- Scope search to documents attached to a conversation and return evidence with source citations.
- Generate answers through a locally served Ollama model, with recent conversation context.
- Persist users, sessions, owned documents, conversations, and messages in SQLite.
- Provide password-based authentication and optional Google and Microsoft sign-in.
- Use a React chat workspace for document upload and conversational Q&A.

## System architecture

```mermaid
flowchart LR
  U[User] -->|Browser| FE[React + Vite]
  FE -->|HTTP, session cookie, CSRF header| API[FastAPI]
  API --> AUTH[Authentication and ownership checks]
  API --> DB[(SQLite / SQLAlchemy)]
  FE -->|Document upload| ING[Document loaders]
  API --> ING
  ING --> EXT[Text extraction and metadata]
  EXT --> CH[Recursive chunking]
  CH --> EMB[Sentence Transformers embeddings]
  EMB -->|Chunk vectors and payloads| Q[(Qdrant)]
  API -->|Question + selected document IDs| RET[Document-scoped retrieval]
  RET --> Q
  RET --> CTX[Evidence and prompt construction]
  CTX --> LLM[Ollama local model]
  LLM --> API
  API --> DB
  API -->|Cited answer and history| FE
```

## Technical workflow

### Ingestion and indexing

The upload endpoint selects a loader by file extension. PDF, DOCX, plain text, Markdown, CSV, and HTML loaders extract document text. The recursive text splitter divides it into overlapping chunks; page and section metadata are retained where the loader provides them. Sentence Transformers encodes chunks using `BAAI/bge-small-en-v1.5` (384 dimensions). Qdrant stores these vectors with document ID, filename, chunk text, page, and section payload fields. A summary is generated at ingestion and stored for broad document overview queries.

### Retrieval and response generation

For a question, the backend embeds the query and searches Qdrant using the conversation's attached document IDs as filters. The context builder filters weak results, removes duplicate text, applies a context-size limit, and formats source metadata for citations. The prompt includes the question, relevant evidence, and a bounded amount of recent conversation history. Ollama generates the response; factual claims are instructed to cite evidence, and unsupported questions should receive an explicit insufficient-evidence response. For overview queries with a stored summary, the chain can use that summary without performing a redundant vector lookup.

## Technology stack

| Area | Technologies | Purpose |
|---|---|---|
| Frontend | React 18, Vite, JavaScript, CSS | Landing page, authentication, upload, chat, and Markdown answers |
| API | Python 3.11, FastAPI, Pydantic, Uvicorn | HTTP endpoints and application orchestration |
| Persistence | SQLite, SQLAlchemy | Accounts, sessions, document metadata, conversations, messages |
| Embeddings | Sentence Transformers, `BAAI/bge-small-en-v1.5` | Dense vector representations for chunks and queries |
| Vector search | Qdrant | Similarity search and document-filtered retrieval |
| Generation | Ollama, configurable local LLM | Evidence-grounded answer generation and document summaries |
| Processing | PyMuPDF, python-docx, BeautifulSoup, LangChain text splitters | Text extraction and recursive chunking |
| Local services | Docker Compose | Runs the Qdrant service consistently |

## Installation and setup

### Prerequisites

- Git
- Python 3.11
- Node.js and npm
- Docker Desktop (for Qdrant)
- Ollama, plus enough local memory for the selected model

### 1. Clone and configure

```bash
git clone <repository-url>
cd enterprise-rag
```

Create and activate an environment, then install backend dependencies:

```bash
conda create -n enterprise-rag python=3.11
conda activate enterprise-rag
python -m pip install -r requirements.txt
```

Copy `.env.example` to `.env`. The defaults target local Qdrant and Ollama. Change `LLM_MODEL` if you want to use a different model; do not commit `.env` or secrets.

### 2. Start Qdrant and Ollama

```bash
docker compose up -d qdrant
ollama serve
```

In another terminal, download the model specified by `LLM_MODEL` (the example configuration uses `qwen3:8b`):

```bash
ollama pull qwen3:8b
```

### 3. Start the application

Terminal 1, from the repository root:

```bash
conda activate enterprise-rag
python -m uvicorn app.main:app --reload
```

Terminal 2:

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. The API runs at `http://localhost:8000`; interactive API docs are available at `/docs`.

### Optional OAuth providers

Email/password authentication works without provider credentials. To enable social sign-in, register OAuth web applications and add their client ID and secret to `.env`. Configure the exact local callback URLs:

```text
Google:    http://localhost:8000/auth/google/callback
Microsoft: http://localhost:8000/auth/microsoft/callback
```

Set `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `GOOGLE_REDIRECT_URI`, `MICROSOFT_CLIENT_ID`, `MICROSOFT_CLIENT_SECRET`, `MICROSOFT_TENANT_ID`, and `MICROSOFT_REDIRECT_URI` as appropriate. Use placeholders only in shared configuration; never commit real credentials. Production OAuth requires matching HTTPS callback URLs.

## Application preview

No application screenshots are currently tracked in the repository. Add screenshots here when public-safe captures are available.
