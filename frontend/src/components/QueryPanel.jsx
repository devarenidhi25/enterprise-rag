import { useState } from "react";
import { AlertCircle, FileText, Loader2, Send, Sparkles } from "lucide-react";
import { queryRag } from "../services/api";

function InlineMarkdown({ text }) {
  return text.split(/(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)/g).filter(Boolean).map((part, index) => {
    if (part.startsWith("**") && part.endsWith("**")) return <strong key={index}>{part.slice(2, -2)}</strong>;
    if (part.startsWith("*") && part.endsWith("*")) return <em key={index}>{part.slice(1, -1)}</em>;
    if (part.startsWith("`") && part.endsWith("`")) return <code key={index}>{part.slice(1, -1)}</code>;
    return part;
  });
}

function MarkdownAnswer({ content }) {
  const lines = content.replace(/\\([*_#`])/g, "$1").split(/\r?\n/);
  const blocks = [];
  let list = [];
  const flush = () => { if (list.length) { blocks.push(<ul key={`list-${blocks.length}`}>{list}</ul>); list = []; } };
  lines.forEach((raw, i) => {
    const line = raw.trim();
    if (!line) { flush(); return; }
    const heading = line.match(/^(#{1,3})\s+(.+)$/);
    const bullet = line.match(/^(?:[-*•])\s+(.+)$/);
    const numbered = line.match(/^\d+[.)]\s+(.+)$/);
    if (heading) { flush(); blocks.push(<h3 key={`h-${i}`}><InlineMarkdown text={heading[2]} /></h3>); }
    else if (bullet || numbered) list.push(<li key={`li-${i}`}><InlineMarkdown text={(bullet || numbered)[1]} /></li>);
    else { flush(); blocks.push(<p key={`p-${i}`}><InlineMarkdown text={line} /></p>); }
  });
  flush();
  return <div className="markdown-answer">{blocks}</div>;
}

export function QueryPanel({ documentId }) {
  const [question, setQuestion] = useState("");
  const [topK, setTopK] = useState(3);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);
  const [result, setResult] = useState(null);

  async function handleSubmit(event) {
    event.preventDefault();
    const trimmed = question.trim();
    if (!trimmed) {
      setError("Please enter a question before submitting.");
      return;
    }

    setIsLoading(true);
    setError(null);

    try {
      const response = await queryRag(trimmed, topK, documentId);
      setResult(response);
    } catch (err) {
      setError(err.message || "Failed to query the RAG pipeline.");
    } finally {
      setIsLoading(false);
    }
  }

  return (
    <section className="card chat-panel" aria-labelledby="query-panel-heading">
      <div className="panel-header">
        <h2 id="query-panel-heading" className="panel-title">
          <Sparkles size={18} aria-hidden="true" />
          Document assistant
        </h2>
      </div>

      <div className="chat-history" aria-live="polite">
      {!result && !isLoading && !error && <div className="chat-welcome"><Sparkles size={22}/><h3>Ask your documents anything</h3><p>Get a clear answer grounded in the documents you have indexed.</p></div>}
      {result && <><div className="chat-user-message">{result.question}</div><div className="chat-answer"><div className="answer-label">Answer</div><MarkdownAnswer content={result.answer} /></div></>}
      {isLoading && <div className="chat-answer"><Loader2 className="spin" size={18}/> Looking through your documents…</div>}
      </div>
      <form className="query-form chat-composer" onSubmit={handleSubmit}>
        <div>
          <textarea
            id="rag-question-input"
            className="textarea"
            placeholder="Ask a question about your documents…"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            disabled={isLoading}
          />
        </div>

        <div className="query-controls">
          <span className="composer-hint">Answers are based on your indexed documents</span>
          <button type="submit" className="btn btn-primary" disabled={isLoading}>
            {isLoading ? (
              <>
                <Loader2 size={16} className="spin" aria-hidden="true" />
                Generating answer...
              </>
            ) : (
              <>
                <Send size={16} aria-hidden="true" />
                Send
              </>
            )}
          </button>
        </div>
      </form>

      {error && (
        <div className="alert alert-error" role="alert">
          <AlertCircle size={16} aria-hidden="true" />
          <span>{error}</span>
        </div>
      )}

      {result && (
        <div className="answer-section" aria-live="polite">
          <div className="answer-box">
            <div className="answer-label">Answer</div>
            <MarkdownAnswer content={result.answer} />
          </div>

          <h3 className="sources-heading">
            Retrieved Sources ({result.retrieved_chunks?.length ?? 0})
          </h3>

          {!result.retrieved_chunks || result.retrieved_chunks.length === 0 ? (
            <div className="empty-state">
              No source passages were returned for this query.
            </div>
          ) : (
            <div className="sources-list">
              {result.retrieved_chunks.map((chunk) => (
                <article
                  key={`${chunk.source_document}-${chunk.chunk_id}`}
                  className="source-card"
                >
                  <div className="source-header">
                    <span className="source-doc">
                      <FileText size={14} aria-hidden="true" />
                      {chunk.source_document}
                    </span>
                    <span className="source-badges">
                      <span className="badge">Chunk #{chunk.chunk_id}</span>
                      <span className="badge">
                        Score: {typeof chunk.score === "number" ? chunk.score.toFixed(4) : chunk.score}
                      </span>
                    </span>
                  </div>
                  <p className="source-text">{chunk.text}</p>
                </article>
              ))}
            </div>
          )}
        </div>
      )}
    </section>
  );
}
