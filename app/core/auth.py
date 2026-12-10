import hashlib, secrets
from datetime import datetime, timedelta, timezone
from fastapi import Depends, HTTPException, Request, Response
from sqlalchemy.orm import Session as DBSession
from app.core.database import SessionLocal, Session, User

COOKIE="enterprise_session"; SESSION_DAYS=7
def _now(): return datetime.now(timezone.utc).replace(tzinfo=None)
def issue_session(user:User,response:Response):
    token=secrets.token_urlsafe(32); csrf=secrets.token_urlsafe(32)
    with SessionLocal() as db:
        db.add(Session(id=hashlib.sha256(token.encode()).hexdigest(),user_id=user.id,csrf_token=csrf,expires_at=_now()+timedelta(days=SESSION_DAYS))); db.commit()
    response.set_cookie(COOKIE,token,max_age=SESSION_DAYS*86400,httponly=True,secure=False,samesite="lax",path="/")
    response.headers["X-CSRF-Token"]=csrf
def get_current_user(request:Request):
    token=request.cookies.get(COOKIE)
    if not token: raise HTTPException(401,"Authentication required")
    with SessionLocal() as db:
        row=db.get(Session,hashlib.sha256(token.encode()).hexdigest())
        if not row or row.expires_at <= _now(): raise HTTPException(401,"Session expired")
        user=db.get(User,row.user_id)
        if not user: raise HTTPException(401,"Invalid session")
        request.state.session_hash=row.id
        if request.method not in ("GET","HEAD","OPTIONS"):
            csrf=request.headers.get("X-CSRF-Token")
            if not csrf or not secrets.compare_digest(csrf,row.csrf_token): raise HTTPException(403,"Invalid or missing CSRF token")
        return {"id":user.id,"email":user.email,"full_name":user.full_name}
def require_csrf(request:Request):
    if request.method in ("GET","HEAD","OPTIONS"): return
    token=request.headers.get("X-CSRF-Token")
    with SessionLocal() as db: row=db.get(Session,getattr(request.state,"session_hash",""))
    if not row or not token or not secrets.compare_digest(token,row.csrf_token): raise HTTPException(403,"Invalid or missing CSRF token")
