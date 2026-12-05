# Enterprise RAG Frontend

React + Vite frontend for the Enterprise RAG FastAPI backend.

## Prerequisites

- Node.js 18+ and npm
- The Enterprise RAG FastAPI backend running locally (default: `http://localhost:8000`)

## Setup & Run

1. Navigate to the `frontend/` directory:

   ```bash
   cd frontend
   ```

2. Install dependencies:

   ```bash
   npm install
   ```

3. Configure environment variables:

   ```bash
   cp .env.example .env
   ```

   Edit `.env` if your FastAPI backend runs on a different host or port:

   ```env
   VITE_API_BASE_URL=http://localhost:8000
   ```

4. Start the development server:

   ```bash
   npm run dev
   ```

   The app will be available at `http://localhost:5173`.

## Backend Integration

This frontend connects to the existing FastAPI endpoints defined in `app/`:

- `GET /health` — Checks backend availability (`{ status, application, version }`).
- `POST /upload` — Uploads a document via `multipart/form-data` with field name `file` (`{ filename, original_filename, file_size, content_type, message }`).
- `POST /rag/query` — Sends `{ question, top_k }` and renders `{ question, answer, retrieved_chunks }` where each chunk includes `chunk_id`, `source_document`, `text`, and `score`.

### CORS Configuration

The existing backend (`app/main.py`) does not currently configure `CORSMiddleware`. If browser requests from `http://localhost:5173` are blocked by CORS, add `CORSMiddleware` to `app/main.py`:

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Notes & Assumptions

- **Document Ingestion:** `POST /upload` saves uploaded files to the backend's raw storage directory (`RAW_DIR`). Indexing into Qdrant is handled separately by the backend ingestion pipeline (`python scripts/ingest.py`), so newly uploaded files must be ingested before they appear in `/rag/query` results.
- **Supported File Types:** The upload picker accepts `.pdf`, `.docx`, `.txt`, `.md`, `.markdown`, `.csv`, and `.html`/`.htm` based on the loaders present in `app/ingestion/loaders/`.
