import json

import ollama

from search import search

CHAT_MODEL = "llama3.2:3b"

RULES = """Answer the question using only the excerpts provided.
Cite the page number like (page 3).
If the excerpts don't contain the answer, say "I don't know based on this document." """


def answer(question, chunks):
    found = search(question, chunks)
    context = "\n\n".join(f"[page {c['page']}]\n{c['text']}" for c in found)

    response = ollama.chat(
        model=CHAT_MODEL,
        messages=[
            {"role": "system", "content": RULES},
            {"role": "user", "content": f"Excerpts:\n{context}\n\nQuestion: {question}"},
        ],
        options={"temperature": 0},
    )
    pages = sorted({c["page"] for c in found})
    return response["message"]["content"], pages


if __name__ == "__main__":
    with open("index.json") as f:
        chunks = json.load(f)

    while True:
        question = input("\nAsk (or 'quit'): ").strip()
        if question.lower() == "quit":
            break
        if not question:
            continue
        text, pages = answer(question, chunks)
        print(f"\n{text}\n\nPages searched: {pages}")