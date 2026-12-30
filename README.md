# Docbot

A small document Q&A chatbot that runs locally. Upload a PDF, ask questions, and get answers with page numbers. It is a learning project for RAG (retrieval-augmented generation).

## How it works

1. **Chunk:** the PDF text is split into 200-word pieces with a 40-word overlap, page by page.
2. **Embed:** each chunk is turned into a vector with `nomic-embed-text` and saved to `index.json`.
3. **Search:** the question is embedded and the 3 closest chunks are found using cosine similarity.
4. **Answer:** `llama3.2:3b` answers from those chunks.

`Angular UI -> FastAPI -> Python -> Ollama`

With these local models, documents are not sent to an external AI service.

## Tech stack

- Python, FastAPI, pypdf
- Ollama (`llama3.2:3b`, `nomic-embed-text`)
- Angular and TypeScript

## Prerequisites

- Python 3 (built with 3.13)
- Node.js 22.22.3+, 24.15.0+ or 26+
- [Ollama](https://ollama.com/download)

## Setup

```bash
ollama pull llama3.2:3b
ollama pull nomic-embed-text

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cd docbot-ui
npm install
```

## Run

Open the Ollama app, then start the API from the project root:

```bash
source .venv/bin/activate
fastapi dev main.py
```

In a second terminal, start the UI:

```bash
cd docbot-ui
npm start
```

Open http://localhost:4200, choose a PDF, wait for "Ready", then ask a question.

## API

Interactive docs: http://127.0.0.1:8000/docs

| Method | Path | Input | Returns |
|---|---|---|---|
| POST | `/upload` | PDF file (`file`) | `{"chunks": 12}` |
| POST | `/ask` | `{"question": "..."}` | `{"answer": "...", "pages": [3]}` |

## Command line

Put a PDF named `sample.pdf` in the project root, then:

```bash
python search.py   # build the index and try a search
python chat.py     # chat in the terminal
```

## Project files

| File | Purpose |
|---|---|
| `ask.py` | First test prompt to the model |
| `chunk.py` | Reads the PDF and splits it into chunks |
| `search.py` | Creates embeddings and searches them |
| `chat.py` | Answers questions from the retrieved chunks |
| `main.py` | FastAPI endpoints |
| `docbot-ui/` | Angular front end |

## Limitations

- One document at a time; a new upload replaces the last.
- No login. For local use only.
- Scanned PDFs are not supported.
- A small model can give wrong answers or page numbers, so check them against the document.
- "Pages searched" lists the pages retrieved, not necessarily the ones the answer used.

## Possible next steps

- Store embeddings in PostgreSQL with `pgvector`
- Support several documents
- Add a set of test questions to measure accuracy
