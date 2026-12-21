from fastapi import FastAPI, HTTPException
from fastapi.requests import Request
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from fastapi import Query
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
from embed_server.schemas import AddDocumentsRequest
from pydantic import BaseModel
from sentence_transformers import SentenceTransformer
from transformers import AutoTokenizer
import uvicorn
import chromadb
import logging
from logging.handlers import RotatingFileHandler
import os

# Make sure the logs directory exists
os.makedirs("logs", exist_ok=True)

file_handler = RotatingFileHandler(
    "logs/askdan.log", maxBytes=5_000_000, backupCount=3
)


print("🔥 Reached app startup")

# Set up logging
logging.basicConfig(
    level=logging.INFO,  # Use logging.DEBUG for more verbosity
     format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
     handlers=[
        logging.FileHandler("askdan.log", mode="a", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


# Models
class TextInput(BaseModel):
    text: str


class EmbedRequest(BaseModel):
    text: str
    id: str | None = None
    metadata: dict | None = None


# Initialize app, model, tokenizer
app = FastAPI()
model = SentenceTransformer("all-MiniLM-L6-v2")
tokenizer = AutoTokenizer.from_pretrained("sentence-transformers/all-MiniLM-L6-v2")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Initialize ChromaDB client and collection
client = chromadb.PersistentClient(path="chroma_store")
collection = client.get_or_create_collection(name="askdan")

@app.middleware("http")
async def log_requests(request: Request, call_next):
    logger.info(f"Incoming request: {request.method} {request.url}")
    response = await call_next(request)
    logger.info(f"Completed request with status code {response.status_code}")
    return response


@app.post("/embed")
async def embed(req: EmbedRequest):
    embedding = model.encode(req.text).tolist()

    # Optional: also store in Chroma
    if req.id:
        collection.add(
            ids=[req.id],
            documents=[req.text],
            embeddings=[embedding],
            metadatas=[req.metadata or {}],
        )

    return {"embedding": embedding}


@app.post("/count_tokens")
async def count_tokens(input: TextInput):
    tokens = tokenizer.encode(input.text, add_special_tokens=False)
    return {"tokens": len(tokens)}


@app.get("/stats")
def stats():
    count = collection.count()
    return {"collection": collection.name, "documents": count}


@app.get("/ping")
def ping():
    return {"status": "ok"}

@app.post("/add_documents")
async def add_documents(payload: AddDocumentsRequest):
    try:
        print("🔥 add document called")
        logger.info(f"Received {len(payload.documents)} documents for embedding.")

        texts = [doc.text for doc in payload.documents]
        ids = [doc.id for doc in payload.documents]
        metadatas = [doc.metadata for doc in payload.documents]

        embeddings = model.encode(texts).tolist()

        collection.add(
            ids=ids,
            documents=texts,
            embeddings=embeddings,
            metadatas=metadatas
        )

        return {"status": "success", "added": len(ids)}

    except Exception as e:
        logger.exception("Failed to add documents")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("  ")
def debug_chroma():
    results = collection.get()
    return {
        "count": collection.count(),
        "ids": results['ids'],
        "sample": results['documents'][:3]
    }

@app.get("/chunks")
def get_chunks(
    file: Optional[str] = None,
    type: Optional[str] = None,
    name: Optional[str] = Query(None, alias="Name"),
    q: Optional[str] = None,  # full-text match
    limit: int = 100,
    offset: int = 0,
):
    # Prepare filters
    filters = {
        "file": file,
        "type": type,
        "Name": name,
    }
    filters = {k: v for k, v in filters.items() if v is not None}

    results = collection.get(include=["documents", "metadatas", "embeddings"])
    documents = results["documents"]
    metadatas = results["metadatas"]
    ids = results["ids"]
    embeddings = results.get("embeddings")

    filtered = []
    for i in range(len(documents)):
        metadata = metadatas[i] or {}
        doc_text = documents[i]

        # Match filters
        matches = all(str(metadata.get(k)) == v for k, v in filters.items())

        # Full-text search (case-insensitive contains)
        if q:
            matches = matches and (q.lower() in doc_text.lower())

        if matches:
            filtered.append({
                "id": ids[i],
                "text": doc_text,
                "metadata": metadata,
                "embedding_size": len(embeddings[i]) if embeddings is not None else 0
            })

    total = len(filtered)
    page = filtered[offset:offset + limit]

    return JSONResponse({
        "chunks": page,
        "total": total,
        "hasNext": offset + limit < total,
        "limit": limit,
        "offset": offset
    })

@app.get("/debug/chunks/raw")
def get_raw_chunks():
    try:
        results = collection.get(include=["documents", "metadatas"])
        # Ensure metadata values are JSON-serializable
        safe = {
            "ids": results["ids"],
            "documents": results["documents"],
            "metadatas": jsonable_encoder(results["metadatas"])
        }
        return JSONResponse(content=safe)
    except Exception as e:
        import traceback
        print("DEBUG ERROR:", traceback.format_exc())
        return JSONResponse(
            status_code=500,
            content={"error": str(e)}
        )

if __name__ == "__main__":
    uvicorn.run("embed_server:app", host="0.0.0.0", port=8001, reload=True, log_level="info")
