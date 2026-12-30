import json
import shutil
from pathlib import Path

from fastapi import FastAPI, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from chat import answer
from chunk import read_pages
from search import build_index

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],  # your Angular app
    allow_methods=["*"],
    allow_headers=["*"],
)


class Question(BaseModel):
    question: str = Field(min_length=1)


class Answer(BaseModel):
    answer: str
    pages: list[int]


@app.post("/ask")
def ask(body: Question) -> Answer:
    index = Path("index.json")
    if not index.exists():
        raise HTTPException(400, "Upload a PDF first")
    text, pages = answer(body.question, json.loads(index.read_text()))
    return Answer(answer=text, pages=pages)


@app.post("/upload")
def upload(file: UploadFile):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF files are supported")
    with open("uploaded.pdf", "wb") as f:
        shutil.copyfileobj(file.file, f)
    if not any(text.strip() for _, text in read_pages("uploaded.pdf")):
        raise HTTPException(400, "No text found. Is the PDF scanned?")
    return {"chunks": len(build_index("uploaded.pdf"))}