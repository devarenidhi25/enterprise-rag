# Enterprise RAG Backend

This project is a production-style Retrieval-Augmented Generation (RAG) backend built with FastAPI, Python, and local AI components. It ingests documents, cleans and chunks them, generates embeddings, stores them in Qdrant, and answers questions using an LLM served by Ollama.

## 1. Project Goal

The system allows you to:
- upload documents
- extract text from PDFs
- clean and chunk the text
- build vector embeddings
- store vectors in Qdrant
- query the indexed content using an LLM-backed RAG pipeline

## 2. Architecture Overview

The application is organized into the following layers:

- API layer: FastAPI routers for health checks, uploads, and RAG queries
- Ingestion layer: loaders, cleaning, chunking, and document structure extraction
- Embedding layer: sentence-transformer-based embeddings
- Vector store layer: Qdrant for semantic retrieval
- Generation layer: prompt building and Ollama LLM interaction
- Storage layer: file saving and project directory management

## 3. Main Technologies

- Python 3.11+
- FastAPI for the web API
- Pydantic for models and validation
- Uvicorn for running the API server
- PyMuPDF for PDF text extraction
- Sentence Transformers for embeddings
- Qdrant for vector search
- Ollama for local LLM inference
- LangChain text splitters for chunking
- Loguru for logging

## 4. End-to-End Flow

1. A document is uploaded through the API.
2. The file is saved to the local storage directory.
3. The ingestion pipeline loads the document and extracts text.
4. The text is cleaned and split into semantic chunks.
5. Embeddings are created for each chunk.
6. Chunks are stored in Qdrant with vector representations.
7. A question is sent to the RAG chain.
8. The retriever finds relevant chunks from Qdrant.
9. A prompt is formed from those chunks.
10. Ollama generates the final answer.

## 5. Project Structure

- app/main.py: FastAPI app entry point
- app/api/health.py: health endpoint
- app/routers/upload.py: upload endpoint
- app/routers/rag.py: RAG query endpoint
- app/ingestion/: loading, cleaning, chunking, document type logic
- app/embeddings/: embedding generation
- app/vectorstore/: Qdrant integration
- app/rag/: RAG orchestration
- app/llm/: LLM client wrapper
- scripts/ingest.py: ingestion CLI
- scripts/query.py: question-answer CLI

## 6. Setup

Create and activate the environment:

```bash
conda activate enterprise-rag
pip install -r requirements.txt
```

Start the API:

```bash
uvicorn app.main:app --reload
```

Run ingestion:

```bash
python scripts/ingest.py
```

Ask a question:

```bash
python scripts/query.py "What is this document about?"
```

## 7. Notes

- The project is designed for local development and local inference.
- Qdrant should be running locally on port 6333.
- Ollama should be installed and have a model available, such as qwen3:8b.
