import json
import math

import ollama

from chunk import read_pages, split_into_chunks

MODEL = "nomic-embed-text"


def embed(texts):
    return ollama.embed(model=MODEL, input=texts)["embeddings"]


def build_index(pdf_path):
    chunks = split_into_chunks(read_pages(pdf_path))
    vectors = embed(["search_document: " + c["text"] for c in chunks])
    for chunk, vector in zip(chunks, vectors):
        chunk["vector"] = vector
    with open("index.json", "w") as f:
        json.dump(chunks, f)
    return chunks


def similarity(a, b):
    """Cosine similarity: closer to 1 means closer in meaning."""
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.hypot(*a) * math.hypot(*b))


def search(question, chunks, top_k=3):
    q = embed(["search_query: " + question])[0]
    ranked = sorted(chunks, key=lambda c: similarity(q, c["vector"]), reverse=True)
    return ranked[:top_k]


if __name__ == "__main__":
    chunks = build_index("sample.pdf")
    question = input("Search for: ")
    for c in search(question, chunks):
        print(f"\n--- Page {c['page']} ---\n{c['text'][:300]}")