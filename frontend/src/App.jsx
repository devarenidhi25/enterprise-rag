import { useEffect, useState } from "react";
import { Header } from "./components/Header";
import { LandingPage } from "./components/LandingPage";
import { UploadPanel } from "./components/UploadPanel";
import { QueryPanel } from "./components/QueryPanel";
import { checkHealth } from "./services/api";

export default function App() {
  const [activeView, setActiveView] = useState("landing");
  const [uploadedFiles, setUploadedFiles] = useState([]);
  const [health, setHealth] = useState({ status: "checking", detail: "" });

  useEffect(() => {
    let cancelled = false;

    async function loadHealth() {
      try {
        const data = await checkHealth();
        if (!cancelled) {
          setHealth({
            status: data.status === "healthy" ? "healthy" : "offline",
            detail: `${data.application} v${data.version}`,
          });
        }
      } catch (err) {
        if (!cancelled) {
          setHealth({
            status: "offline",
            detail: err.message,
          });
        }
      }
    }

    loadHealth();
    return () => {
      cancelled = true;
    };
  }, []);

  function handleUploadSuccess(uploadResponse) {
    setUploadedFiles((prev) => [uploadResponse, ...prev]);
  }

  return (
    <div className="app-shell">
      <Header activeView={activeView} onNavigate={setActiveView} health={health} />

      <main className="main-content">
        <div className="container">
          {activeView === "landing" ? (
            <LandingPage onOpenWorkspace={() => setActiveView("workspace")} />
          ) : (
            <div>
              <div className="workspace-header">
                <h1 className="workspace-title">Document Q&amp;A Workspace</h1>
                  <p className="workspace-subtitle">Add a document, then chat with your knowledge base.</p>
              </div>

              <div className="workspace-grid">
                <UploadPanel
                  uploadedFiles={uploadedFiles}
                  onUploadSuccess={handleUploadSuccess}
                />
                <QueryPanel />
              </div>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
