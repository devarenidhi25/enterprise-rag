import { ArrowRight, FileSearch, ShieldCheck, UploadCloud } from "lucide-react";

const SUPPORTED_FORMATS = [".pdf", ".docx", ".txt", ".md", ".csv", ".html"];

export function LandingPage({ onOpenWorkspace }) {
  return (
    <section aria-labelledby="hero-heading">
      <div className="landing-hero">
        <div className="eyebrow">Local-First Retrieval-Augmented Generation</div>
        <h1 id="hero-heading" className="hero-title">
          Grounded answers from your enterprise documents.
        </h1>
        <p className="hero-description">
          Upload internal documents, retrieve semantically relevant passages from Qdrant, and
          generate verifiable answers with local LLM inference—complete with source citations
          and passage scores.
        </p>

        <div className="hero-actions">
          <button
            type="button"
            className="btn btn-primary"
            onClick={onOpenWorkspace}
          >
            <UploadCloud size={18} aria-hidden="true" />
            Upload documents
            <ArrowRight size={16} aria-hidden="true" />
          </button>
          <button
            type="button"
            className="btn btn-secondary"
            onClick={onOpenWorkspace}
          >
            Open Q&amp;A workspace
          </button>
        </div>
      </div>

      <div className="feature-grid">
        <article className="card">
          <div className="feature-icon" aria-hidden="true">
            <UploadCloud size={18} />
          </div>
          <h2 className="feature-title">Document Ingestion</h2>
          <p className="feature-text">
            Send documents directly to the FastAPI backend for storage, text extraction,
            cleaning, and semantic chunking.
          </p>
        </article>

        <article className="card">
          <div className="feature-icon" aria-hidden="true">
            <FileSearch size={18} />
          </div>
          <h2 className="feature-title">Semantic Retrieval</h2>
          <p className="feature-text">
            Query indexed vector embeddings in Qdrant with configurable top-k retrieval to
            surface the most relevant passages.
          </p>
        </article>

        <article className="card">
          <div className="feature-icon" aria-hidden="true">
            <ShieldCheck size={18} />
          </div>
          <h2 className="feature-title">Source Transparency</h2>
          <p className="feature-text">
            Every generated answer is paired with the exact retrieved text chunks, source
            document names, and similarity scores.
          </p>
        </article>
      </div>

      <div className="formats-bar">
        <span className="formats-label">Supported document loaders in the backend:</span>
        <div className="format-tags" aria-label="Supported file formats">
          {SUPPORTED_FORMATS.map((ext) => (
            <span key={ext} className="format-tag">
              {ext}
            </span>
          ))}
        </div>
      </div>
    </section>
  );
}
