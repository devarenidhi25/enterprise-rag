import { useState } from "react";
import { ArrowLeft, Database, LoaderCircle } from "lucide-react";

export function AuthPage({ mode, onMode, onSubmit, onBack, error, busy }) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [fullName, setFullName] = useState("");
  return <main className="auth-screen"><button className="auth-back" onClick={onBack}><ArrowLeft size={16}/> Back to overview</button>
    <section className="auth-card"><div className="auth-mark"><Database size={20}/></div><p className="eyebrow">ENTERPRISE RAG</p>
      <h1>{mode === "login" ? "Welcome back." : "Create your workspace."}</h1><p className="auth-copy">{mode === "login" ? "Sign in to continue to your document conversations." : "Your documents and conversations stay in your private workspace."}</p>
      <form onSubmit={e => { e.preventDefault(); onSubmit(email, password, fullName); }}>
        {mode === "register" && <label>Full name<input type="text" autoComplete="name" maxLength={120} required value={fullName} onChange={e=>setFullName(e.target.value)} placeholder="Your name"/></label>}
        <label>Email address<input type="email" autoComplete="email" required value={email} onChange={e=>setEmail(e.target.value)} placeholder="you@company.com"/></label>
        <label>Password<input type="password" autoComplete={mode === "login" ? "current-password" : "new-password"} minLength={8} required value={password} onChange={e=>setPassword(e.target.value)} placeholder="At least 8 characters"/></label>
        {error && <p className="form-error" role="alert">{error}</p>}
        <button className="btn btn-primary auth-submit" disabled={busy}>{busy ? <LoaderCircle className="spin" size={17}/> : null}{mode === "login" ? "Sign in" : "Create account"}</button>
      </form>
      <div className="auth-divider"><span>or continue with</span></div>
      <div className="auth-providers">
        <a className="auth-provider" aria-label="Continue with Google" title="Continue with Google" href={`${import.meta.env.VITE_API_BASE_URL || "http://localhost:8000"}/auth/google`}><GoogleMark/></a>
        <a className="auth-provider" aria-label="Continue with Microsoft" title="Continue with Microsoft" href={`${import.meta.env.VITE_API_BASE_URL || "http://localhost:8000"}/auth/microsoft`}><MicrosoftMark/></a>
      </div>
      <p className="auth-switch">{mode === "login" ? "New to Enterprise RAG?" : "Already have an account?"} <button onClick={()=>onMode(mode === "login" ? "register" : "login")}>{mode === "login" ? "Create account" : "Sign in"}</button></p>
    </section>
  </main>;
}

function GoogleMark(){return <svg aria-hidden="true" viewBox="0 0 48 48" width="18" height="18"><path fill="#4285F4" d="M43.6 24.5c0-1.4-.1-2.8-.4-4.1H24v7.8h11a9.4 9.4 0 0 1-4.1 6.2v5.1h6.6c3.9-3.6 6.1-8.8 6.1-15Z"/><path fill="#34A853" d="M24 44c5.5 0 10.1-1.8 13.5-4.8l-6.6-5.1c-1.8 1.2-4.1 2-6.9 2-5.3 0-9.8-3.6-11.4-8.5H5.8v5.3A20 20 0 0 0 24 44Z"/><path fill="#FBBC05" d="M12.6 27.6a12 12 0 0 1 0-7.2v-5.3H5.8a20 20 0 0 0 0 17.8l6.8-5.3Z"/><path fill="#EA4335" d="M24 11.9c3 0 5.7 1 7.8 3.1l5.9-5.9C34.1 5.8 29.5 4 24 4A20 20 0 0 0 5.8 15.1l6.8 5.3c1.6-4.9 6.1-8.5 11.4-8.5Z"/></svg>}
function MicrosoftMark(){return <svg aria-hidden="true" viewBox="0 0 24 24" width="18" height="18"><path fill="#f25022" d="M2 2h9v9H2z"/><path fill="#7fba00" d="M13 2h9v9h-9z"/><path fill="#00a4ef" d="M2 13h9v9H2z"/><path fill="#ffb900" d="M13 13h9v9h-9z"/></svg>}
