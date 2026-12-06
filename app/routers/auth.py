import re, hashlib
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session as DBSession
from app.core.database import get_db, User, Session, SessionLocal, password_hash, verify_password
from app.core.auth import issue_session, get_current_user, COOKIE

router=APIRouter(prefix="/auth",tags=["Authentication"])
class Credentials(BaseModel): email:str; password:str=Field(min_length=8,max_length=128)
@router.post("/register")
def register(body:Credentials, response:Response, db:DBSession=Depends(get_db)):
    email=body.email.strip().lower()
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+",email): raise HTTPException(422,"Enter a valid email")
    if db.query(User).filter_by(email=email).first(): raise HTTPException(409,"Account already exists")
    user=User(email=email,password_hash=password_hash(body.password)); db.add(user); db.commit(); db.refresh(user); issue_session(user,response)
    return {"id":user.id,"email":user.email}
@router.post("/login")
def login(body:Credentials,response:Response,db:DBSession=Depends(get_db)):
    user=db.query(User).filter_by(email=body.email.strip().lower()).first()
    if not user or not verify_password(body.password,user.password_hash): raise HTTPException(401,"Invalid email or password")
    issue_session(user,response); return {"id":user.id,"email":user.email}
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
