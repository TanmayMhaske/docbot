from pypdf import PdfReader

CHUNK_SIZE = 200   # words per chunk
OVERLAP = 40       # words shared with the next chunk


def read_pages(path):
    """Return a list of (page_number, text) pairs."""
    reader = PdfReader(path)
    return [(number, page.extract_text() or "")
            for number, page in enumerate(reader.pages, start=1)]


def split_into_chunks(pages):
    chunks = []
    for number, text in pages:
        words = text.split()
        for start in range(0, len(words), CHUNK_SIZE - OVERLAP):
            piece = words[start:start + CHUNK_SIZE]
            chunks.append({"page": number, "text": " ".join(piece)})
    return chunks


if __name__ == "__main__":
    chunks = split_into_chunks(read_pages("sample.pdf"))
    print(f"Created {len(chunks)} chunks")
    print(chunks[0])