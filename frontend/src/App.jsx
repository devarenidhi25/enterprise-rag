import { useEffect, useState } from "react";
import { Header } from "./components/Header";
import { LandingPage } from "./components/LandingPage";
import { AuthPage } from "./components/AuthPage";
import { ChatWorkspace } from "./components/ChatWorkspace";
import { authenticate, currentUser, logout } from "./services/api";

export default function App(){
  const [view,setView]=useState("landing"),[authMode,setAuthMode]=useState("login"),[user,setUser]=useState(null),[authError,setAuthError]=useState(""),[busy,setBusy]=useState(false),[checking,setChecking]=useState(true);
  useEffect(()=>{let alive=true;currentUser().then(u=>{if(alive){setUser(u);setView("workspace");}}).catch(()=>{}).finally(()=>alive&&setChecking(false));const expired=()=>{setUser(null);setView("login");setAuthError("Your session expired. Sign in again to continue.");};window.addEventListener("session-expired",expired);return()=>{alive=false;window.removeEventListener("session-expired",expired);};},[]);
  function openAuth(mode){setAuthMode(mode);setAuthError("");setView(mode);}
  async function submitAuth(email,password,fullName){setBusy(true);setAuthError("");try{const u=await authenticate(authMode,email,password,fullName);setUser(u);setView("workspace");}catch(e){setAuthError(e.message);}finally{setBusy(false);}}
  async function signOut(){try{await logout();}catch(e){setAuthError(e.message);}finally{setUser(null);setView("landing");}}
  if(checking)return <div className="boot-screen"><div className="boot-mark"/><span>Preparing your workspace</span></div>;
  if(view==="workspace")return user?<ChatWorkspace user={user} onLogout={signOut} onSessionExpired={()=>openAuth("login")}/>:<AuthPage mode="login" onMode={openAuth} onSubmit={submitAuth} onBack={()=>setView("landing")} error={authError} busy={busy}/>;
  if(view==="login"||view==="register")return <><Header activeView="auth" onNavigate={setView} onAuth={openAuth} user={user}/><AuthPage mode={view} onMode={openAuth} onSubmit={submitAuth} onBack={()=>setView("landing")} error={authError} busy={busy}/></>;
  return <><Header activeView="landing" onNavigate={setView} onAuth={openAuth} user={user}/><main><LandingPage onOpenWorkspace={()=>user?setView("workspace"):openAuth("register")} onLogin={()=>openAuth("login")} onRegister={()=>openAuth("register")}/></main></>;
}
