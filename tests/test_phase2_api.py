"""API integration coverage for session auth and persistent conversation ownership."""
import os, tempfile, unittest, sys, uuid
from pathlib import Path

_db_path = Path(tempfile.gettempdir()) / f"enterprise-rag-test-{uuid.uuid4().hex}.sqlite"
os.environ["DEBUG"] = "true"
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["DATABASE_PATH"] = str(_db_path)
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient
from app.main import app
from app.routers import upload as upload_router
from app.routers import conversations as conversations_router
from app.rag.models import RAGResponse
from app.retrieval.models import SearchResult

class FakeEmbedModel:
    def encode(self, text, normalize_embeddings=True):
        import numpy as np
        return np.array([0.1, 0.2, 0.3])
class FakeEmbedder:
    dimension=3
    model=FakeEmbedModel()
    def embed_chunks(self,chunks): return [type("R",(),{"document_id":None,"page_number":None,"section":None})() for _ in chunks]
class FakeStore:
    collection_name="test"
    def create_collection(self,*a): pass
    def index_embeddings(self,*a): pass

class AuthConversationAPITests(unittest.TestCase):
    def setUp(self):
        self.client=TestClient(app)
        self.user={"email":f"{uuid.uuid4().hex}@example.test","password":"a-secure-test-password"}
        self.client.post("/auth/register",json=self.user)
        self.csrf=self.client.get("/auth/csrf").json()["csrf_token"]
        self.headers={"X-CSRF-Token":self.csrf}

    def test_auth_csrf_conversation_ownership_and_persistence(self):
        self.assertEqual(self.client.post("/auth/register",json=self.user).status_code,409)
        self.assertEqual(self.client.post("/auth/login",json={"email":self.user["email"],"password":"wrong-password"}).status_code,401)
        self.assertEqual(TestClient(app).post("/conversations",json={}).status_code,401)
        self.assertEqual(self.client.post("/conversations",json={},headers={}).status_code,403)
        conv=self.client.post("/conversations",json={"document_ids":[]},headers=self.headers)
        self.assertEqual(conv.status_code,200,conv.text); cid=conv.json()["id"]
        self.assertEqual(self.client.patch(f"/conversations/{cid}",json={"title":"Research"},headers=self.headers).status_code,200)
        self.assertEqual(self.client.get(f"/conversations/{cid}").json()["title"],"Research")
        other=TestClient(app); other.post("/auth/register",json={"email":"other@example.test","password":"another-secure-password"})
        self.assertEqual(other.get(f"/conversations/{cid}").status_code,404)
        self.assertEqual(other.delete(f"/conversations/{cid}",headers={"X-CSRF-Token":other.get("/auth/csrf").json()["csrf_token"]}).status_code,404)
        self.client.post("/auth/logout",headers=self.headers)
        self.assertEqual(self.client.get("/auth/me").status_code,401)
        response=self.client.post("/auth/login",json=self.user); self.assertEqual(response.status_code,200)
        self.assertEqual(self.client.get("/conversations").json()[0]["id"],cid)
        csrf=self.client.get("/auth/csrf").json()["csrf_token"]
        deleted=self.client.delete(f"/conversations/{cid}",headers={"X-CSRF-Token":csrf})
        self.assertEqual(deleted.status_code,200,deleted.text)

    def test_documents_are_user_scoped(self):
        # Ownership validation is exercised through conversation attachment validation.
        missing=self.client.post("/conversations",json={"document_ids":["not-owned"]},headers=self.headers)
        self.assertEqual(missing.status_code,404)

    def test_upload_conversation_messages_and_followup_context(self):
        from types import SimpleNamespace
        from unittest.mock import patch
        from app.core.database import engine
        from app.llm.models import LLMResponse
        upload_router.get_embedder=lambda:FakeEmbedder()
        upload_router.get_qdrant_store=lambda:FakeStore()
        asks=[]
        def fake_ask(question,top_k=3,document_id=None,conversation_history=None):
            asks.append((question,document_id,conversation_history or []))
            return RAGResponse(question=question,answer=f"Grounded answer: {question}",retrieved_chunks=[SearchResult(chunk_id=1,source_document="sample.pdf",text="Evidence text",score=.9,document_id=document_id)])
        conversations_router.chain.ask=fake_ask
        summary=SimpleNamespace(response="A document summary.")
        with patch("app.routers.upload.OllamaClient.generate",return_value=summary):
            pdf=Path(__file__).resolve().parents[1]/"data"/"raw"/"16bd30e1-f915-40ea-9dab-ff36ed14e3ee.pdf"
            with pdf.open("rb") as handle:
                uploaded=self.client.post("/upload",files={"file":("sample.pdf",handle,"application/pdf")},headers=self.headers)
        self.assertEqual(uploaded.status_code,200,uploaded.text); doc_id=uploaded.json()["document_id"]
        created=self.client.post("/conversations",json={"document_ids":[doc_id]},headers=self.headers)
        self.assertEqual(created.status_code,200,created.text); cid=created.json()["id"]
        first=self.client.post(f"/conversations/{cid}/messages",json={"question":"Summarize it"},headers=self.headers)
        self.assertEqual(first.status_code,200,first.text)
        second=self.client.post(f"/conversations/{cid}/messages",json={"question":"What about the key skills?"},headers=self.headers)
        self.assertEqual(second.status_code,200,second.text)
        self.assertEqual(asks[0][1],doc_id)
        self.assertEqual(len(asks[1][2]),2)
        restored=self.client.get(f"/conversations/{cid}").json()
        self.assertEqual(len(restored["messages"]),4)
        self.assertEqual(restored["document_ids"],[doc_id])

if __name__=="__main__":
    result=unittest.main(verbosity=2,exit=False)
    from app.core.database import engine
    engine.dispose()
    try: _db_path.unlink(missing_ok=True)
    except PermissionError: pass
    raise SystemExit(not result.result.wasSuccessful())
