import hashlib
import os
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, HttpUrl
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker, Session
import redis

# --- Database & Cache Setup ---
SQLALCHEMY_DATABASE_URL = "sqlite:///./sql_app.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
cache = redis.Redis(host=REDIS_HOST, port=6379, db=0, decode_responses=True)

# --- Models ---
class URLItem(Base):
    __tablename__ = "urls"
    id = Column(Integer, primary_key=True, index=True)
    short_id = Column(String, unique=True, index=True)
    original_url = Column(String, index=True)

Base.metadata.create_all(bind=engine)

# --- API Contracts ---
class URLCreate(BaseModel):
    url: HttpUrl

class URLResponse(BaseModel):
    short_url: str
    original_url: str

app = FastAPI(title="URL Shortener API")

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- Core Logic ---
def generate_short_id(url: str) -> str:
    """Generates a 7-character hash for the URL."""
    return hashlib.sha256(url.encode()).hexdigest()[:7]

@app.post("/shorten", response_model=URLResponse)
def create_short_url(item: URLCreate, db: Session = Depends(get_db)):
    url_str = str(item.url)
    short_id = generate_short_id(url_str)
    
    # Check cache first
    if cache.get(short_id):
        return {"short_url": f"http://localhost:8000/{short_id}", "original_url": url_str}
    
    # Check DB
    db_url = db.query(URLItem).filter(URLItem.short_id == short_id).first()
    if not db_url:
        db_url = URLItem(short_id=short_id, original_url=url_str)
        db.add(db_url)
        db.commit()
        db.refresh(db_url)
        
    # Set Cache
    cache.set(short_id, url_str, ex=3600) # 1 hour expiration
    
    return {"short_url": f"http://localhost:8000/{short_id}", "original_url": url_str}

@app.get("/{short_id}")
def redirect_to_url(short_id: str, db: Session = Depends(get_db)):
    # Check Cache
    cached_url = cache.get(short_id)
    if cached_url:
        return {"redirect_to": cached_url} # In production, use starlette.responses.RedirectResponse
        
    # Check DB
    db_url = db.query(URLItem).filter(URLItem.short_id == short_id).first()
    if db_url:
        cache.set(short_id, db_url.original_url, ex=3600)
        return {"redirect_to": db_url.original_url}
        
    raise HTTPException(status_code=404, detail="URL not found")