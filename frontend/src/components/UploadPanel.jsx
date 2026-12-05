import { useRef, useState } from "react";
import { AlertCircle, CheckCircle2, FileText, Info, Loader2, UploadCloud } from "lucide-react";
import { uploadDocument } from "../services/api";

const ACCEPTED_EXTENSIONS = ".pdf,.docx,.txt,.md,.markdown,.csv,.html,.htm";

function formatBytes(bytes) {
  if (!Number.isFinite(bytes) || bytes <= 0) return "0 B";
  const units = ["B", "KB", "MB", "GB"];
  const index = Math.min(Math.floor(Math.log(bytes) / Math.log(1024)), units.length - 1);
  const value = bytes / Math.pow(1024, index);
  return `${value.toFixed(value >= 10 || index === 0 ? 0 : 1)} ${units[index]}`;
}

export function UploadPanel({ uploadedFiles, onUploadSuccess }) {
  const inputRef = useRef(null);
  const [isDragging, setIsDragging] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [statusMessage, setStatusMessage] = useState(null);
  const [errorMessage, setErrorMessage] = useState(null);

  async function handleFile(file) {
    if (!file) return;

    setIsUploading(true);
    setProgress(0);
    setErrorMessage(null);
    setStatusMessage(null);

    try {
      const result = await uploadDocument(file, (percent) => {
        setProgress(percent);
      });
      setStatusMessage(
        `${result.original_filename} uploaded (${formatBytes(result.file_size)}).`
      );
      onUploadSuccess(result);
    } catch (error) {
      setErrorMessage(error.message || "Failed to upload document.");
    } finally {
      setIsUploading(false);
      if (inputRef.current) {
        inputRef.current.value = "";
      }
    }
  }

  function handleInputChange(event) {
    const file = event.target.files?.[0];
    handleFile(file);
  }

  function handleDrop(event) {
    event.preventDefault();
    setIsDragging(false);
    if (isUploading) return;
    const file = event.dataTransfer.files?.[0];
    handleFile(file);
  }

  return (
    <section className="card" aria-labelledby="upload-panel-heading">
      <div className="panel-header">
        <h2 id="upload-panel-heading" className="panel-title">
          <UploadCloud size={18} aria-hidden="true" />
          Upload Documents
        </h2>
      </div>

      <div
        className={`dropzone ${isDragging ? "dragging" : ""}`}
        onClick={() => !isUploading && inputRef.current?.click()}
        onDragOver={(e) => {
          e.preventDefault();
          if (!isUploading) setIsDragging(true);
        }}
        onDragLeave={() => setIsDragging(false)}
        onDrop={handleDrop}
        role="button"
        tabIndex={0}
        aria-label="Select or drop a document to upload"
        onKeyDown={(e) => {
          if ((e.key === "Enter" || e.key === " ") && !isUploading) {
            e.preventDefault();
            inputRef.current?.click();
          }
        }}
      >
        <input
          ref={inputRef}
          type="file"
          className="sr-only"
          accept={ACCEPTED_EXTENSIONS}
          onChange={handleInputChange}
          disabled={isUploading}
          aria-label="Document file input"
        />
        <div className="dropzone-icon" aria-hidden="true">
          {isUploading ? <Loader2 size={26} className="spin" /> : <UploadCloud size={26} />}
        </div>
        <p className="dropzone-title">
          {isUploading ? "Uploading document..." : "Click to choose a file or drag and drop"}
        </p>
        <p className="dropzone-hint">
          Supports PDF, DOCX, TXT, Markdown, CSV, and HTML
        </p>
      </div>

      {isUploading && (
        <div className="progress-wrapper" aria-live="polite">
          <div className="progress-meta">
            <span>Uploading to /upload</span>
            <span>{progress}%</span>
          </div>
          <div className="progress-track" role="progressbar" aria-valuenow={progress} aria-valuemin={0} aria-valuemax={100}>
            <div className="progress-fill" style={{ width: `${progress}%` }} />
          </div>
        </div>
      )}

      {statusMessage && (
        <div className="alert alert-success" role="status">
          <CheckCircle2 size={16} aria-hidden="true" />
          <span>{statusMessage}</span>
        </div>
      )}

      {errorMessage && (
        <div className="alert alert-error" role="alert">
          <AlertCircle size={16} aria-hidden="true" />
          <span>{errorMessage}</span>
        </div>
      )}

      <div className="alert alert-info">
        <Info size={16} aria-hidden="true" />
        <span>Files are uploaded to your workspace. They may need indexing before they can be used to answer questions.</span>
      </div>

      {uploadedFiles.length > 0 && (
        <div className="uploaded-list" aria-label="Uploaded files in this session">
          {uploadedFiles.map((item) => (
            <div key={item.filename} className="uploaded-item">
              <div>
                <div className="uploaded-name">
                  <FileText size={13} style={{ marginRight: 6, verticalAlign: "middle" }} aria-hidden="true" />
                  {item.original_filename}
                </div>
                <div className="uploaded-meta">
                  {formatBytes(item.file_size)} · {item.content_type || "document"}
                </div>
              </div>
              <span className="badge">Saved</span>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}
