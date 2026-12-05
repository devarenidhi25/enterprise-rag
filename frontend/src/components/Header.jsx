import { Database } from "lucide-react";

export function Header({ activeView, onNavigate, health }) {
  const statusClass =
    health.status === "healthy"
      ? "online"
      : health.status === "checking"
      ? "checking"
      : "offline";

  const statusLabel =
    health.status === "healthy"
      ? "API Connected"
      : health.status === "checking"
      ? "Checking API"
      : "API Unreachable";

  return (
    <header className="site-header">
      <div className="container header-inner">
        <button
          type="button"
          className="brand-button"
          onClick={() => onNavigate("landing")}
          aria-label="Go to Enterprise RAG overview"
        >
          <span className="brand-mark" aria-hidden="true">
            <Database size={18} />
          </span>
          <span>
            <span className="brand-title">Enterprise RAG</span>
            <span className="brand-subtitle">Document Intelligence &amp; Q&amp;A</span>
          </span>
        </button>

        <div className="header-actions">
          <nav className="nav-tabs" aria-label="Primary navigation">
            <button
              type="button"
              className={`nav-tab ${activeView === "landing" ? "active" : ""}`}
              onClick={() => onNavigate("landing")}
            >
              Overview
            </button>
            <button
              type="button"
              className={`nav-tab ${activeView === "workspace" ? "active" : ""}`}
              onClick={() => onNavigate("workspace")}
            >
              Workspace
            </button>
          </nav>

          <div
            className={`health-pill ${statusClass}`}
            role="status"
            title={health.detail || statusLabel}
          >
            <span className="health-dot" aria-hidden="true" />
            <span>{statusLabel}</span>
          </div>
        </div>
      </div>
    </header>
  );
}
