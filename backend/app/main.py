from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pypdf import PdfReader
import io
import os

from app.chunking import chunk_text
from app.rag import answer_question
from app.store import VectorStore

app = FastAPI(title="RAG Assistant API")

allowed_origins = os.environ.get("ALLOWED_ORIGINS", "http://localhost:3000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

store = VectorStore()


class AskRequest(BaseModel):
    question: str


def _extract_text(filename: str, raw: bytes) -> str:
    if filename.lower().endswith(".pdf"):
        reader = PdfReader(io.BytesIO(raw))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    return raw.decode("utf-8", errors="ignore")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/documents", status_code=201)
async def upload_document(file: UploadFile = File(...)):
    raw = await file.read()
    text = _extract_text(file.filename, raw)
    chunks = chunk_text(text)

    if not chunks:
        raise HTTPException(status_code=400, detail="No extractable text found in file")

    document_id = store.add_document(file.filename, chunks)
    return {"document_id": document_id, "name": file.filename, "chunks": len(chunks)}


@app.get("/documents")
def list_documents():
    return store.list_documents()


@app.post("/ask")
def ask(payload: AskRequest):
    if not payload.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")
    return answer_question(store, payload.question)
