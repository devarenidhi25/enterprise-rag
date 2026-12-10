import re, os, secrets
from urllib.parse import urlencode
import httpx
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session as DBSession
from app.core.database import get_db, User, Session, SessionLocal, password_hash, verify_password
from app.core.auth import issue_session, get_current_user, COOKIE

router=APIRouter(prefix="/auth",tags=["Authentication"])
class Credentials(BaseModel): email:str; password:str=Field(min_length=8,max_length=128); full_name:str|None=None
@router.post("/register")
def register(body:Credentials, response:Response, db:DBSession=Depends(get_db)):
    email=body.email.strip().lower()
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+",email): raise HTTPException(422,"Enter a valid email")
    if db.query(User).filter_by(email=email).first(): raise HTTPException(409,"Account already exists")
    user=User(email=email,password_hash=password_hash(body.password),full_name=(body.full_name or "").strip() or None); db.add(user); db.commit(); db.refresh(user); issue_session(user,response)
    return {"id":user.id,"email":user.email,"full_name":user.full_name}
@router.post("/login")
def login(body:Credentials,response:Response,db:DBSession=Depends(get_db)):
    user=db.query(User).filter_by(email=body.email.strip().lower()).first()
    if not user or not verify_password(body.password,user.password_hash): raise HTTPException(401,"Invalid email or password")
    issue_session(user,response); return {"id":user.id,"email":user.email,"full_name":user.full_name}
@router.get("/me")
def me(user=Depends(get_current_user)): return user
@router.get("/csrf")
def csrf(request:Request,user=Depends(get_current_user)):
    with SessionLocal() as db: row=db.get(Session,request.state.session_hash)
    return {"csrf_token":row.csrf_token}
@router.post("/logout")
def logout(request:Request,response:Response,user=Depends(get_current_user)):
    with SessionLocal() as db: db.query(Session).filter_by(id=request.state.session_hash).delete(); db.commit()
    response.delete_cookie(COOKIE,path="/"); return {"ok":True}

@router.get("/google")
def google_login():
    client_id=os.getenv("GOOGLE_CLIENT_ID"); redirect=os.getenv("GOOGLE_REDIRECT_URI","http://localhost:8000/auth/google/callback")
    if not client_id: raise HTTPException(503,"Google sign-in is not configured")
    state=secrets.token_urlsafe(32); response=RedirectResponse("https://accounts.google.com/o/oauth2/v2/auth?"+urlencode({"client_id":client_id,"redirect_uri":redirect,"response_type":"code","scope":"openid email profile","state":state,"prompt":"select_account"}))
    response.set_cookie("google_oauth_state",state,max_age=600,httponly=True,samesite="lax",secure=redirect.startswith("https://"),path="/"); return response

@router.get("/google/callback")
def google_callback(code:str|None=None,state:str|None=None,error:str|None=None,request:Request=None,db:DBSession=Depends(get_db)):
    if error or not code or not state or not request or not secrets.compare_digest(state,request.cookies.get("google_oauth_state", "")):
        raise HTTPException(400,"Google sign-in was cancelled or could not be verified")
    client_id=os.getenv("GOOGLE_CLIENT_ID"); client_secret=os.getenv("GOOGLE_CLIENT_SECRET"); redirect=os.getenv("GOOGLE_REDIRECT_URI","http://localhost:8000/auth/google/callback")
    if not client_id or not client_secret: raise HTTPException(503,"Google sign-in is not configured")
    try:
        token=httpx.post("https://oauth2.googleapis.com/token",data={"code":code,"client_id":client_id,"client_secret":client_secret,"redirect_uri":redirect,"grant_type":"authorization_code"},timeout=12).raise_for_status().json()
        info=httpx.get("https://openidconnect.googleapis.com/v1/userinfo",headers={"Authorization":f"Bearer {token['access_token']}"},timeout=12).raise_for_status().json()
    except Exception as exc: raise HTTPException(401,"Google sign-in could not be verified") from exc
    email=(info.get("email") or "").strip().lower()
    if not email or not info.get("email_verified"): raise HTTPException(401,"Google account email is not verified")
    user=db.query(User).filter_by(email=email).first()
    if not user:
        user=User(email=email,password_hash=password_hash(secrets.token_urlsafe(48)),full_name=(info.get("name") or "").strip() or None); db.add(user); db.commit(); db.refresh(user)
    elif not user.full_name and info.get("name"):
        user.full_name=info["name"].strip(); db.commit()
    response=RedirectResponse(os.getenv("FRONTEND_URL","http://localhost:5173")); issue_session(user,response); response.delete_cookie("google_oauth_state",path="/"); return response

@router.get("/microsoft")
def microsoft_login():
    tenant=os.getenv("MICROSOFT_TENANT_ID","common")
    client_id=os.getenv("MICROSOFT_CLIENT_ID")
    redirect=os.getenv("MICROSOFT_REDIRECT_URI","http://localhost:8000/auth/microsoft/callback")
    if not client_id: raise HTTPException(503,"Microsoft sign-in is not configured")
    state=secrets.token_urlsafe(32)
    url=f"https://login.microsoftonline.com/{tenant}/oauth2/v2.0/authorize?"+urlencode({"client_id":client_id,"response_type":"code","redirect_uri":redirect,"response_mode":"query","scope":"openid profile email User.Read","state":state,"prompt":"select_account"})
    response=RedirectResponse(url)
    response.set_cookie("microsoft_oauth_state",state,max_age=600,httponly=True,samesite="lax",secure=redirect.startswith("https://"),path="/")
    return response

@router.get("/microsoft/callback")
def microsoft_callback(code:str|None=None,state:str|None=None,error:str|None=None,request:Request=None,db:DBSession=Depends(get_db)):
    if error or not code or not state or not request or not secrets.compare_digest(state,request.cookies.get("microsoft_oauth_state", "")):
        raise HTTPException(400,"Microsoft sign-in was cancelled or could not be verified")
    tenant=os.getenv("MICROSOFT_TENANT_ID","common"); client_id=os.getenv("MICROSOFT_CLIENT_ID"); secret=os.getenv("MICROSOFT_CLIENT_SECRET")
    redirect=os.getenv("MICROSOFT_REDIRECT_URI","http://localhost:8000/auth/microsoft/callback")
    if not client_id or not secret: raise HTTPException(503,"Microsoft sign-in is not configured")
    try:
        token=httpx.post(f"https://login.microsoftonline.com/{tenant}/oauth2/v2.0/token",data={"code":code,"client_id":client_id,"client_secret":secret,"redirect_uri":redirect,"grant_type":"authorization_code","scope":"openid profile email User.Read"},timeout=12).raise_for_status().json()
        info=httpx.get("https://graph.microsoft.com/v1.0/me",headers={"Authorization":f"Bearer {token['access_token']}"},timeout=12).raise_for_status().json()
    except Exception as exc: raise HTTPException(401,"Microsoft sign-in could not be verified") from exc
    email=(info.get("mail") or info.get("userPrincipalName") or "").strip().lower()
    if not email or "@" not in email: raise HTTPException(401,"Microsoft account did not provide a usable email")
    user=db.query(User).filter_by(email=email).first()
    if not user:
        user=User(email=email,password_hash=password_hash(secrets.token_urlsafe(48)),full_name=(info.get("displayName") or "").strip() or None); db.add(user); db.commit(); db.refresh(user)
    elif not user.full_name and info.get("displayName"):
        user.full_name=info["displayName"].strip(); db.commit()
    response=RedirectResponse(os.getenv("FRONTEND_URL","http://localhost:5173")); issue_session(user,response); response.delete_cookie("microsoft_oauth_state",path="/"); return response
