import hashlib, secrets, os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from sqlalchemy import create_engine, String, DateTime, ForeignKey, Text, Table, Column, inspect, text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker
from app.core.paths import PROJECT_ROOT

DB_PATH = Path(os.getenv("DATABASE_PATH", PROJECT_ROOT / "data" / "enterprise_rag.db"))
DB_PATH.parent.mkdir(parents=True, exist_ok=True)
engine = create_engine(f"sqlite:///{DB_PATH.as_posix()}", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)
class Base(DeclarativeBase): pass

conversation_documents = Table("conversation_documents", Base.metadata,
    Column("conversation_id", ForeignKey("conversations.id", ondelete="CASCADE"), primary_key=True),
    Column("document_id", ForeignKey("documents.id", ondelete="CASCADE"), primary_key=True))

class User(Base):
    __tablename__="users"
    id: Mapped[str]=mapped_column(String, primary_key=True, default=lambda:secrets.token_hex(16))
    email: Mapped[str]=mapped_column(String, unique=True, index=True)
    password_hash: Mapped[str]=mapped_column(String)
    full_name: Mapped[str|None]=mapped_column(String, nullable=True)
    created_at: Mapped[datetime]=mapped_column(DateTime, default=lambda:datetime.now(timezone.utc))

class Session(Base):
    __tablename__="sessions"
    id: Mapped[str]=mapped_column(String, primary_key=True) # sha256(token)
    user_id: Mapped[str]=mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    csrf_token: Mapped[str]=mapped_column(String)
    expires_at: Mapped[datetime]=mapped_column(DateTime, index=True)

class DocumentRecord(Base):
    __tablename__="documents"
    id: Mapped[str]=mapped_column(String, primary_key=True)
    user_id: Mapped[str]=mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    filename: Mapped[str]=mapped_column(String)
    storage_name: Mapped[str]=mapped_column(String)
    created_at: Mapped[datetime]=mapped_column(DateTime, default=lambda:datetime.now(timezone.utc))

class Conversation(Base):
    __tablename__="conversations"
    id: Mapped[str]=mapped_column(String, primary_key=True)
    user_id: Mapped[str]=mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    title: Mapped[str]=mapped_column(String, default="New chat")
    created_at: Mapped[datetime]=mapped_column(DateTime, default=lambda:datetime.now(timezone.utc))
    updated_at: Mapped[datetime]=mapped_column(DateTime, default=lambda:datetime.now(timezone.utc))
    documents=relationship("DocumentRecord", secondary=conversation_documents)
    messages=relationship("Message", cascade="all, delete-orphan", order_by="Message.created_at")

class Message(Base):
    __tablename__="messages"
    id: Mapped[str]=mapped_column(String, primary_key=True)
    conversation_id: Mapped[str]=mapped_column(ForeignKey("conversations.id", ondelete="CASCADE"), index=True)
    role: Mapped[str]=mapped_column(String)
    content: Mapped[str]=mapped_column(Text)
    created_at: Mapped[datetime]=mapped_column(DateTime, default=lambda:datetime.now(timezone.utc))

def init_db():
    Base.metadata.create_all(engine)
    # Lightweight, repeatable SQLite migration; existing users/history remain untouched.
    with engine.begin() as connection:
        columns = {column["name"] for column in inspect(connection).get_columns("users")}
        if "full_name" not in columns:
            connection.execute(text("ALTER TABLE users ADD COLUMN full_name VARCHAR"))
def get_db():
    db=SessionLocal()
    try: yield db
    finally: db.close()
def password_hash(password:str)->str:
    salt=secrets.token_bytes(16); digest=hashlib.scrypt(password.encode(),salt=salt,n=2**14,r=8,p=1)
    return salt.hex()+":"+digest.hex()
def verify_password(password:str, stored:str)->bool:
    try:
        salt_hex,digest_hex=stored.split(":",1); actual=hashlib.scrypt(password.encode(),salt=bytes.fromhex(salt_hex),n=2**14,r=8,p=1)
        return secrets.compare_digest(actual.hex(),digest_hex)
    except (ValueError,TypeError): return False
