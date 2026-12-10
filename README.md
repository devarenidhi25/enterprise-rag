# Enterprise RAG

A local document question-answering application. Users upload documents, attach them to conversations, and ask questions answered from retrieved passages with source citations. The frontend is React, the API is FastAPI, application data is stored in SQLite, vectors are stored in Qdrant, and generation runs locally through Ollama.

## Architecture

```text
React + Vite (localhost:5173)
        │ HTTP requests, session cookie, CSRF header
        ▼
FastAPI (localhost:8000)
  ├─ Authentication: password sessions and optional Google/Microsoft OAuth
  ├─ SQLite + SQLAlchemy: users, sessions, documents, conversations, messages
  ├─ Ingestion: file loaders → text extraction → metadata-aware chunks → embeddings
  └─ RAG: document-scoped Qdrant retrieval → evidence prompt → Ollama response
        │                                      │
        ▼                                      ▼
   Local files                              Qdrant
                                             Ollama
```

SQLite stores account, session, document ownership, conversation, and message metadata. Uploaded originals and processed manifests are stored under `data/`. Qdrant stores embedded chunk vectors and their retrieval metadata. Retrieval is filtered by document ID and conversations can only attach documents owned by their user.

## Features

- PDF, DOCX, TXT, Markdown, CSV, and HTML document ingestion.
- Page/section metadata, document-level summaries, semantic retrieval, and source citations where available.
- Document-scoped question answering with recent conversation context and insufficient-evidence handling.
- Persistent conversations and messages, including create, resume, rename, and delete operations.
- Email/password accounts with scrypt password hashing, HTTP-only session cookies, expiration, logout invalidation, and CSRF protection.
- Optional Google and Microsoft OAuth. OAuth identities use verified/provider account email to find or create the local account.
- Responsive React chat interface with upload progress and Markdown answer rendering.

## Technologies

Python 3.11, FastAPI, SQLAlchemy, SQLite, React 18, Vite, Qdrant, Ollama, Sentence Transformers (`BAAI/bge-small-en-v1.5`), PyMuPDF, python-docx, BeautifulSoup, LangChain text splitters, and Docker Compose for Qdrant.

## Local setup

### 1. Python environment

From the repository root, create or activate your Conda environment and install dependencies:

```bat
conda create -n enterprise-rag python=3.11
conda activate enterprise-rag
python -m pip install -r requirements.txt
python -m pip install pytest
```

The API creates/updates its SQLite schema at startup. The additive `full_name` migration preserves existing accounts and conversations.

### 2. Environment configuration

Copy `.env.example` to `.env` and adjust settings if needed. Important local defaults include:

```env
QDRANT_HOST=localhost
QDRANT_PORT=6333
LLM_PROVIDER=ollama
LLM_MODEL=qwen3:8b
```

Do not commit `.env` or OAuth client secrets.

### 3. Start Qdrant

Docker is used to run the Qdrant vector database; it is not required for the frontend, FastAPI, SQLite, or Ollama.

```bat
docker compose up -d qdrant
```

Qdrant HTTP API is available at `http://localhost:6333`.

### 4. Start Ollama

Install Ollama for your operating system, start its local service, and pull the model configured in `.env`:

```bat
ollama serve
```

In another terminal:

```bat
ollama pull qwen3:8b
```

If `.env` specifies another model, pull that model instead.

### 5. Start the backend and frontend

Terminal 1, from the repository root:

```bat
conda activate enterprise-rag
python -m uvicorn app.main:app --reload
```

Terminal 2:

```bat
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. FastAPI interactive API documentation is at `http://localhost:8000/docs`.

## Optional OAuth setup

The application can run with email/password authentication without OAuth credentials. To enable a provider, register a web application with that provider, configure the callback URI below, and add the settings to `.env`.

### Google

Create a Google OAuth web client and register:

```text
http://localhost:8000/auth/google/callback
```

Set:

```env
GOOGLE_CLIENT_ID=...
GOOGLE_CLIENT_SECRET=...
GOOGLE_REDIRECT_URI=http://localhost:8000/auth/google/callback
FRONTEND_URL=http://localhost:5173
```

### Microsoft Entra ID

Create an Entra app registration, add a **Web** redirect URI:

```text
http://localhost:8000/auth/microsoft/callback
```

Create a client secret and set:

```env
MICROSOFT_CLIENT_ID=...
MICROSOFT_CLIENT_SECRET=...
MICROSOFT_TENANT_ID=common
MICROSOFT_REDIRECT_URI=http://localhost:8000/auth/microsoft/callback
FRONTEND_URL=http://localhost:5173
```

`common` accepts supported work/school and personal Microsoft accounts; use your tenant ID to restrict sign-in to a tenant. Restart FastAPI after changing OAuth settings. Production deployments must use HTTPS and register exact production callback URLs; protect secrets and configure secure cookies for the deployed origin.

## API overview

All application routes are served by FastAPI at `http://localhost:8000`.

| Area | Routes |
|---|---|
| Health | `GET /health` |
| Authentication | `POST /auth/register`, `POST /auth/login`, `GET /auth/me`, `GET /auth/csrf`, `POST /auth/logout` |
| OAuth | `GET /auth/google`, `GET /auth/google/callback`, `GET /auth/microsoft`, `GET /auth/microsoft/callback` |
| Documents | `POST /upload` |
| Conversations | `GET/POST /conversations`, `GET/PATCH/DELETE /conversations/{id}`, `PUT /conversations/{id}/documents`, `POST /conversations/{id}/messages` |

The browser sends the HTTP-only session cookie automatically with credentialed API requests. JavaScript cannot read that cookie. Mutating authenticated requests also include the session's CSRF token in `X-CSRF-Token`.

## Tests and RAG evaluation

Run the unit and API integration tests from the repository root:

```bat
conda activate enterprise-rag
python -m pytest tests/test_phase1_rag.py tests/test_phase2_api.py -v
```

The RAG evaluation requires Qdrant, Ollama, the configured model, and local evaluation documents:

```bat
docker compose up -d qdrant
ollama pull qwen3:8b
python scripts/evaluate.py
```

The script writes detailed case results to `data/evaluation/latest_results.json` and aggregate metrics to `data/evaluation/evaluation_report.md`. It reports LLM-judge estimates (faithfulness, relevance, factual correctness, context precision/recall), a dataset term-hit context recall proxy, and response latency. Review individual answers and contexts; small local evaluation sets and model judges are indicative, not definitive. Do not compare latency runs unless they use the same model, hardware, dataset, and similar warm/cold conditions.

## Data and secrets

Do not commit `.env`, OAuth secrets, local SQLite databases, Qdrant storage, model caches, or personal uploaded documents. The repository ignore rules exclude common generated files; review `git status` before committing data under `data/`.
