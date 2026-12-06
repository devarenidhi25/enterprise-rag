import { useState } from "react";
import { ArrowLeft, Database, LoaderCircle } from "lucide-react";

export function AuthPage({ mode, onMode, onSubmit, onBack, error, busy }) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  return <main className="auth-screen"><button className="auth-back" onClick={onBack}><ArrowLeft size={16}/> Back to overview</button>
    <section className="auth-card"><div className="auth-mark"><Database size={20}/></div><p className="eyebrow">ENTERPRISE RAG</p>
      <h1>{mode === "login" ? "Welcome back." : "Create your workspace."}</h1><p className="auth-copy">{mode === "login" ? "Sign in to continue to your document conversations." : "Your documents and conversations stay in your private workspace."}</p>
      <form onSubmit={e => { e.preventDefault(); onSubmit(email, password); }}>
        <label>Email address<input type="email" autoComplete="email" required value={email} onChange={e=>setEmail(e.target.value)} placeholder="you@company.com"/></label>
        <label>Password<input type="password" autoComplete={mode === "login" ? "current-password" : "new-password"} minLength={8} required value={password} onChange={e=>setPassword(e.target.value)} placeholder="At least 8 characters"/></label>
        {error && <p className="form-error" role="alert">{error}</p>}
        <button className="btn btn-primary auth-submit" disabled={busy}>{busy ? <LoaderCircle className="spin" size={17}/> : null}{mode === "login" ? "Sign in" : "Create account"}</button>
      </form>
      <p className="auth-switch">{mode === "login" ? "New to Enterprise RAG?" : "Already have an account?"} <button onClick={()=>onMode(mode === "login" ? "register" : "login")}>{mode === "login" ? "Create account" : "Sign in"}</button></p>
    </section>
  </main>;
}
