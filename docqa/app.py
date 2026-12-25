"""Web app. Documents stay in memory and are lost when the server stops."""
from __future__ import annotations

from collections import OrderedDict
from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, HTTPException, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from .index import Index
from .loaders import UnreadableDocument, load

MAX_BYTES, MAX_DOCUMENTS = 20 * 1024 * 1024, 20
app = FastAPI(title="Arabic Document Assistant")
documents: OrderedDict[str, Index] = OrderedDict()


class Question(BaseModel):
    document: str
    question: str = Field(min_length=2, max_length=500)


@app.get("/")
def home() -> FileResponse:
    return FileResponse(Path(__file__).parent / "static" / "index.html")


@app.post("/api/documents")
def add_document(file: UploadFile) -> dict:
    data = file.file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "The file is larger than 20 MB.")
    try:
        pages = load(file.filename or "", data)
    except UnreadableDocument as error:
        raise HTTPException(400, str(error)) from error
    key = uuid4().hex
    documents[key] = Index(pages)
    while len(documents) > MAX_DOCUMENTS:
        documents.popitem(last=False)
    return {"document": key, "name": file.filename, "pages": len(pages)}


@app.post("/api/ask")
def ask(body: Question) -> dict:
    index = documents.get(body.document)
    if index is None:
        raise HTTPException(404, "Document not found. Upload it again.")
    return {"passages": [{"page": h.page, "text": h.text} for h in index.search(body.question)]}
