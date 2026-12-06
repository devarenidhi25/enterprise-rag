import secrets
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session as DBSession
from app.core.database import get_db, Conversation, Message, DocumentRecord
from app.core.auth import get_current_user
from app.rag.chain import RAGChain

router=APIRouter(prefix="/conversations",tags=["Conversations"])
chain=RAGChain()
class NewConversation(BaseModel): title:str|None=None; document_ids:list[str]=[]
class RenameBody(BaseModel): title:str=Field(min_length=1,max_length=160)
class AskBody(BaseModel): question:str=Field(min_length=1,max_length=10000); top_k:int=3
class DocumentList(BaseModel): document_ids:list[str]
def owned(db,cid,uid):
    row=db.query(Conversation).filter_by(id=cid,user_id=uid).first()
    if not row: raise HTTPException(404,"Conversation not found")
    return row
@router.get("")
def list_conversations(user=Depends(get_current_user),db:DBSession=Depends(get_db)):
    return [{"id":c.id,"title":c.title,"created_at":c.created_at,"updated_at":c.updated_at} for c in db.query(Conversation).filter_by(user_id=user["id"]).order_by(Conversation.updated_at.desc()).all()]
@router.get("/documents")
def list_documents(user=Depends(get_current_user),db:DBSession=Depends(get_db)):
    return [{"id":d.id,"filename":d.filename,"created_at":d.created_at} for d in db.query(DocumentRecord).filter_by(user_id=user["id"]).order_by(DocumentRecord.created_at.desc()).all()]
@router.post("")
def create_conversation(body:NewConversation,user=Depends(get_current_user),db:DBSession=Depends(get_db)):
    docs=db.query(DocumentRecord).filter(DocumentRecord.id.in_(body.document_ids),DocumentRecord.user_id==user["id"]).all() if body.document_ids else []
    if len(docs)!=len(set(body.document_ids)): raise HTTPException(404,"Document not found")
    c=Conversation(id=secrets.token_hex(16),user_id=user["id"],title=body.title or "New chat",documents=docs); db.add(c); db.commit(); return {"id":c.id,"title":c.title}
@router.get("/{cid}")
def get_conversation(cid:str,user=Depends(get_current_user),db:DBSession=Depends(get_db)):
    c=owned(db,cid,user["id"]); return {"id":c.id,"title":c.title,"document_ids":[d.id for d in c.documents],"messages":[{"id":m.id,"role":m.role,"content":m.content,"created_at":m.created_at} for m in c.messages]}
@router.patch("/{cid}")
def rename(cid:str,body:RenameBody,user=Depends(get_current_user),db:DBSession=Depends(get_db)):
    c=owned(db,cid,user["id"]); c.title=body.title.strip(); db.commit(); return {"id":c.id,"title":c.title}
@router.put("/{cid}/documents")
def set_documents(cid:str,body:DocumentList,user=Depends(get_current_user),db:DBSession=Depends(get_db)):
    c=owned(db,cid,user["id"])
    docs=db.query(DocumentRecord).filter(DocumentRecord.id.in_(body.document_ids),DocumentRecord.user_id==user["id"]).all() if body.document_ids else []
    if len(docs)!=len(set(body.document_ids)): raise HTTPException(404,"Document not found")
    c.documents=docs; db.commit(); return {"document_ids":[d.id for d in docs]}
@router.delete("/{cid}")
def delete(cid:str,user=Depends(get_current_user),db:DBSession=Depends(get_db)):
    c=owned(db,cid,user["id"]); db.delete(c); db.commit(); return {"ok":True}
@router.post("/{cid}/messages")
def send(cid:str,body:AskBody,user=Depends(get_current_user),db:DBSession=Depends(get_db)):
    c=owned(db,cid,user["id"]); history=[m for m in c.messages[-8:] if m.role in ("user","assistant")]
    docs=c.documents
    if not docs: raise HTTPException(400,"Attach at least one document to this conversation")
    # Scope Qdrant retrieval to each attached document owned by this user.
    query=body.question
    parts=[]
    for d in docs:
        result=chain.ask(query,top_k=body.top_k,document_id=d.id,conversation_history=[{"role":m.role,"content":m.content} for m in history])
        parts.append(result)
    answer=parts[0].answer if len(parts)==1 else "\n\n".join(p.answer for p in parts)
    user_msg=Message(id=secrets.token_hex(16),role="user",content=query)
    assistant=Message(id=secrets.token_hex(16),role="assistant",content=answer)
    c.messages.extend([user_msg,assistant]); c.updated_at=datetime.now(timezone.utc).replace(tzinfo=None)
    if len(c.messages)<=2 and c.title=="New chat": c.title=query[:60]
    db.commit(); return {"question":query,"answer":answer,"retrieved_chunks":[x.model_dump() for p in parts for x in p.retrieved_chunks],"messages":[{"role":m.role,"content":m.content} for m in c.messages]}
